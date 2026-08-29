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

export function RegisterForm() {
  const { register } = useAuth();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>("etudiant");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError(null);
    setIsLoading(true);

    try {
      await register({ email, password, full_name: fullName, role });
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : "Impossible de créer le compte.",
      );
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <Card className="mx-auto max-w-md">
      <h2 className="mb-6 text-xl font-semibold text-slate-900">Inscription</h2>

      {error && <Alert variant="error">{error}</Alert>}

      <form onSubmit={handleSubmit} className="mt-4 space-y-4">
        <Input
          label="Nom complet"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          required
          autoComplete="name"
        />
        <Input
          label="Email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
        />
        <Input
          label="Mot de passe"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={6}
          autoComplete="new-password"
        />
        <Select
          label="Rôle"
          value={role}
          onChange={(e) => setRole(e.target.value as UserRole)}
          options={[
            { value: "etudiant", label: "Étudiant" },
            { value: "professeur", label: "Professeur" },
          ]}
        />
        <Button type="submit" className="w-full" isLoading={isLoading}>
          Créer mon compte
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-slate-600">
        Déjà un compte ?{" "}
        <Link href="/login" className="font-medium text-indigo-700 hover:underline">
          Se connecter
        </Link>
      </p>
    </Card>
  );
}
