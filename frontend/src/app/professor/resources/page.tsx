"use client";

import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import ResourcesManager from "@/components/professor/ResourcesManager";

export default function ProfessorResourcesPage() {
  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell title="Gestion des ressources" subtitle="Déposez et gérez les ressources pédagogiques pour vos exercices">
          <ResourcesManager />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
