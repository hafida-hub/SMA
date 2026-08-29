"use client";

import Link from "next/link";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { CorrectionForm } from "@/components/professor/CorrectionForm";

export default function NewCorrectionPage() {
  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell
          title="Nouvelle correction"
          subtitle={
            <>
              <Link
                href="/professor/dashboard"
                className="text-indigo-700 hover:underline"
              >
                ← Retour au dashboard
              </Link>
            </>
          }
        >
          <CorrectionForm />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
