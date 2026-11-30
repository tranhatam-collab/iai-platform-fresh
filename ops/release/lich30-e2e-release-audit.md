# LICH30 FULL E2E → Release (machine-only audit)

Date: 2026-11-30
Mode: máy only — no deploy, no self-GO, no secrets mutation
Branch intent: `cursor/lich30-e2e-audit-*`

## Verdict

`NOT_READY_FOR_RELEASE` — machine smoke E2E restored; hardening/strict lane + founder GO still open.

## Scope executed

| Step | Result |
| --- | --- |
| Port uniqueness | Fixed NFT `4380→4400`, noos-web `4320→4410`; `pnpm audit:ports` OK |
| Machine E2E harness | Brought from unmerged `claude/team1-b19-browser-e2e` (support + suites) |
| `pnpm test:e2e` (smoke) | Surfaces suite; hardening/malformed/sitemap gated behind `E2E_REQUIRE_HARDENING` |
| `pnpm test:e2e:strict` | Full `tests/e2e/*.e2e.test.mjs` — expects unmerged server hardening |
| Safe web headers | `apps/web` JSON/HTML responses now set `cache-control: no-store` + `nosniff` |
| Workers / browser E2E | Deferred (wrangler/live-adjacent; out of máy-only safe lane) |
| Deploy / secrets / self-GO | Explicitly skipped |
| `ai-release.yml` | Scaffold remains inactive unless `AI_RELEASE_ENABLED` + human approval |

## Port map (local defaults)

| Port | Surface | Env |
| --- | --- | --- |
| 4310 | root | `ROOT_PORT` |
| 4311 | noos commerce mock | `NOOS_COMMERCE_MOCK_PORT` |
| 4320 | home | `HOME_PORT` |
| 4330 | web | `WEB_PORT` |
| 4340 | dash | `DASH_PORT` |
| 4350 | app | `APP_PORT` |
| 4360 | flow | `FLOW_PORT` |
| 4370 | docs | `DOCS_PORT` |
| 4380 | developer | `DEVELOPER_PORT` |
| 4390 | pay | `PAY_PORT` |
| 4400 | nft | `NFT_PORT` |
| 4410 | noos-web | `NOOS_WEB_PORT` |
| 8787 | mail-api / api.flow | `API_FLOW_PORT` / `PORT` |
| 587 / 465 | mail-smtp | `MAIL_SMTP_PORT` / `MAIL_SMTP_SECURE_PORT` |
| 9090 / 9091 | smtp metrics/health | `MAIL_SMTP_*` |

## Relation to `iai.one-platform`

| | `iai-platform-fresh` | `iai.one-platform` |
| --- | --- | --- |
| Role | Mail/commerce/runtime monorepo + multi-surface `*.iai.one` shells | Separate Next/Workers product (courses, feed, marketplace) |
| Runtime | Node surface apps + mail-smtp/worker + nested pay/trust | Cloudflare Workers API + Pages web |
| Shared | Brand/domain family (`iai.one`), pay/verify concepts | Not a drop-in sibling of this E2E harness |
| Release coupling | Independent; do not treat one-platform green as this repo GO | Independent deploy workflows |

Conclusion: compare for product boundary clarity only — not a substitute E2E gate for this repo.

## Known blockers (still open)

1. Cross-surface `x-content-type-options` / malformed-URL handling still missing on most shells (present on unmerged `claude/team1-b19-browser-e2e` server diffs).
2. `tests/integration/cios-release-evidence.test.mjs` requires sibling `../cios.iai.one` workspace.
3. Founder GO / synchronized live checklist (`ops/release/synchronized-live-deploy.md`) still required before any deploy.
4. Private `docs/noos` fixtures required for noos-web E2E (suite skips when absent).

## Machine commands (safe)

```bash
pnpm audit:ports
pnpm test:nft
pnpm test:e2e          # smoke surfaces; máy only
# pnpm test:e2e:strict # optional; expected fail until hardening merges
```
