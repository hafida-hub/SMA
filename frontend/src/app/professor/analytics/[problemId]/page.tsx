"use client";

import { use } from "react";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import AnalyticsView from "@/components/professor/AnalyticsView";

interface Props {
  params: Promise<{ problemId: string }>;
}

export default function AnalyticsProblemPage({ params }: Props) {
  const { problemId } = use(params);

  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell title={`Analyse : ${problemId}`} subtitle="Synthèses et statistiques">
          <AnalyticsView problemId={problemId} />
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}