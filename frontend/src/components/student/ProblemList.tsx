"use client";

import { useState } from "react";
import Link from "next/link";
import { STATIC_PROBLEMS } from "@/lib/constants";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Textarea } from "@/components/ui/Textarea";
import { Badge } from "@/components/ui/Badge";

export function ProblemList() {
  const [customId, setCustomId] = useState("");
  const [customStatement, setCustomStatement] = useState("");

  return (
    <div className="space-y-8">
      <section>
        <h2 className="mb-4 text-lg font-medium text-slate-800">
          Problèmes disponibles
        </h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {STATIC_PROBLEMS.map((problem) => (
            <Card key={problem.id} padding="md" className="flex flex-col">
              <div className="mb-3 flex items-start justify-between gap-2">
                <h3 className="font-medium text-slate-900">{problem.title}</h3>
                <Badge variant="info">{problem.id}</Badge>
              </div>
              <p className="mb-4 flex-1 text-sm text-slate-600 line-clamp-3">
                {problem.statement}
              </p>
              <Link href={`/student/chat/${problem.id}?statement=${encodeURIComponent(problem.statement)}`}>
                <Button className="w-full" size="sm">
                  Commencer
                </Button>
              </Link>
            </Card>
          ))}
        </div>
      </section>

      <section>
        <Card>
          <h2 className="mb-4 text-lg font-medium text-slate-800">
            Problème personnalisé
          </h2>
          <div className="space-y-4">
            <Input
              label="Identifiant du problème"
              placeholder="ex: ml-custom-1"
              value={customId}
              onChange={(e) => setCustomId(e.target.value)}
            />
            <Textarea
              label="Énoncé"
              placeholder="Saisissez l'énoncé du problème..."
              value={customStatement}
              onChange={(e) => setCustomStatement(e.target.value)}
              rows={4}
            />
            {customId && customStatement && (
              <Link
                href={`/student/chat/${customId}?statement=${encodeURIComponent(customStatement)}`}
              >
                <Button>Démarrer avec cet énoncé</Button>
              </Link>
            )}
          </div>
        </Card>
      </section>
    </div>
  );
}
