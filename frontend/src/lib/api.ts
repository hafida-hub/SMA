import { API_BASE } from "./constants";
import { getStoredToken } from "./auth";
import axios from "axios";
import type {
  AuthTokenResponse,
  LoginPayload,
  RegisterPayload,
} from "@/types/auth";

export interface UploadResponse {
  filename: string;
  path: string;
  size_mb: number;
}

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function parseError(response: Response): Promise<string> {
  try {
    const data = await response.json();
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) {
      return data.detail.map((item: { msg?: string }) => item.msg).join(", ");
    }
    return "Une erreur est survenue.";
  } catch {
    return `Erreur ${response.status}`;
  }
}

function appendTokenToPath(path: string, token: string | null): string {
  if (!token) return path;
  const separator = path.includes("?") ? "&" : "?";
  return `${path}${separator}token=${encodeURIComponent(token)}`;
}

async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = getStoredToken();
  const headers: HeadersInit = {
    ...(options.headers ?? {}),
  };

  if (token && !(options.body instanceof FormData)) {
    (headers as Record<string, string>)["Authorization"] =
      `Bearer ${token}`;
  }

  // Le backend attend le token en paramètre de requête (?token=...) sur
  // tous les endpoints protégés, pas seulement dans le header Authorization.
  const pathWithToken = appendTokenToPath(path, token);

  const response = await fetch(`${API_BASE}${pathWithToken}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    throw new ApiError(await parseError(response), response.status);
  }

  return response.json() as Promise<T>;
}

export function registerUser(payload: RegisterPayload): Promise<AuthTokenResponse> {
  return apiFetch<AuthTokenResponse>("/auth/register", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function loginUser(payload: LoginPayload): Promise<AuthTokenResponse> {
  return apiFetch<AuthTokenResponse>("/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function uploadImage(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  return apiFetch<UploadResponse>("/upload", {
    method: "POST",
    body: formData,
  });
}

// Resources API (professor)
export interface ResourceItem {
  id: string;
  problem_id: string | null;
  title: string;
  resource_type: string;
  validated: boolean;
  content_preview?: string;
}

export function createResource(payload: { problem_id?: string; title: string; content_or_url: string; resource_type: string; }): Promise<{ id: string; title: string; validated: boolean; message: string }> {
  return apiFetch(`/resources`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function listResources(problem_id?: string): Promise<ResourceItem[]> {
  const q = problem_id ? `?problem_id=${encodeURIComponent(problem_id)}` : "";
  return apiFetch<ResourceItem[]>(`/resources${q}`);
}

export function validateResource(resource_id: string): Promise<{ id: string; validated: boolean; message: string }> {
  return apiFetch(`/resources/${resource_id}/validate`, { method: "POST" });
}

export function deleteResource(resource_id: string): Promise<{ message: string }> {
  return apiFetch(`/resources/${resource_id}`, { method: "DELETE" });
}

// Analytics
export function getClassAnalytics(problem_id: string): Promise<any> {
  return apiFetch(`/analytics/class/${encodeURIComponent(problem_id)}`);
}

export interface CorrectionSummary {
  thread_id: string;
  copy_id: string;
  detected_format?: string | null;
  final_grade?: number | null;
  professor_validated: boolean;
  needs_human_review: boolean;
  created_at?: string | null;
}

export async function getCorrections(problem_id?: string): Promise<CorrectionSummary[]> {
  const token = getStoredToken();
  const params: Record<string, string> = {};
  if (problem_id) params.problem_id = problem_id;
  if (token) params.token = token;

  const url = `${API_BASE}/corrections`;
  try {
    const res = await axios.get(url, { params });
    return res.data as CorrectionSummary[];
  } catch (err: any) {
    if (err.response && err.response.data) {
      const msg = err.response.data.detail || err.response.data.message || JSON.stringify(err.response.data);
      throw new ApiError(msg, err.response.status);
    }
    throw new ApiError(err.message || "Erreur réseau", 0);
  }
}

export function getProfile(): Promise<{ id: string; email: string; full_name?: string; role: string; preferred_locale?: string }> {
  return apiFetch(`/auth/me`);
}

export function updateProfile(payload: { preferred_locale?: string }): Promise<any> {
  return apiFetch(`/auth/me`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}