# SwipeJobs Public API, MCP Server & SDKs (Python / Node.js)

[![SwipeJobs MCP server](https://glama.ai/mcp/servers/Swipe-Jobs/swipejobs-sdk/badges/score.svg)](https://glama.ai/mcp/servers/Swipe-Jobs/swipejobs-sdk)
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-swipe-jobs-swipejobs-sdk-6823beeb/badge.svg)](https://www.tensorblock.co/mcp/servers/github-swipe-jobs-swipejobs-sdk-6823beeb)


Official open-source SDKs, CLI tools, and MCP bridge for **[SwipeJobs](https://swipejobs.ru)** (Russian job search platform, unrelated to US shift-work app `swipejobs.com`).

- **Developer Portal & Live Docs:** https://swipejobs.ru/developers
- **Remote MCP Endpoint (Streamable HTTP):** `https://swipejobs.ru/mcp`
- **Public OpenAPI 3.1 Spec:** https://swipejobs.ru/api/v1/public/openapi.json
- **Python Package (PyPI):** `swipejobs` (zero dependencies)
- **Node.js / TypeScript Package (npm):** `swipejobs-mcp` (zero dependencies)
- **Glama MCP Directory:** https://glama.ai/mcp/servers/Swipe-Jobs/swipejobs-sdk

## What You Can Do

1. **Search open job vacancies across Russia** (remote, hybrid, office) by keywords, professional category, skill level (`intern`..`lead`), city, company, or minimum monthly RUB salary.
2. **Fetch full vacancy details** with direct apply links to `swipejobs.ru/vacancy/<id>`.
3. **Query salary benchmarks** (P25, median, P75 in RUB/month) across 50+ professions and grades.
4. **Browse active hiring companies and categories** with live vacancy counts.
5. **Run anti-scam checks** on suspicious job links, Telegram recruiter handles, emails, phones, or pasted job texts (up to 3 free checks/day per IP).

---

## 1. Remote MCP (Zero Install)

Works directly in Claude Code, Cursor, Codex, Antigravity, and any Streamable HTTP MCP client:

```json
{
  "mcpServers": {
    "swipejobs": {
      "type": "http",
      "url": "https://swipejobs.ru/mcp"
    }
  }
}
```

Available MCP tools: `search_vacancies`, `get_vacancy`, `list_categories`, `list_companies`, `get_salary_benchmarks`, `check_vacancy_fraud`.
Available MCP resources: `swipejobs://stats`, `swipejobs://categories`.

---

## 2. Python SDK, CLI & stdio MCP (`python/`)

```bash
pip install swipejobs
# or run without installing:
uvx swipejobs search "python" --remote --salary-min 250000
uvx swipejobs salaries python-razrabotchik
uvx swipejobs mcp
```

```python
from swipejobs import SwipeJobsClient

client = SwipeJobsClient()
jobs = client.search_vacancies(q="python", work_format="remote", limit=5)
for item in jobs["items"]:
    print(item["title"], "@", item["company"], "->", item["url"])
```

---

## 3. Node.js / TypeScript SDK, CLI & stdio MCP (`node/`)

```bash
npm install swipejobs-mcp
# start stdio MCP server directly:
npx -y swipejobs-mcp
# or use CLI subcommands:
npx -y swipejobs-mcp search "frontend" --remote --limit 5
npx -y swipejobs-mcp salaries frontend-razrabotchik
```

```ts
import { SwipeJobsClient } from "swipejobs-mcp";

const client = new SwipeJobsClient();
const jobs = await client.searchVacancies({ q: "react", work_format: "remote", limit: 5 });
console.log(jobs.items);
```

---

## Rate Limits & API Keys

- **Anonymous (no key, per IP):** `10 req/min`, `50 req/day` (persisted), max `limit=10`, `offset<=30`, `1` fraud check/day.
- **Free Personal API Key (`sj_live_...`):** create in 1 click at https://swipejobs.ru/developers after signing in (`30 req/min`, `300 req/day`, max `limit=20`, `offset<=80`, `3` fraud checks/day). Pass via `X-API-Key: sj_live_...` header or `SWIPEJOBS_API_KEY` env var.
- **Interactive API Reference:** https://swipejobs.ru/developers/reference
- Keep the direct `url` pointing to `https://swipejobs.ru/vacancy/<id>` when displaying vacancies to end users.

## Related Open-Source Tools

- **[safe-interview-audit](https://github.com/Swipe-Jobs/safe-interview-audit)**: zero-execution agent skill and Python pre-scanner for checking take-home repositories and ZIP archives before opening them in an IDE or AI coding agent.

## License

MIT
