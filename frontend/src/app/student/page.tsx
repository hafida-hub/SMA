"use client";

import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { ProblemList } from "@/components/student/ProblemList";

export default function StudentPage() {
  return (
    <AuthGuard>
      <RoleGuard allowedRole="etudiant">
        <AppShell
          title="Mes problèmes"
          subtitle="Sélectionnez un exercice pour démarrer une session avec le tuteur socratique."
        >
          <ProblemList />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
