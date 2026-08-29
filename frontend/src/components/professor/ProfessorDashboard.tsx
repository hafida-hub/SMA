"use client";

import Link from "next/link";
import { STATIC_COPIES } from "@/lib/constants";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";

export function ProfessorDashboard() {
  const pending = STATIC_COPIES.filter((c) => c.status === "pending");
  const validated = STATIC_COPIES.filter((c) => c.status === "validated");

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <p className="text-sm text-slate-600">
          Gérez les copies à corriger et consultez l&apos;historique.
        </p>
        <Link href="/professor/correction/new">
          <Button>Nouvelle correction</Button>
        </Link>
      </div>

      <section>
        <h2 className="mb-4 text-lg font-medium text-slate-800">
          Copies en attente ({pending.length})
        </h2>
        <div className="overflow-hidden rounded-xl border border-slate-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-slate-200 bg-slate-50">
              <tr>
                <th className="px-4 py-3 font-medium text-slate-700">Copie</th>
                <th className="px-4 py-3 font-medium text-slate-700">Étudiant</th>
                <th className="px-4 py-3 font-medium text-slate-700">Problème</th>
                <th className="px-4 py-3 font-medium text-slate-700">Date</th>
                <th className="px-4 py-3 font-medium text-slate-700">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {pending.map((copy) => (
                <tr key={copy.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-mono text-xs">{copy.id}</td>
                  <td className="px-4 py-3">{copy.student}</td>
                  <td className="px-4 py-3">{copy.problem}</td>
                  <td className="px-4 py-3 text-slate-500">{copy.date}</td>
                  <td className="px-4 py-3">
                    <Link href={`/professor/correction/${copy.id}`}>
                      <Button size="sm" variant="secondary">
                        Corriger
                      </Button>
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h2 className="mb-4 text-lg font-medium text-slate-800">
          Historique validé
        </h2>
        <div className="grid gap-4 sm:grid-cols-2">
          {validated.map((copy) => (
            <Card key={copy.id}>
              <div className="flex items-start justify-between">
                <div>
                  <p className="font-medium text-slate-900">{copy.student}</p>
                  <p className="text-xs text-slate-500">{copy.id}</p>
                </div>
                <Badge variant="success">
                  {copy.grade?.toFixed(1)} / 20
                </Badge>
              </div>
              <p className="mt-2 text-sm text-slate-600">
                Problème {copy.problem} — {copy.date}
              </p>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
