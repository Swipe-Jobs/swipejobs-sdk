"""Command-line interface for SwipeJobs Public API and stdio MCP server."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .client import DEFAULT_BASE_URL, SwipeJobsAPIError, SwipeJobsClient
from .mcp_stdio import run_stdio_bridge


def _fmt_salary(item: dict) -> str:
    smin, smax = item.get("salary_min"), item.get("salary_max")
    cur = item.get("salary_currency") or "RUB"
    if smin and smax:
        return f"{smin:,} - {smax:,} {cur}".replace(",", " ")
    if smin:
        return f"от {smin:,} {cur}".replace(",", " ")
    if smax:
        return f"до {smax:,} {cur}".replace(",", " ")
    return "не указана"


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="swipejobs", description="SwipeJobs Public API CLI & MCP server")
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help="API base URL (default: https://swipejobs.ru)")
    p.add_argument("--api-key", default=None, help="Personal API key (or set SWIPEJOBS_API_KEY)")
    p.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("search", help="Search open job vacancies")
    sp.add_argument("query", nargs="?", default=None, help="Search keywords")
    sp.add_argument("--category", default=None)
    sp.add_argument("--level", dest="skill_level", choices=["intern", "junior", "middle", "senior", "lead"])
    sp.add_argument("--format", dest="work_format", choices=["remote", "hybrid", "office"])
    sp.add_argument("--remote", action="store_true", help="Shortcut for --format remote")
    sp.add_argument("--city", default=None)
    sp.add_argument("--company", dest="company_slug", default=None)
    sp.add_argument("--salary-min", type=int, default=None)
    sp.add_argument("--days", type=int, default=30)
    sp.add_argument("--limit", type=int, default=10)
    sp.add_argument("--offset", type=int, default=0)

    vp = sub.add_parser("vacancy", help="Show details of a single vacancy by UUID")
    vp.add_argument("vacancy_id")

    sub.add_parser("categories", help="List categories with open vacancy counts")

    cp = sub.add_parser("companies", help="List active hiring companies")
    cp.add_argument("query", nargs="?", default=None)
    cp.add_argument("--limit", type=int, default=20)

    sal = sub.add_parser("salaries", help="Show monthly RUB salary benchmarks (P25/median/P75)")
    sal.add_argument("category", nargs="?", default=None)
    sal.add_argument("--level", dest="skill_level", choices=["intern", "junior", "middle", "senior", "lead"])

    sub.add_parser("stats", help="Show live Russian job market pulse")

    fc = sub.add_parser("fraud-check", help="Check a job link or recruiter contact for scam risk")
    fc.add_argument("target", help="Vacancy URL, @telegram, email, or phone")
    fc.add_argument("--kind", choices=["url", "telegram", "telegram_id", "phone", "email"], default="url")
    fc.add_argument("--text", default="", help="Optional job description text")

    mp = sub.add_parser("mcp", help="Run stdio MCP server bridging to https://swipejobs.ru/mcp")
    mp.add_argument("--mcp-url", default=None)
    return p


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    if args.command == "mcp":
        run_stdio_bridge(args.mcp_url or f"{args.base_url.rstrip('/')}/mcp", api_key=args.api_key)
        return 0

    client = SwipeJobsClient(base_url=args.base_url, api_key=args.api_key)
    try:
        if args.command == "search":
            wf = "remote" if args.remote else args.work_format
            data = client.search_vacancies(
                q=args.query,
                category=args.category,
                skill_level=args.skill_level,
                work_format=wf,
                city=args.city,
                company_slug=args.company_slug,
                salary_min=args.salary_min,
                days=args.days,
                limit=args.limit,
                offset=args.offset,
            )
            if args.as_json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
                return 0
            print(f"Found {data['total']} open vacancies (showing {len(data['items'])}):\n")
            for idx, item in enumerate(data["items"], 1):
                comp = f" @ {item['company']}" if item.get("company") else ""
                print(f"{idx}. {item['title']}{comp}")
                print(f"   Salary: {_fmt_salary(item)} | Format: {item.get('work_format')} | City: {item.get('city') or '-'}")
                print(f"   {item['url']}\n")
            return 0

        if args.command == "vacancy":
            data = client.get_vacancy(args.vacancy_id)
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return 0

        if args.command == "categories":
            data = client.list_categories()
            if args.as_json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
                return 0
            for item in data["items"]:
                print(f"{item['slug']:30s} {item['open_vacancies']:5d}  {item['name']}")
            return 0

        if args.command == "companies":
            data = client.list_companies(q=args.query, limit=args.limit)
            if args.as_json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
                return 0
            for item in data["items"]:
                print(f"{item['slug']:28s} {item['open_vacancies']:4d}  {item['name']} ({item['url']})")
            return 0

        if args.command == "salaries":
            data = client.get_salary_benchmarks(category=args.category, skill_level=args.skill_level)
            if args.as_json:
                print(json.dumps(data, ensure_ascii=False, indent=2))
                return 0
            for item in data["items"]:
                p25 = f"{item['p25']:,}".replace(",", " ") if item.get("p25") else "-"
                med = f"{item['median']:,}".replace(",", " ") if item.get("median") else "-"
                p75 = f"{item['p75']:,}".replace(",", " ") if item.get("p75") else "-"
                print(f"{item['category']:28s} {item['skill_level']:8s} P25={p25:>9s}  MED={med:>9s}  P75={p75:>9s} RUB")
            return 0

        if args.command == "stats":
            data = client.get_stats()
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return 0

        if args.command == "fraud-check":
            data = client.check_vacancy_fraud(args.target, kind=args.kind, vacancy_text=args.text)
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return 0
    except SwipeJobsAPIError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
