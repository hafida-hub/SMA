"use client";

import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { ProfessorDashboard } from "@/components/professor/ProfessorDashboard";

export default function ProfessorDashboardPage() {
  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell
          title="Dashboard de correction"
          subtitle="Correction assistée par IA avec validation humaine (HITL)."
        >
          <ProfessorDashboard />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
