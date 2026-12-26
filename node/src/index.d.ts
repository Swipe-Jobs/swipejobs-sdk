export declare const DEFAULT_BASE_URL: string;

export type SkillLevel = "intern" | "junior" | "middle" | "senior" | "lead";
export type WorkFormat = "remote" | "hybrid" | "office";
export type EmploymentType = "full_time" | "part_time" | "freelance";
export type FraudTargetKind = "url" | "telegram" | "telegram_id" | "phone" | "email";

export interface VacancySummary {
  id: string;
  url: string;
  title: string;
  company: string | null;
  company_slug: string | null;
  company_url: string | null;
  category: string | null;
  category_name: string | null;
  skill_level: SkillLevel | null;
  work_format: string | null;
  employment_type: string | null;
  city: string | null;
  salary_min: number | null;
  salary_max: number | null;
  salary_currency: string;
  salary_period: string;
  published_at: string | null;
  snippet: string | null;
}

export interface VacancyDetail extends Omit<VacancySummary, "snippet"> {
  position: string | null;
  description: string | null;
  requirements: string | null;
  responsibilities: string | null;
  conditions: string | null;
  apply_url: string;
}

export interface SearchVacanciesParams {
  q?: string;
  category?: string;
  skill_level?: SkillLevel;
  work_format?: WorkFormat;
  employment_type?: EmploymentType;
  city?: string;
  company_slug?: string;
  salary_min?: number;
  days?: number;
  limit?: number;
  offset?: number;
}

export interface SearchVacanciesResponse {
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
  attribution: string;
  items: VacancySummary[];
}

export interface SalaryBenchmarkItem {
  category: string;
  category_name: string;
  skill_level: SkillLevel;
  p25: number | null;
  median: number | null;
  p75: number | null;
  sample_n: number;
  updated_at: string | null;
}

export interface FraudCheckResult {
  target: string;
  kind: FraudTargetKind;
  risk_score: number | null;
  risk_level: "low" | "medium" | "high" | "unknown";
  summary: string;
  complete: boolean;
  flags: Array<{ title: string; quote?: string }>;
  limitations: string[];
  disclaimer: string;
  checked_at: string;
  remaining_today: number;
  web_url: string;
}

export declare class SwipeJobsAPIError extends Error {
  statusCode: number | null;
  payload: unknown;
  constructor(message: string, statusCode?: number | null, payload?: unknown);
}

export declare class SwipeJobsClient {
  baseUrl: string;
  apiKey: string | null;
  timeoutMs: number;
  userAgent: string;
  constructor(options?: { baseUrl?: string; apiKey?: string; timeoutMs?: number; userAgent?: string });
  searchVacancies(params?: SearchVacanciesParams): Promise<SearchVacanciesResponse>;
  getVacancy(vacancyId: string): Promise<VacancyDetail>;
  listCategories(): Promise<{ total: number; items: Array<{ slug: string; name: string; open_vacancies: number; url: string }> }>;
  listCompanies(params?: { q?: string; limit?: number }): Promise<{ total: number; items: Array<{ slug: string; name: string; open_vacancies: number; url: string }> }>;
  getSalaryBenchmarks(params?: { category?: string; skill_level?: SkillLevel }): Promise<{ currency: string; period: string; calculator_url: string; total: number; items: SalaryBenchmarkItem[] }>;
  getStats(): Promise<Record<string, unknown>>;
  checkVacancyFraud(input: { target: string; kind?: FraudTargetKind; vacancy_text?: string }): Promise<FraudCheckResult>;
}
