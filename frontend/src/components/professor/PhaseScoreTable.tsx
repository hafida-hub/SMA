"use client";

import type { PhaseFeedback } from "@/types/correction";
import type { AdjustedScores, PhaseKey } from "@/types/correction";
import { Card } from "@/components/ui/Card";
import { Select } from "@/components/ui/Select";
import { Badge } from "@/components/ui/Badge";

interface PhaseScoreTableProps {
  feedback: PhaseFeedback[];
  adjustedScores: AdjustedScores;
  originalScores: AdjustedScores;
  onScoreChange: (phase: PhaseKey, score: number) => void;
  readOnly?: boolean;
}

const SCORE_OPTIONS = [
  { value: "0", label: "0 — Non acquis" },
  { value: "1", label: "1 — En cours" },
  { value: "2", label: "2 — Acquis" },
  { value: "3", label: "3 — Expert" },
];

export function PhaseScoreTable({
  feedback,
  adjustedScores,
  originalScores,
  onScoreChange,
  readOnly = false,
}: PhaseScoreTableProps) {
  return (
    <div className="space-y-4">
      {feedback.map((item, index) => {
        const key = (item as any).key ?? item.phase;
        const isModified = adjustedScores[key] !== originalScores[key];

        return (
          <Card key={key} padding="md">
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-indigo-100 text-xs font-semibold text-indigo-700">
                  {index + 1}
                </span>
                <h3 className="font-medium text-slate-900">{item.phase}</h3>
              </div>
              <div className="flex items-center gap-2">
                {isModified && <Badge variant="warning">Modifié</Badge>}
                {readOnly ? (
                  <span className="text-lg font-semibold text-indigo-700">
                    {adjustedScores[key] ?? 0}/3
                  </span>
                ) : (
                  <Select
                    value={String(adjustedScores[key] ?? 0)}
                    onChange={(e) =>
                      onScoreChange(key, parseInt(e.target.value, 10) as any)
                    }
                    options={SCORE_OPTIONS}
                    className="w-44"
                  />
                )}
              </div>
            </div>
            <p className="text-sm leading-relaxed text-slate-600">
              {item.commentaire || "Aucune justification disponible."}
            </p>
          </Card>
        );
      })}
    </div>
  );
}