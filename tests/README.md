# Tests

- `tests/integration/`: default CI/local surface contracts (`pnpm test`).
- `tests/e2e/`: machine-local process E2E (`pnpm test:e2e`) — real child processes + sockets; no deploy/secrets.
- Workers/browser E2E packs remain optional and are not part of the default gate.
