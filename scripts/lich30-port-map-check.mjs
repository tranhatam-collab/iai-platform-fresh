#!/usr/bin/env node
/**
 * LICH30 machine-only port map uniqueness check.
 * Does not bind sockets or deploy; fails if two local defaults share a port.
 */
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

/** Canonical local defaults for Node surfaces in this monorepo. */
const PORT_MAP = [
  { name: "root", env: "ROOT_PORT", port: 4310, file: "apps/root/src/index.ts" },
  { name: "noos-commerce-mock", env: "NOOS_COMMERCE_MOCK_PORT", port: 4311, file: "scripts/noos-commerce-dev-stack.mjs" },
  { name: "home", env: "HOME_PORT", port: 4320, file: "apps/home/src/index.ts" },
  { name: "web", env: "WEB_PORT", port: 4330, file: "apps/web/src/index.ts" },
  { name: "dash", env: "DASH_PORT", port: 4340, file: "apps/dash/src/index.ts" },
  { name: "app", env: "APP_PORT", port: 4350, file: "apps/app/src/index.ts" },
  { name: "flow", env: "FLOW_PORT", port: 4360, file: "apps/flow/src/index.ts" },
  { name: "docs", env: "DOCS_PORT", port: 4370, file: "apps/docs/src/index.ts" },
  { name: "developer", env: "DEVELOPER_PORT", port: 4380, file: "apps/developer/src/index.ts" },
  { name: "pay", env: "PAY_PORT", port: 4390, file: "apps/pay/src/index.ts" },
  { name: "nft", env: "NFT_PORT", port: 4400, file: "apps/nft/src/index.ts" },
  { name: "noos-web", env: "NOOS_WEB_PORT", port: 4410, file: "apps/noos-web/src/server.ts" },
  { name: "mail-api / api.flow", env: "API_FLOW_PORT", port: 8787, file: "scripts/web-dev-stack.mjs" },
  { name: "mail-smtp", env: "MAIL_SMTP_PORT", port: 587, file: "apps/mail-smtp/.env.example" },
  { name: "mail-smtp-secure", env: "MAIL_SMTP_SECURE_PORT", port: 465, file: "apps/mail-smtp/.env.example" },
  { name: "mail-smtp-metrics", env: "MAIL_SMTP_METRICS_PORT", port: 9090, file: "apps/mail-smtp/.env.example" },
  { name: "mail-smtp-health", env: "MAIL_SMTP_HEALTH_PORT", port: 9091, file: "apps/mail-smtp/.env.example" }
];

const failures = [];
const byPort = new Map();

for (const entry of PORT_MAP) {
  const abs = path.join(root, entry.file);
  let text = "";
  try {
    text = readFileSync(abs, "utf8");
  } catch {
    failures.push(`missing source file for ${entry.name}: ${entry.file}`);
    continue;
  }

  const patterns = [
    new RegExp(`${entry.env}[^\\n]{0,80}${entry.port}`),
    new RegExp(`parsePort\\([^\\n]*${entry.env}[^\\n]*,\\s*${entry.port}\\)`),
    new RegExp(`${entry.env}\\s*\\?\\?\\s*["']?${entry.port}`),
    new RegExp(`Number\\(process\\.env\\.${entry.env}\\s*\\?\\?\\s*["']?${entry.port}`)
  ];
  if (!patterns.some((pattern) => pattern.test(text))) {
    failures.push(
      `${entry.name}: expected default ${entry.port} via ${entry.env} in ${entry.file}`
    );
  }

  const owners = byPort.get(entry.port) ?? [];
  owners.push(entry.name);
  byPort.set(entry.port, owners);
}

for (const [port, owners] of byPort) {
  if (owners.length > 1) {
    failures.push(`port ${port} claimed by multiple surfaces: ${owners.join(", ")}`);
  }
}

console.log("LICH30 port map");
for (const entry of PORT_MAP) {
  console.log(`  ${String(entry.port).padStart(5)}  ${entry.name.padEnd(22)} ${entry.env}`);
}

if (failures.length > 0) {
  console.error("\nPORT MAP CHECK FAILED");
  for (const failure of failures) {
    console.error(`  - ${failure}`);
  }
  process.exit(1);
}

console.log("\nPORT MAP CHECK OK (unique defaults)");
process.exit(0);
