"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import {
  clearStoredToken,
  getAuthUser,
  getRoleHomePath,
  setStoredToken,
} from "@/lib/auth";
import { loginUser, registerUser } from "@/lib/api";
import type { AuthUser, LoginPayload, RegisterPayload } from "@/types/auth";

export function useAuth() {
  const router = useRouter();
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    setUser(getAuthUser());
    setIsLoading(false);
  }, []);

  const login = useCallback(
    async (payload: LoginPayload) => {
      const response = await loginUser(payload);
      setStoredToken(response.access_token);
      const authUser = getAuthUser();
      setUser(authUser);
      if (authUser) {
        router.push(getRoleHomePath(authUser.role));
      }
    },
    [router],
  );

  const register = useCallback(
    async (payload: RegisterPayload) => {
      const response = await registerUser(payload);
      setStoredToken(response.access_token);
      const authUser = getAuthUser();
      setUser(authUser);
      if (authUser) {
        router.push(getRoleHomePath(authUser.role));
      }
    },
    [router],
  );

  const logout = useCallback(() => {
    clearStoredToken();
    setUser(null);
    router.push("/login");
  }, [router]);

  return { user, isLoading, login, register, logout };
}
