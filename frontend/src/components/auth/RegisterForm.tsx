"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { ApiError } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Select } from "@/components/ui/Select";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";
import type { UserRole } from "@/types/auth";
import { useTranslations } from "next-intl";

export function RegisterForm() {
  const t = useTranslations("register");
  const { register } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>("etudiant");
  const [error, setError] = useState<string | null>(null);
  const [fullNameError, setFullNameError] = useState<string | null>(null);
  const [emailError, setEmailError] = useState<string | null>(null);
  const [passwordError, setPasswordError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setFullNameError(null);
    setEmailError(null);
    setPasswordError(null);
    setIsLoading(true);

    try {
      await register({ email, password, full_name: fullName, role });
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : "Impossible de créer le compte.";
      if (/nom|name/i.test(msg)) setFullNameError(msg);
      else if (/email|adresse mail|utilis/i.test(msg)) setEmailError(msg);
      else if (/mot de passe|password|motdepasse/i.test(msg)) setPasswordError(msg);
      else setError(msg);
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
        <h2 className="text-2xl font-semibold text-slate-900">{t("title")}</h2>
        <p className="mt-1 text-sm text-slate-600">{t("subtitle")}</p>
      </div>

      {error && <Alert variant="error">{error}</Alert>}

      <form onSubmit={handleSubmit} className="mt-4 space-y-4">
        <Input
          label={t("full_name")}
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          required
          autoComplete="name"
          error={fullNameError ?? undefined}
        />
        <Input
          label={t("email")}
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
          error={emailError ?? undefined}
        />
        <Input
          label={t("password")}
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={6}
          autoComplete="new-password"
          error={passwordError ?? undefined}
        />
        <Select
          label={t("role")}
          value={role}
          onChange={(e) => setRole(e.target.value as UserRole)}
          options={[
            { value: "etudiant", label: t("role_student") },
            { value: "professeur", label: t("role_professor") },
          ]}
        />
        <Button type="submit" className="w-full" isLoading={isLoading}>
          {t("create_account")}
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        {t("already_account")} {" "}
        <Link href="/login" className="font-medium text-indigo-700 hover:underline">
          {t("login")}
        </Link>
      </p>
    </Card>
  );
}
