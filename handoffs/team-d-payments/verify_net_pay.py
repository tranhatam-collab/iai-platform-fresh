"""Run with Python 3, Node 24 and both local node_modules installed.
python3 verify_net_pay.py /path/to/Tranhatam.net /path/to/pay.iai.one [--baseline | --site-only | --review]
Uses pinned git archives in a temporary directory. Never requires live credentials.
--baseline uses unmodified source from the published branches as a negative control.
--site-only applies both site patches to NET_RELEASE, leaving the gateway unmodified.
--review uses only the T1 and T2 review patches on dev, against the unmodified gateway.
All patched modes include the separate P11 contract correction.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
NET = 'fac66c9cc8cc1c7f552ac6841da62ba37618e22b'
NET_RELEASE = 'cb52bce2081c3a918f7ac5a132cd18a41b66dd89'
PAY = 'fb039094e4f1b809d0e88f9aecaa8e96d552d4f3'
PATCHES = {
    'TRANHATAM_NET_F05_2026-12-14.patch': 'cb4723fa0f2b5b4933086df15cff7f1bda26eb467dd438349600a9e7e592f10d',
    'TRANHATAM_NET_REFUND_2026-12-14.patch': '3707399659dfb3c6ff3ea9fb5b7f1ca5df97b81b0e1d641a438790decb9b2cad',
    'PAY_RECONCILIATION_2026-12-14.patch': '121fa34e89dde2cae8be5deabcc1d1e77d6b638cfccc9881f3f820bc5ef66f7c',
}
P11 = {'TRANHATAM_NET_P11_CONTRACT_2026-12-14.patch': '48b6fe72e35f50d258c126b00b8d5d16cb5f7462681b527fd7fccc88bd4f1b5e'}
PATCHES.update(P11)
REVIEW = {
    'TRANHATAM_NET_T1_REVIEW_2026-12-14.patch': '5f27c3822c4555ab2ae7002c925082ec8355a2bad48f6391fa91ae9db8035129',
    'TRANHATAM_NET_T2_REVIEW_2026-12-14.patch': '0950ef1a44af29bdb01a9a3f63a0007a248d0dea5c4e964c2db1d33aa4b20113',
    **P11,
}
EXPECTED = {
    "f3": [
        "dist/f3/bo-khoi-dong.zip",
        "580ad6ec46e18e385e00e4c85d6c7451aeeb80afbb557122b0843dd4cb8dff72",
        42
    ],
    "k1": [
        "dist/kits/k1.zip",
        "07af7b95536e7a75799bb6a561da7efe7b166ee13b9342133f431b587c8a8187",
        13
    ],
    "k2": [
        "dist/kits/k2.zip",
        "0327f7ab4a89a640758952cf56c694ca3c827dfe53f3cb38a68d291061536c62",
        13
    ],
    "k3": [
        "dist/kits/k3.zip",
        "55485d114f4152c3eec10df1632bb006c0d0da2dae8da6a60cbe88cca17441da",
        14
    ],
    "k4": [
        "dist/kits/k4.zip",
        "9cddbcf2b1a37cb368aad3c45088b77af236f72dbb395a524acebbf394ea2606",
        11
    ],
    "k5": [
        "dist/kits/k5.zip",
        "1a6523b695aa615af8359795519cd7319324b8ea7f6295fe422d03cdfd1d3081",
        308
    ],
    "p11": [
        "dist/kits/p11.zip",
        "87edea8b49588948724ba001c94f595a2471a3cf48c5219deec008c99dafaba2",
        7
    ]
}
EXPORTS = "export {app} from './apps/api/src/index';export {advanceOrder,viewOrder} from './apps/api/src/teams/t1/orders';export {reconcileDaily} from './apps/api/src/teams/t1/reconcile';export {recordRefund} from './apps/api/src/teams/t1/lifecycle';export * from './packages/shared/src/catalog';export * from './apps/api/src/teams/t2/kits';"
CLEAN = {k: os.environ[k] for k in ('HOME', 'PATH', 'LANG', 'TMPDIR') if k in os.environ}


def run(cwd, *args, **kw):
    subprocess.run(args, cwd=cwd, check=True, env=CLEAN, **kw)


def require(check, note):
    if not check:
        raise RuntimeError(note)


def unpack(source, dest, sha, prefix, *paths, patches=PATCHES):
    dest.mkdir()
    archive = dest.parent / (dest.name + '.tar')
    run(source, 'git', 'archive', '--format=tar', '-o', archive, sha, '--', *paths)
    run(dest, 'tar', '-xf', archive)
    for name, digest in patches.items():
        if not prefix or not name.startswith(prefix):
            continue
        patch = ROOT / name
        require(hashlib.sha256(patch.read_bytes()).hexdigest() == digest, name)
        run(dest, 'git', 'apply', '--check', '--whitespace=error', patch)
        run(dest, 'git', 'apply', '--whitespace=error', patch)
        run(dest, 'git', 'apply', '--check', '--reverse', patch)
    dependencies = source / 'node_modules'
    require(dependencies.is_dir(), str(dependencies))
    (dest / 'node_modules').symlink_to(dependencies, target_is_directory=True)


def main(net, pay, directory, mode='--paired'):
    app, gate = directory / 'net-release', directory / 'fixtures'
    unpack(net, app, NET if mode in ('--paired', '--review') else NET_RELEASE,
           None if mode == '--baseline' else 'TRANHATAM',
           'apps/api', 'packages', 'tests', 'tsconfig.json', 'package.json', 'scripts', 'content',
           patches=REVIEW if mode == '--review' else PATCHES)
    # Resolve both workspace packages from the archive, not the running checkout.
    deps = app / 'apps/api/node_modules'
    (deps / '@tht').mkdir(parents=True)
    for module in ('shared', 'guardian'):
        (deps / '@tht' / module).symlink_to(app / 'packages' / module, target_is_directory=True)
    for module in ('hono', 'zod'):
        (deps / module).symlink_to((net / 'apps/api/node_modules' / module).resolve(strict=True), target_is_directory=True)
    (app / 'packages/shared/node_modules').symlink_to(net / 'packages/shared/node_modules', target_is_directory=True)
    unpack(pay, gate, PAY, 'PAY_' if mode == '--paired' else None, 'src', 'tests', 'database')
    for pack in ['kit-pack', 'f3-pack']:
        run(app, 'node', 'scripts/' + pack + '.ts')
    manifest = {}
    for code, (name, digest, n) in EXPECTED.items():
        p = app / name
        require(hashlib.sha256(p.read_bytes()).hexdigest() == digest, code)
        with zipfile.ZipFile(p) as z:
            require(len(set(z.namelist())) == len(z.infolist()) == n and z.testzip() is None, code)
        manifest[code] = dict(sha256=digest, file=name, entries=n, bytes=p.stat().st_size)
    (app / 'checks.json').write_text(json.dumps(manifest))
    run(app, gate / 'node_modules/.bin/esbuild', '--bundle', '--format=esm', '--platform=node',
        '--loader=ts', '--outfile=' + str(gate / 'site.mjs'), input=EXPORTS.encode())
    shutil.copyfile(ROOT / 'net_pay_cases.ts', gate / 'tests/full-net.test.ts')
    run(gate, 'node', 'node_modules/vitest/vitest.mjs', 'run', 'tests/full-net.test.ts', '--reporter=verbose')


if __name__ == '__main__':
    if len(sys.argv) != 3 and not (len(sys.argv) == 4 and sys.argv[3] in ('--baseline', '--site-only', '--review')):
        raise SystemExit(__doc__)
    with tempfile.TemporaryDirectory(prefix='team-pay-') as tmp:
        main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(tmp), *sys.argv[3:])

