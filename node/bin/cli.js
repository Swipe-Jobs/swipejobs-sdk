#!/usr/bin/env node
import { DEFAULT_BASE_URL, SwipeJobsClient } from "../src/index.js";
import { runStdioBridge } from "../src/mcp-stdio.js";

function parseFlags(argv) {
  const positional = [];
  const flags = {};
  for (let i = 0; i < argv.length; i++) {
    const tok = argv[i];
    if (tok.startsWith("--")) {
      const key = tok.slice(2);
      const next = argv[i + 1];
      if (!next || next.startsWith("--")) {
        flags[key] = true;
      } else {
        flags[key] = next;
        i++;
      }
    } else {
      positional.push(tok);
    }
  }
  return { positional, flags };
}

function usage() {
  console.log(`Usage:
  swipejobs-mcp                           Start stdio MCP server (default)
  swipejobs-mcp mcp [--mcp-url URL]       Start stdio MCP server
  swipejobs-mcp search [query] [--remote] [--category SLUG] [--level LEVEL] [--salary-min N] [--limit N] [--json]
  swipejobs-mcp vacancy <uuid>
  swipejobs-mcp categories [--json]
  swipejobs-mcp companies [query] [--limit N] [--json]
  swipejobs-mcp salaries [category] [--level LEVEL] [--json]
  swipejobs-mcp stats
  swipejobs-mcp fraud-check <target> [--kind url|telegram|email|phone] [--text TEXT]`);
}

async function main() {
  const argv = process.argv.slice(2);
  if (argv.length === 0) {
    await runStdioBridge();
    return;
  }

  const cmd = argv[0];
  if (cmd === "-h" || cmd === "--help" || cmd === "help") {
    usage();
    return;
  }

  const { positional, flags } = parseFlags(argv.slice(1));
  const baseUrl = typeof flags["base-url"] === "string" ? flags["base-url"] : DEFAULT_BASE_URL;
  const apiKey = typeof flags["api-key"] === "string" ? flags["api-key"] : undefined;

  if (cmd === "mcp") {
    const mcpUrl = typeof flags["mcp-url"] === "string" ? flags["mcp-url"] : `${baseUrl.replace(/\/+$/, "")}/mcp`;
    await runStdioBridge(mcpUrl, apiKey);
    return;
  }

  const client = new SwipeJobsClient({ baseUrl, apiKey });
  const asJson = Boolean(flags.json);

  if (cmd === "search") {
    const data = await client.searchVacancies({
      q: positional[0],
      category: flags.category,
      skill_level: flags.level,
      work_format: flags.remote ? "remote" : flags.format,
      city: flags.city,
      company_slug: flags.company,
      salary_min: flags["salary-min"] ? Number(flags["salary-min"]) : undefined,
      days: flags.days ? Number(flags.days) : 30,
      limit: flags.limit ? Number(flags.limit) : 10,
      offset: flags.offset ? Number(flags.offset) : 0,
    });
    if (asJson) {
      console.log(JSON.stringify(data, null, 2));
      return;
    }
    console.log(`Found ${data.total} open vacancies (showing ${data.items.length}):\n`);
    data.items.forEach((item, i) => {
      const comp = item.company ? ` @ ${item.company}` : "";
      console.log(`${i + 1}. ${item.title}${comp}`);
      console.log(`   Format: ${item.work_format || "-"} | City: ${item.city || "-"} | URL: ${item.url}\n`);
    });
    return;
  }

  if (cmd === "vacancy") {
    if (!positional[0]) throw new Error("vacancy UUID is required");
    console.log(JSON.stringify(await client.getVacancy(positional[0]), null, 2));
    return;
  }

  if (cmd === "categories") {
    const data = await client.listCategories();
    if (asJson) {
      console.log(JSON.stringify(data, null, 2));
      return;
    }
    for (const c of data.items) {
      console.log(`${c.slug.padEnd(30)} ${String(c.open_vacancies).padStart(5)}  ${c.name}`);
    }
    return;
  }

  if (cmd === "companies") {
    const data = await client.listCompanies({
      q: positional[0],
      limit: flags.limit ? Number(flags.limit) : 20,
    });
    console.log(JSON.stringify(data, null, 2));
    return;
  }

  if (cmd === "salaries") {
    const data = await client.getSalaryBenchmarks({
      category: positional[0],
      skill_level: flags.level,
    });
    console.log(JSON.stringify(data, null, 2));
    return;
  }

  if (cmd === "stats") {
    console.log(JSON.stringify(await client.getStats(), null, 2));
    return;
  }

  if (cmd === "fraud-check") {
    if (!positional[0]) throw new Error("target URL or contact is required");
    const data = await client.checkVacancyFraud({
      target: positional[0],
      kind: typeof flags.kind === "string" ? flags.kind : "url",
      vacancy_text: typeof flags.text === "string" ? flags.text : "",
    });
    console.log(JSON.stringify(data, null, 2));
    return;
  }

  usage();
  process.exitCode = 1;
}

main().catch((err) => {
  console.error(`Error: ${err instanceof Error ? err.message : String(err)}`);
  process.exitCode = 1;
});
