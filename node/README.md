# swipejobs-mcp (Node.js / TypeScript SDK + CLI + MCP)

Zero-dependency Node.js SDK, CLI, and stdio MCP server for **[SwipeJobs](https://swipejobs.ru/developers)** (Russian job search platform, unrelated to US `swipejobs.com`).

## Use as MCP Server (Claude Desktop / Cursor / Codex)

Prefer the remote Streamable HTTP endpoint `https://swipejobs.ru/mcp`, or run local stdio via `npx`:

```json
{
  "mcpServers": {
    "swipejobs": {
      "command": "npx",
      "args": ["-y", "swipejobs-mcp"]
    }
  }
}
```

## CLI

```bash
npx -y swipejobs-mcp search "frontend" --remote --salary-min 250000
npx -y swipejobs-mcp salaries frontend-razrabotchik
npx -y swipejobs-mcp categories
npx -y swipejobs-mcp stats
```

## TypeScript / JavaScript SDK

```bash
npm install swipejobs-mcp
```

```ts
import { SwipeJobsClient } from "swipejobs-mcp";

const client = new SwipeJobsClient();
const jobs = await client.searchVacancies({ q: "react", work_format: "remote", limit: 5 });
for (const item of jobs.items) {
  console.log(`${item.title} @ ${item.company} -> ${item.url}`);
}
```
