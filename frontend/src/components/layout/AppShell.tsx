"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { useAuth } from "@/hooks/useAuth";
import { Button } from "@/components/ui/Button";

interface AppShellProps {
  title: string;
  subtitle?: React.ReactNode;
  children: React.ReactNode;
}

export function AppShell({ title, subtitle, children }: AppShellProps) {
  const { user, logout } = useAuth();
  const t = useTranslations("app");
  const nav = useTranslations("nav");

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
          <div>
            <Link href="/" className="text-lg font-semibold text-indigo-800">{t("title")}</Link>
            <p className="text-xs text-slate-500">{t("description")}</p>
          </div>
          {user && (
            <div className="flex items-center gap-4">
              {user.role === "professeur" && (
                <nav className="hidden sm:flex items-center gap-3">
                  <Link href="/professor/dashboard" className="text-sm text-slate-700 hover:text-indigo-700">{nav("dashboard")}</Link>
                  <Link href="/professor/resources" className="text-sm text-slate-700 hover:text-indigo-700">{nav("resources")}</Link>
                  <Link href="/professor/analytics" className="text-sm text-slate-700 hover:text-indigo-700">{nav("analytics")}</Link>
                </nav>
              )}
              <span className="hidden text-sm text-slate-600 sm:inline">
                {user.role === "professeur" ? nav("management_professor") ?? "Professeur" : nav("management_student") ?? "Étudiant"}
              </span>
              <Button variant="ghost" size="sm" onClick={logout}>
                {nav("logout")}
              </Button>
            </div>
          )}
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">
        <div className="mb-8">
          <h1 className="text-2xl font-semibold text-slate-900">{title}</h1>
          {subtitle && (
            <div className="mt-1 text-sm text-slate-600">{subtitle}</div>
          )}
        </div>
        {children}
      </main>
    </div>
  );
}
