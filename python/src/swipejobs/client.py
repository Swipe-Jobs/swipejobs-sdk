"""Zero-dependency HTTP client for SwipeJobs Public API v1."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional

DEFAULT_BASE_URL = "https://swipejobs.ru"


class SwipeJobsAPIError(RuntimeError):
    """Raised when the SwipeJobs Public API returns an HTTP or network error."""

    def __init__(self, message: str, status_code: Optional[int] = None, payload: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.payload = payload


class RateLimitError(SwipeJobsAPIError):
    """Raised on HTTP 429 rate limit exceeded."""

    def __init__(self, message: str, retry_after: Optional[int] = None, payload: Any = None):
        super().__init__(message, status_code=429, payload=payload)
        self.retry_after = retry_after


class SwipeJobsClient:
    """Synchronous client for https://swipejobs.ru/api/v1/public/* endpoints."""

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        api_key: Optional[str] = None,
        timeout: float = 30.0,
        user_agent: str = "swipejobs-python/0.1.1",
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = (api_key if api_key is not None else os.environ.get("SWIPEJOBS_API_KEY") or "").strip() or None
        self.timeout = timeout
        self.user_agent = user_agent

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: Optional[dict[str, Any]] = None,
        json_body: Optional[dict[str, Any]] = None,
        timeout: Optional[float] = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        if params:
            clean = {k: v for k, v in params.items() if v is not None and v != ""}
            if clean:
                url = f"{url}?{urllib.parse.urlencode(clean)}"

        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key
        data: Optional[bytes] = None
        if json_body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(json_body, ensure_ascii=False).encode("utf-8")

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as exc:
            body_txt = exc.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(body_txt)
                detail = payload.get("detail") if isinstance(payload, dict) else body_txt
            except Exception:
                payload = body_txt
                detail = body_txt or exc.reason
            if exc.code == 429:
                retry_hdr = exc.headers.get("Retry-After") if exc.headers else None
                retry_int = int(retry_hdr) if retry_hdr and retry_hdr.isdigit() else None
                raise RateLimitError(str(detail), retry_after=retry_int, payload=payload) from exc
            raise SwipeJobsAPIError(str(detail), status_code=exc.code, payload=payload) from exc
        except urllib.error.URLError as exc:
            raise SwipeJobsAPIError(f"Network error: {exc.reason}") from exc

    def search_vacancies(
        self,
        *,
        q: Optional[str] = None,
        category: Optional[str] = None,
        skill_level: Optional[str] = None,
        work_format: Optional[str] = None,
        employment_type: Optional[str] = None,
        city: Optional[str] = None,
        company_slug: Optional[str] = None,
        salary_min: Optional[int] = None,
        days: int = 30,
        limit: int = 15,
        offset: int = 0,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/api/v1/public/vacancies",
            params={
                "q": q,
                "category": category,
                "skill_level": skill_level,
                "work_format": work_format,
                "employment_type": employment_type,
                "city": city,
                "company_slug": company_slug,
                "salary_min": salary_min,
                "days": days,
                "limit": limit,
                "offset": offset,
            },
        )

    def get_vacancy(self, vacancy_id: str) -> dict[str, Any]:
        safe_id = urllib.parse.quote(str(vacancy_id).strip(), safe="")
        return self._request("GET", f"/api/v1/public/vacancies/{safe_id}")

    def list_categories(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/public/categories")

    def list_companies(self, *, q: Optional[str] = None, limit: int = 25) -> dict[str, Any]:
        return self._request("GET", "/api/v1/public/companies", params={"q": q, "limit": limit})

    def get_salary_benchmarks(
        self,
        *,
        category: Optional[str] = None,
        skill_level: Optional[str] = None,
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            "/api/v1/public/salaries",
            params={"category": category, "skill_level": skill_level},
        )

    def get_stats(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/public/stats")

    def check_vacancy_fraud(
        self,
        target: str,
        *,
        kind: str = "url",
        vacancy_text: str = "",
        timeout: float = 100.0,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/v1/public/fraud-check",
            json_body={"target": target, "kind": kind, "vacancy_text": vacancy_text},
            timeout=timeout,
        )
