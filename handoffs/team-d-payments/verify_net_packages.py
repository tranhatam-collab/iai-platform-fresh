"""Team Pay. Verify files, then read via Cloudflare Access. Writes require --upload.
python3 verify_net_packages.py /path/to/Tranhatam.net [--offline | --r2-readback | --upload]
--r2-readback uses seven GETs via an already authenticated Wrangler. It never calls admin or writes R2.
Only for the T2 packages verified on 2026-12-14. No retries of POST.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

HOST = "https://tranhatam.net/admin/api/"
PACKAGES = {
    "f3": [
        "dist/f3/bo-khoi-dong.zip",
        51684,
        "580ad6ec46e18e385e00e4c85d6c7451aeeb80afbb557122b0843dd4cb8dff72"
    ],
    "k1": [
        "dist/kits/k1.zip",
        1535002,
        "07af7b95536e7a75799bb6a561da7efe7b166ee13b9342133f431b587c8a8187"
    ],
    "k2": [
        "dist/kits/k2.zip",
        1641426,
        "0327f7ab4a89a640758952cf56c694ca3c827dfe53f3cb38a68d291061536c62"
    ],
    "k3": [
        "dist/kits/k3.zip",
        1580946,
        "55485d114f4152c3eec10df1632bb006c0d0da2dae8da6a60cbe88cca17441da"
    ],
    "k4": [
        "dist/kits/k4.zip",
        1717443,
        "9cddbcf2b1a37cb368aad3c45088b77af236f72dbb395a524acebbf394ea2606"
    ],
    "k5": [
        "dist/kits/k5.zip",
        1968732,
        "1a6523b695aa615af8359795519cd7319324b8ea7f6295fe422d03cdfd1d3081"
    ],
    "p11": [
        "dist/kits/p11.zip",
        44210,
        "87edea8b49588948724ba001c94f595a2471a3cf48c5219deec008c99dafaba2"
    ]
}
ORDER = ("f3", "k1", "k2", "k3", "k4", "k5", "p11")


def check(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def prepare(root, scratch):
    for sku in ORDER:
        path, size, digest = PACKAGES[sku]
        data = (root / path).read_bytes()
        check(len(data) == size and hashlib.sha256(data).hexdigest() == digest, sku + ": local digest")
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            check(z.testzip() is None, sku + ": CRC")
        target = scratch / (sku + ".zip")
        target.write_bytes(data)
        target.chmod(0o400)


def key(sku):
    return "f3/bo-khoi-dong.zip" if sku == "f3" else "kits/" + sku + "/bo-kit.zip"


def read_r2(root, run=None):
    """Use the pinned manifest even if the site has no metadata rows. No write fallback."""
    run = run or subprocess.run
    environment = {**os.environ, "CLOUDFLARE_ACCOUNT_ID": "62d57eaa548617aeecac766e5a1cb98e",
                   "WRANGLER_SEND_METRICS": "false"}
    results = {}
    with tempfile.TemporaryDirectory(prefix="net-r2-check-") as tmp:
        prepare(root, Path(tmp))
        for sku in ORDER:
            name = "tranhatam-net-files/" + key(sku)
            obj = run(["wrangler", "r2", "object", "get", name, "--remote", "--pipe"],
                      cwd=tmp, stdin=subprocess.DEVNULL, capture_output=True, timeout=55, env=environment)
            check(obj.returncode == 0, sku + ": R2 GET failed")
            _, size, digest = PACKAGES[sku]
            check(len(obj.stdout) == size and hashlib.sha256(obj.stdout).hexdigest() == digest,
                  sku + ": remote digest mismatch")
            with zipfile.ZipFile(io.BytesIO(obj.stdout)) as archive:
                count = len(archive.infolist())
                check(archive.testzip() is None and count == len(set(archive.namelist())), sku + ": CRC or duplicate")
            results[sku] = dict(key=name, bytes=size, sha256=digest, entries=count)
    return results


def api(sku, file=None):
    check(sku in ORDER, "unknown SKU")
    path = ("f3" if sku == "f3" else "kits/" + sku) + "/package"
    cmd = ["cf", "access", "curl", HOST + path, "--", "--proto", "=https", "--silent",
           "--show-error", "--max-redirs", "0", "--connect-timeout", "10", "--max-time", "55",
           "--write-out", "\\nHTTP_RESULT:%{response_code}"]
    if file is not None:
        check(hashlib.sha256(file.read_bytes()).hexdigest() == PACKAGES[sku][2], sku + ": changed")
        cmd.extend(["--form", "file=@" + str(file) + ";type=application/zip"])
    # No shell and no output of credentials, Access URLs or operator identities.
    run = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                         env={**os.environ, "WRANGLER_SEND_METRICS": "false", "CURL_HOME": str(file.parent) if file else "/dev/null"})
    raw, _, status = run.stdout.rpartition(b"\nHTTP_RESULT:")
    expected = b"201" if file else b"200"
    check(run.returncode == 0 and status == expected, sku + ": wrapper or HTTP " +
          (status.decode() if len(status) == 3 and status.isdigit() else "unverified"))
    try:
        response = json.loads(raw)
    except (ValueError, UnicodeError):
        raise RuntimeError(sku + ": invalid JSON") from None
    check(isinstance(response, dict), sku + ": not a result")
    return response


def verified(sku, resp, upload=False):
    _, size, digest = PACKAGES[sku]
    if sku != "f3":
        check(resp.get("sku") == sku, sku + ": mismatched sku")
    if not upload and resp.get("exists") is False:
        check(resp.get("meta") is None and resp.get("size") is None, sku + ": orphan metadata")
        return False
    check(upload or resp.get("exists") is True, sku + ": missing result")
    meta = resp if upload else resp.get("meta")
    check(resp.get("key") == key(sku) and isinstance(meta, dict), sku + ": wrong key or metadata")
    check(str(resp.get("size")) == str(size) and str(meta.get("size")) == str(size)
          and meta.get("sha256") == digest, sku + ": different content, stop")
    return True


def execute(root, offline=False, upload=False, request=api):
    with tempfile.TemporaryDirectory(prefix="thtnet-pack-") as tmp:
        scratch = Path(tmp)
        prepare(root, scratch)
        if offline:
            return {sku: "verified_local" for sku in ORDER}
        initial = {sku: verified(sku, request(sku)) for sku in ORDER}
        results = {}
        for sku in ORDER:
            if initial[sku]:
                results[sku] = "match"
            elif not upload:
                results[sku] = "absent"
            elif verified(sku, request(sku)):
                results[sku] = "match_before_upload"
            else:
                # API offers no conditional write. Require a single operator.
                verified(sku, request(sku, scratch / (sku + ".zip")), upload=True)
                check(verified(sku, request(sku)), sku + ": missing readback")
                results[sku] = "uploaded_readback_match"
            print(sku, results[sku], flush=True)
        return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--r2-readback", action="store_true")
    mode.add_argument("--upload", action="store_true")
    args = p.parse_args()
    output = read_r2(args.root) if args.r2_readback else execute(args.root, offline=args.offline, upload=args.upload)
    print(json.dumps(output, sort_keys=True))

