"""Automated tests for swipejobs Python SDK and stdio MCP bridge."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

SRC_DIR = str(Path(__file__).resolve().parents[1] / "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from swipejobs import SwipeJobsClient  # noqa: E402


class TestSwipeJobsLive(unittest.TestCase):
    def setUp(self):
        self.client = SwipeJobsClient(base_url=os.environ.get("SWIPEJOBS_BASE_URL", "https://swipejobs.ru"))

    def test_stats_and_categories(self):
        stats = self.client.get_stats()
        self.assertEqual(stats["service"], "SwipeJobs")
        self.assertGreater(stats["open_vacancies_30d"], 0)

        cats = self.client.list_categories()
        self.assertGreater(cats["total"], 10)
        self.assertTrue(cats["items"][0]["slug"])

    def test_search_and_detail(self):
        res = self.client.search_vacancies(q="python", work_format="remote", limit=2)
        self.assertIn("items", res)
        self.assertGreater(len(res["items"]), 0)
        first = res["items"][0]
        self.assertTrue(first["url"].startswith("https://swipejobs.ru/vacancy/"))
        for secret_field in ("contact_telegram", "contact_email", "contact_phone", "hr_contact", "source_url"):
            self.assertNotIn(secret_field, first)

        detail = self.client.get_vacancy(first["id"])
        self.assertEqual(detail["id"], first["id"])

    def test_salaries_and_companies(self):
        sal = self.client.get_salary_benchmarks(category="python-razrabotchik")
        self.assertEqual(sal["currency"], "RUB")
        self.assertGreater(sal["total"], 0)

        comps = self.client.list_companies(limit=5)
        self.assertGreater(len(comps["items"]), 0)

    def test_stdio_mcp_bridge(self):
        env = dict(os.environ, PYTHONPATH=SRC_DIR)
        reqs = "\n".join(
            [
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "test", "version": "1.0"}}}),
                json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            ]
        ) + "\n"
        proc = subprocess.run(
            [sys.executable, "-m", "swipejobs.mcp_stdio"],
            input=reqs,
            text=True,
            capture_output=True,
            env=env,
            timeout=20,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines() if line.strip()]
        self.assertEqual(len(lines), 2)
        self.assertEqual(lines[0]["result"]["serverInfo"]["name"], "swipejobs-mcp")
        tool_names = [t["name"] for t in lines[1]["result"]["tools"]]
        self.assertIn("search_vacancies", tool_names)
        self.assertIn("check_vacancy_fraud", tool_names)


if __name__ == "__main__":
    unittest.main()
