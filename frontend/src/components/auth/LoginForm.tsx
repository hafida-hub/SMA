"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";
import { useTranslations } from "next-intl";

export function LoginForm() {
  const t = useTranslations("auth");
  const { login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [emailError, setEmailError] = useState<string | null>(null);
  const [passwordError, setPasswordError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setEmailError(null);
    setPasswordError(null);
    setIsLoading(true);

    try {
      await login({ email, password });
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : "Impossible de se connecter.";
      // Map common backend messages to field-specific errors when possible
      if (/email/i.test(msg) || /utilis/i.test(msg)) {
        setEmailError(msg);
      } else if (/mot de passe|password|motdepasse/i.test(msg)) {
        setPasswordError(msg);
      } else {
        setError(msg);
      }
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <Card padding="lg" className="mx-auto w-full max-w-md">
      <div className="mb-6 text-center">
        <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-indigo-50 text-indigo-700">
          <span className="text-xl">📘</span>
        </div>
        <h2 className="text-2xl font-semibold text-slate-900">{t("login_title")}</h2>
        <p className="mt-1 text-sm text-slate-600">{t("login_subtitle")}</p>
      </div>

      {error && (
        <div className="mb-4">
          <Alert variant="error">{error}</Alert>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <Input
          label={t("email_label")}
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
          error={emailError ?? undefined}
        />
        <Input
          label={t("password_label")}
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          autoComplete="current-password"
          error={passwordError ?? undefined}
        />
        <Button type="submit" className="w-full" isLoading={isLoading}>
          {t("login_button")}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        {t("no_account")} {" "}
        <Link href="/register" className="font-medium text-indigo-700 hover:underline">
          {t("register_link")}
        </Link>
      </p>
    </Card>
  );
}
