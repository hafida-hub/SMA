"use client";

import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { Button } from "@/components/ui/Button";

interface AppShellProps {
  title: string;
  subtitle?: React.ReactNode;
  children: React.ReactNode;
}

export function AppShell({ title, subtitle, children }: AppShellProps) {
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4 sm:px-6">
          <div>
            <Link href="/" className="text-lg font-semibold text-indigo-800">
              SMA Tuteur
            </Link>
            <p className="text-xs text-slate-500">
              Système multi-agents pédagogique
            </p>
          </div>
          {user && (
            <div className="flex items-center gap-4">
              <nav className="hidden sm:flex items-center gap-3">
                {user.role === "professeur" && (
                  <>
                    <Link href="/professor/dashboard" className="text-sm text-slate-600 hover:text-indigo-700">Dashboard</Link>
                    <Link href="/professor/resources" className="text-sm text-slate-600 hover:text-indigo-700">Ressources</Link>
                    <Link href="/professor/analytics" className="text-sm text-slate-600 hover:text-indigo-700">Analytics</Link>
                  </>
                )}
              </nav>
              <span className="hidden text-sm text-slate-600 sm:inline">
                {user.role === "professeur" ? "Professeur" : "Étudiant"}
              </span>
              <Button variant="ghost" size="sm" onClick={logout}>
                Déconnexion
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
