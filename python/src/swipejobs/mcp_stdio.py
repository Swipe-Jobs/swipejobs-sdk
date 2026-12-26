"""Zero-dependency stdio MCP bridge forwarding JSON-RPC 2.0 to https://swipejobs.ru/mcp."""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from typing import Optional

DEFAULT_MCP_URL = "https://swipejobs.ru/mcp"


def run_stdio_bridge(mcp_url: Optional[str] = None, api_key: Optional[str] = None) -> None:
    endpoint = (mcp_url or os.environ.get("SWIPEJOBS_MCP_URL") or DEFAULT_MCP_URL).strip()
    key = (api_key if api_key is not None else os.environ.get("SWIPEJOBS_API_KEY") or "").strip() or None
    session_id: Optional[str] = None

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            err = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
            continue

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "swipejobs-python-mcp/0.1.1",
        }
        if key:
            headers["X-API-Key"] = key
        if session_id:
            headers["Mcp-Session-Id"] = session_id

        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=110) as resp:
                sid = resp.headers.get("Mcp-Session-Id")
                if sid:
                    session_id = sid
                if resp.status == 202:
                    continue
                body = resp.read().decode("utf-8").strip()
                if body:
                    sys.stdout.write(body + "\n")
                    sys.stdout.flush()
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace").strip()
            if body.startswith("{"):
                sys.stdout.write(body + "\n")
            elif isinstance(payload, dict) and payload.get("id") is not None:
                err = {
                    "jsonrpc": "2.0",
                    "id": payload["id"],
                    "error": {"code": -32000, "message": f"HTTP {exc.code}: {body or exc.reason}"},
                }
                sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()
        except Exception as exc:
            if isinstance(payload, dict) and payload.get("id") is not None:
                err = {
                    "jsonrpc": "2.0",
                    "id": payload["id"],
                    "error": {"code": -32000, "message": str(exc)},
                }
                sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
                sys.stdout.flush()


def main() -> None:
    run_stdio_bridge()


if __name__ == "__main__":
    main()
