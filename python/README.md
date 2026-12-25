# swipejobs (Python SDK + CLI + MCP)

Zero-dependency Python client, CLI, and stdio MCP server for the **[SwipeJobs Public API](https://swipejobs.ru/developers)** (Russian job search platform, unrelated to US `swipejobs.com`).

## Install

```bash
pip install swipejobs
```

Or run directly with `uvx`:

```bash
uvx swipejobs search "python" --remote --salary-min 250000
uvx swipejobs salaries python-razrabotchik
uvx swipejobs mcp
```

## Python SDK

```python
from swipejobs import SwipeJobsClient

client = SwipeJobsClient()
res = client.search_vacancies(q="python", work_format="remote", limit=5)
for job in res["items"]:
    print(f"{job['title']} @ {job['company']} -> {job['url']}")

salaries = client.get_salary_benchmarks(category="python-razrabotchik")
print(salaries["items"])
```

## MCP Client Config (Claude Desktop / Cursor / Codex)

Prefer the remote Streamable HTTP endpoint `https://swipejobs.ru/mcp`, or use local stdio:

```json
{
  "mcpServers": {
    "swipejobs": {
      "command": "uvx",
      "args": ["swipejobs", "mcp"]
    }
  }
}
```
