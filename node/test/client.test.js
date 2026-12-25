import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { SwipeJobsClient } from "../src/index.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const CLI_PATH = path.resolve(__dirname, "../bin/cli.js");

test("SwipeJobsClient fetches live stats, vacancies, and salary benchmarks", async () => {
  const client = new SwipeJobsClient();
  const stats = await client.getStats();
  assert.equal(stats.service, "SwipeJobs");
  assert.ok(stats.open_vacancies_30d > 0);

  const jobs = await client.searchVacancies({ q: "python", work_format: "remote", limit: 2 });
  assert.ok(jobs.items.length > 0);
  const first = jobs.items[0];
  assert.ok(first.url.startsWith("https://swipejobs.ru/vacancy/"));
  assert.equal(first.contact_telegram, undefined);
  assert.equal(first.hr_contact, undefined);

  const detail = await client.getVacancy(first.id);
  assert.equal(detail.id, first.id);

  const sal = await client.getSalaryBenchmarks({ category: "python-razrabotchik" });
  assert.equal(sal.currency, "RUB");
  assert.ok(sal.items.length > 0);
});

test("CLI stdio MCP bridge handles initialize and tools/list", () => {
  const input = [
    JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "node-test", version: "1.0" } } }),
    JSON.stringify({ jsonrpc: "2.0", method: "notifications/initialized" }),
    JSON.stringify({ jsonrpc: "2.0", id: 2, method: "tools/list", params: {} }),
  ].join("\n") + "\n";

  const proc = spawnSync(process.execPath, [CLI_PATH], { input, encoding: "utf-8", timeout: 20_000 });
  assert.equal(proc.status, 0, proc.stderr);
  const lines = proc.stdout.trim().split("\n").map((l) => JSON.parse(l));
  assert.equal(lines.length, 2);
  assert.equal(lines[0].result.serverInfo.name, "swipejobs-mcp");
  const names = lines[1].result.tools.map((t) => t.name);
  assert.ok(names.includes("search_vacancies"));
  assert.ok(names.includes("check_vacancy_fraud"));
});
