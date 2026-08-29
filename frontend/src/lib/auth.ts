import { TOKEN_STORAGE_KEY } from "./constants";
import type { AuthUser, JwtPayload, UserRole } from "@/types/auth";

function decodeBase64Url(value: string): string {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = normalized.padEnd(
    normalized.length + ((4 - (normalized.length % 4)) % 4),
    "=",
  );
  return atob(padded);
}

export function decodeJwt(token: string): JwtPayload | null {
  try {
    const payload = token.split(".")[1];
    if (!payload) return null;
    return JSON.parse(decodeBase64Url(payload)) as JwtPayload;
  } catch {
    return null;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function setStoredToken(token: string): void {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
}

export function clearStoredToken(): void {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
}

export function getAuthUser(): AuthUser | null {
  const token = getStoredToken();
  if (!token) return null;

  const payload = decodeJwt(token);
  if (!payload?.sub || !payload.role) return null;

  if (payload.exp * 1000 < Date.now()) {
    clearStoredToken();
    return null;
  }

  return { id: payload.sub, role: payload.role };
}

export function getRoleHomePath(role: UserRole): string {
  return role === "professeur" ? "/professor/dashboard" : "/student";
}
