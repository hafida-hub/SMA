"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { getCorrections, CorrectionSummary } from "@/lib/api";

export function ProfessorDashboard() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [corrections, setCorrections] = useState<CorrectionSummary[]>([]);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const res = await getCorrections();
        setCorrections(res);
      } catch (err: any) {
        setError(err?.message || "Erreur lors du chargement des corrections.");
      } finally {
        setLoading(false);
      }
    }

    load();
  }, []);

  const pending = corrections.filter((c) => !c.professor_validated);
  const validated = corrections.filter((c) => c.professor_validated);

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="text-sm text-slate-600">Gérez les copies à corriger et consultez l'historique.</p>
        <div className="flex items-center gap-3">
          <Link href="/professor/correction/new">
            <Button>Nouvelle correction</Button>
          </Link>
        </div>
      </div>

      {loading && (
        <div className="py-6">
          <Spinner label="Chargement des corrections..." />
        </div>
      )}

      {error && (
        <Alert variant="error">{error}</Alert>
      )}

      {!loading && !error && (
        <>
          <section>
            <h2 className="mb-4 text-lg font-medium text-slate-800">Copies en attente ({pending.length})</h2>
            {pending.length === 0 ? (
              <div className="rounded-xl border border-slate-200 bg-white p-6">
                <p className="text-sm text-slate-600">Aucune copie en attente.</p>
              </div>
            ) : (
              <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 bg-slate-50">
                    <tr>
                      <th className="px-4 py-3 font-medium text-slate-700">Copie</th>
                      <th className="px-4 py-3 font-medium text-slate-700">Format</th>
                      <th className="px-4 py-3 font-medium text-slate-700">Date</th>
                      <th className="px-4 py-3 font-medium text-slate-700">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {pending.map((copy) => (
                      <tr key={copy.thread_id} className="hover:bg-slate-50">
                        <td className="px-4 py-3 font-mono text-xs">{copy.copy_id}</td>
                        <td className="px-4 py-3">
                          <span className="inline-flex items-center gap-2">
                            <Badge variant="info">
                              {copy.detected_format === "c2pct" ? "C2PCT" : copy.detected_format === "exercice_classique" ? "Exercice classique" : "Non déterminé"}
                            </Badge>
                            {copy.needs_human_review && <Badge variant="warning">Attention requise</Badge>}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-slate-500">{new Date(copy.created_at ?? "").toLocaleString()}</td>
                        <td className="px-4 py-3">
                          <Link href={`/professor/correction/${copy.copy_id}`}>
                            <Button size="sm" variant="secondary">Reprendre / Corriger</Button>
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          <section>
            <h2 className="mb-4 text-lg font-medium text-slate-800">Historique validé</h2>
            {validated.length === 0 ? (
              <div className="rounded-xl border border-slate-200 bg-white p-6">
                <p className="text-sm text-slate-600">Aucun historique validé.</p>
              </div>
            ) : (
              <div className="grid gap-4 sm:grid-cols-2">
                {validated.map((copy) => (
                  <Card key={copy.thread_id}>
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-medium text-slate-900">{copy.copy_id}</p>
                        <p className="text-xs text-slate-500">{new Date(copy.created_at ?? "").toLocaleString()}</p>
                      </div>
                      <div className="text-right">
                        <Badge variant="info">
                          {copy.detected_format === "c2pct" ? "C2PCT" : copy.detected_format === "exercice_classique" ? "Exercice classique" : "Non déterminé"}
                        </Badge>
                        <div className="mt-2">
                          <Badge variant="success">{copy.final_grade?.toFixed(1) ?? "-"} / 20</Badge>
                        </div>
                      </div>
                    </div>
                  </Card>
                ))}
              </div>
            )}
          </section>

          {pending.length === 0 && validated.length === 0 && (
            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <p className="text-sm text-slate-600">Aucune correction pour le moment. Cliquez sur &quot;Nouvelle correction&quot; pour commencer.</p>
            </div>
          )}
        </>
      )}
    </div>
  );
}