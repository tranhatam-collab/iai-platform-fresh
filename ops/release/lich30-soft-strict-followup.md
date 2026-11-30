# LICH30 soft follow-up (strict / cross-surface hardening)

Date: 2026-11-30
Mode: máy only — no deploy, no self-GO, no secrets/DEPOSIT
Branch: `cursor/lich30-soft-mail-auth-a89a`
Base: `cursor/lich30-soft-strict-a7f2` @ `5ea3aa5` (289/299, 1 mail-api hard fail)

## Intent

Soft-land the mail-api persisted message-read API-key gate from `ad696a4` so
`GET /v1/messages/:id` keyless → **401**, then re-run `pnpm test:e2e:strict`.

## Landed on this branch

- Soft-land only: `assertApiAuthorization` before persisted `GET /v1/messages/:id[/events]`
  (same bearer as `POST /v1/send`); keyless → 401, unset key → 503
- Integration: `flow-mail-api-send` detail/events reads send `Authorization: Bearer …`
- Docs: `MAIL_API_KEY` covers persisted message reads in `apps/mail-api/deploy/README.md`
- Did **not** cherry-pick the rest of `ad696a4` (SMTP internal token, body caps,
  constant-time compare, compose/webhook edge cases)

## Prior soft-strict landings (still on base)

- Malformed-URL / unhandled-rejection guards on home/app/flow/docs/nft/developer/dash/root/pay/web/noos-web
- Baseline `x-content-type-options: nosniff` (+ referrer-policy; HTML `x-frame-options` where applicable)
- noos-web buyer XSS sink hardening + `http-server` extract (default port kept at **4410**)
- web `POST /v1/site/generate` rejects non-object JSON (`null`/array/scalar → 400)
- Integration suites: `server-hardening-*.test.mjs` + `test:hardening` script

## Strict result

Pending re-run on this branch (recorded below after `pnpm test:e2e:strict`).

## Explicitly skipped

- Deploy / synchronized live
- Founder self-GO
- Secrets mutation / DEPOSIT
- Full mail-api security cherry-pick (`ad696a4` remainder)

## Next (machine-safe)

1. Confirm `pnpm test:e2e:strict` hard-fail count is 0 (mail keyless read green).
2. Convert or close the 8 `# TODO` e2e known-gaps with targeted surface/mail fixes (or keep TODO until product owns them).
3. Only then consider founder GO / synchronized-live checklist (human); still no self-GO from máy.
