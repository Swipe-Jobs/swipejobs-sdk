/**
 * Zero-dependency client for SwipeJobs Public API v1 (https://swipejobs.ru/developers).
 */

export const DEFAULT_BASE_URL = "https://swipejobs.ru";

export class SwipeJobsAPIError extends Error {
  /**
   * @param {string} message
   * @param {number | null} [statusCode]
   * @param {unknown} [payload]
   */
  constructor(message, statusCode = null, payload = null) {
    super(message);
    this.name = "SwipeJobsAPIError";
    this.statusCode = statusCode;
    this.payload = payload;
  }
}

export class SwipeJobsClient {
  /**
   * @param {{ baseUrl?: string; apiKey?: string; timeoutMs?: number; userAgent?: string }} [options]
   */
  constructor(options = {}) {
    this.baseUrl = (options.baseUrl || DEFAULT_BASE_URL).replace(/\/+$/, "");
    const rawKey = options.apiKey !== undefined ? options.apiKey : (typeof process !== "undefined" ? process.env.SWIPEJOBS_API_KEY : undefined);
    this.apiKey = rawKey ? String(rawKey).trim() || null : null;
    this.timeoutMs = options.timeoutMs ?? 30_000;
    this.userAgent = options.userAgent || "swipejobs-node/0.1.1";
  }

  /**
   * @param {string} method
   * @param {string} path
   * @param {{ params?: Record<string, unknown>; body?: unknown; timeoutMs?: number }} [opts]
   */
  async _request(method, path, opts = {}) {
    const url = new URL(`${this.baseUrl}${path}`);
    if (opts.params) {
      for (const [k, v] of Object.entries(opts.params)) {
        if (v !== undefined && v !== null && v !== "") {
          url.searchParams.set(k, String(v));
        }
      }
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), opts.timeoutMs ?? this.timeoutMs);
    const headers = {
      Accept: "application/json",
      "User-Agent": this.userAgent,
    };
    if (this.apiKey) {
      headers["X-API-Key"] = this.apiKey;
    }
    let body;
    if (opts.body !== undefined) {
      headers["Content-Type"] = "application/json";
      body = JSON.stringify(opts.body);
    }

    try {
      const res = await fetch(url, { method, headers, body, signal: controller.signal });
      const text = await res.text();
      let payload = null;
      try {
        payload = text ? JSON.parse(text) : {};
      } catch {
        payload = text;
      }
      if (!res.ok) {
        const detail =
          payload && typeof payload === "object" && "detail" in payload
            ? String(payload.detail)
            : text || `HTTP ${res.status}`;
        throw new SwipeJobsAPIError(detail, res.status, payload);
      }
      return payload;
    } catch (err) {
      if (err instanceof SwipeJobsAPIError) throw err;
      throw new SwipeJobsAPIError(err instanceof Error ? err.message : String(err));
    } finally {
      clearTimeout(timer);
    }
  }

  /** @param {Record<string, unknown>} [params] */
  searchVacancies(params = {}) {
    return this._request("GET", "/api/v1/public/vacancies", { params });
  }

  /** @param {string} vacancyId */
  getVacancy(vacancyId) {
    return this._request("GET", `/api/v1/public/vacancies/${encodeURIComponent(String(vacancyId).trim())}`);
  }

  listCategories() {
    return this._request("GET", "/api/v1/public/categories");
  }

  /** @param {{ q?: string; limit?: number }} [params] */
  listCompanies(params = {}) {
    return this._request("GET", "/api/v1/public/companies", { params });
  }

  /** @param {{ category?: string; skill_level?: string }} [params] */
  getSalaryBenchmarks(params = {}) {
    return this._request("GET", "/api/v1/public/salaries", { params });
  }

  getStats() {
    return this._request("GET", "/api/v1/public/stats");
  }

  /** @param {{ target: string; kind?: string; vacancy_text?: string }} input */
  checkVacancyFraud(input) {
    return this._request("POST", "/api/v1/public/fraud-check", {
      body: {
        target: input.target,
        kind: input.kind || "url",
        vacancy_text: input.vacancy_text || "",
      },
      timeoutMs: 100_000,
    });
  }
}
