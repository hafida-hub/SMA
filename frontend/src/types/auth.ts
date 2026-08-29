export type UserRole = "etudiant" | "professeur";

export interface AuthTokenResponse {
  access_token: string;
  token_type: "bearer";
}

export interface RegisterPayload {
  email: string;
  password: string;
  full_name: string;
  role: UserRole;
}

export interface LoginPayload {
  email: string;
  password: string;
}

export interface JwtPayload {
  sub: string;
  role: UserRole;
  exp: number;
}

export interface AuthUser {
  id: string;
  role: UserRole;
}
