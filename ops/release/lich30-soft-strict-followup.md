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
- Integration suites: `server-hardening-*.test.mjs` + `test:hardening` script
- Did **not** widen default `pnpm test` to full b19 gate (mail-api/verify-runtime/pay-ops/workers)

## Commands

```bash
pnpm audit:ports
pnpm test:e2e          # smoke surfaces
pnpm test:e2e:strict   # E2E_REQUIRE_HARDENING=1 over tests/e2e/*.e2e.test.mjs
```

## Strict result

_Pending machine run on this branch._

## Explicitly skipped

- Deploy / synchronized live
- Founder self-GO
- Secrets mutation / DEPOSIT
- Workers / browser E2E (wrangler/live-adjacent)
