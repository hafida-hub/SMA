"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { AuthGuard } from "@/components/layout/AuthGuard";
import { RoleGuard } from "@/components/layout/RoleGuard";
import { AppShell } from "@/components/layout/AppShell";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";

export default function AnalyticsIndexPage() {
  const router = useRouter();
  const [problemId, setProblemId] = useState("");

  function go() {
    if (!problemId) return;
    router.push(`/professor/analytics/${encodeURIComponent(problemId)}`);
  }

  return (
    <AuthGuard>
      <RoleGuard allowedRole="professeur">
        <AppShell title="Analyse de classe" subtitle="Statistiques et synthèses par exercice">
          <div className="space-y-4">
            <p className="text-sm text-slate-600">Saisissez l'identifiant de l'exercice à analyser.</p>
            <div className="flex gap-3 max-w-md">
              <Input placeholder="Problem ID" value={problemId} onChange={(e) => setProblemId(e.target.value)} />
              <Button onClick={go}>Analyser</Button>
            </div>
          </div>
        </AppShell>
      </RoleGuard>
    </AuthGuard>
  );
}
