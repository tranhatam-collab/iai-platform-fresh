# LICH30 soft follow-up (strict / cross-surface hardening)

Date: 2026-11-30
Mode: máy only — no deploy, no self-GO, no secrets/DEPOSIT
Branch: `cursor/lich30-soft-strict-a7f2`
Base: `cursor/lich30-e2e-audit-ba6c` (smoke E2E restored; prior verdict `NOT_READY`)

## Intent

Land merge-ready cross-surface hardening still sitting on unmerged `claude/team1-b19-browser-e2e`, then run `pnpm test:e2e:strict` and record an honest result.

## Landed on this branch

- Malformed-URL / unhandled-rejection guards on home/app/flow/docs/nft/developer/dash/root/pay/web/noos-web
- Baseline `x-content-type-options: nosniff` (+ referrer-policy; HTML `x-frame-options` where applicable)
- noos-web buyer XSS sink hardening + `http-server` extract (default port kept at **4410**)
- web `POST /v1/site/generate` rejects non-object JSON (`null`/array/scalar → 400)
- Integration suites: `server-hardening-*.test.mjs` + `test:hardening` script
- Did **not** widen default `pnpm test` to full b19 gate (mail-api/verify-runtime/pay-ops/workers)

## Strict result (honesty)

```text
pnpm test:e2e:strict
# tests 299 / suites 45
# pass 289
# fail 1
# skipped 1
# todo 8
exit 1
```

**Hard fail (1):** `mail-api: /v1/send` → `a message is invisible to other workspaces and to callers without a workspace`

Assertion: keyless `GET /v1/messages/:id` expected **401**, got **200**.

Needs unmerged mail-api auth hardening (`ad696a4` on `claude/team1-b19-browser-e2e`), out of soft cross-surface scope.

**TODO failures (8, not counted in `# fail`):** known-gap suite markers (flow 404 page, mail list/suppression read models, web 413 body limit, Apple state cookie, malformed JSON pay path, sitemap crawl gaps, home internal links).

**Verdict:** still `NOT_READY_FOR_RELEASE`. Soft lane improved strict from expected-full-red (pre-hardening) → **1 hard fail + 8 TODO**.

## Explicitly skipped

- Deploy / synchronized live
- Founder self-GO
- Secrets mutation / DEPOSIT
- Workers / browser E2E (wrangler/live-adjacent)
- Full mail-api security cherry-pick (`ad696a4`+)

## Next (machine-safe)

1. Soft-land mail-api message-read API-key requirement (from `ad696a4`) so the last hard strict fail goes green.
2. Convert or close the 8 `# TODO` e2e known-gaps with targeted surface/mail fixes (or keep TODO until product owns them).
3. Re-run `pnpm test:e2e:strict` → only then consider founder GO / synchronized-live checklist (human), still no self-GO from máy.
