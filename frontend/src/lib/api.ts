import { API_BASE } from "./constants";
import { getStoredToken } from "./auth";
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

  const response = await fetch(`${API_BASE}${path}`, {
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
