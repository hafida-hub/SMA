"use client";

import { use } from "react";
import Link from "next/link";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { CorrectionResultView } from "@/components/professor/CorrectionResultView";

interface PageProps {
  params: Promise<{ copyId: string }>;
}

export default function CorrectionPage({ params }: PageProps) {
  const { copyId } = use(params);

  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell
          title={`Correction — ${copyId}`}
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
          <CorrectionResultView copyId={copyId} />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
