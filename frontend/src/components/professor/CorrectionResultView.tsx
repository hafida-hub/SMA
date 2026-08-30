"use client";

import { useEffect, useRef } from "react";
import { useCorrectionSocket } from "@/hooks/useCorrectionSocket";
import type { CorrectionInitPayload } from "@/types/correction";
import { PhaseScoreTable } from "./PhaseScoreTable";
import { Alert } from "@/components/ui/Alert";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";

interface CorrectionResultViewProps {
  copyId: string;
}

export function CorrectionResultView({ copyId }: CorrectionResultViewProps) {
  const startedRef = useRef(false);

  const {
    status,
    validation,
    adjustedScores,
    originalScores,
    finalGrade,
    error,
    hasAdjustments,
    startCorrection,
    updatePhaseScore,
    approveAsIs,
    submitAdjustments,
    isProcessing,
  } = useCorrectionSocket(copyId);

  useEffect(() => {
    if (startedRef.current) return;
    startedRef.current = true;

    const stored = sessionStorage.getItem(`correction_init_${copyId}`);
    if (!stored) return;

    const payload = JSON.parse(stored) as CorrectionInitPayload;
    startCorrection(payload);
  }, [copyId, startCorrection]);

    if (status === "connecting" || (status === "processing" && !validation)) {
    return (
      <Card className="flex flex-col items-center py-16">
        <Spinner size="lg" label="Analyse en cours..." />
        <p className="mt-4 max-w-md text-center text-sm text-slate-600">
          Le pipeline de correction exécute l&apos;OCR, la détection de format
          et la notation automatique. Cela peut prendre quelques secondes.
        </p>
      </Card>
    );
  }

  if (error) {
    return (
      <Alert variant="error" title="Erreur">
        {error}
      </Alert>
    );
  }

  if (status === "validated" && finalGrade !== null) {
    return (
      <Card className="text-center" padding="lg">
        <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100">
          <CheckIcon />
        </div>
        <h2 className="text-xl font-semibold text-slate-900">
          Correction enregistrée
        </h2>
        <p className="mt-2 text-4xl font-bold text-indigo-700">
          {finalGrade.toFixed(2)} / 20
        </p>
        <p className="mt-4 text-sm text-slate-600">
          La note finale a été validée et enregistrée pour la copie{" "}
          <strong>{copyId}</strong>.
        </p>
      </Card>
    );
  }

  if (status === "validation" && validation && adjustedScores && originalScores) {
    return (
      <div className="space-y-6">
        {validation.needs_human_review && (
          <Alert variant="warning" title="Attention requise">
            Ce cas nécessite une attention particulière. Le système a détecté
            des incertitudes dans l&apos;évaluation automatique.
          </Alert>
        )}

        <Card padding="lg" className="text-center">
          <div className="flex items-center justify-center gap-3">
            <p className="text-sm font-medium uppercase tracking-wide text-slate-500">
              Note proposée
            </p>
            {validation.detected_format && (
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-700">
                {validation.detected_format === "c2pct"
                  ? "Format : Méthodologie C2PCT"
                  : validation.detected_format === "exercice_classique"
                  ? "Format : Exercice classique"
                  : `Format : ${validation.detected_format}`}
              </span>
            )}
          </div>
          <p className="mt-2 text-5xl font-bold text-indigo-700">
            {validation.final_grade.toFixed(2)}
            <span className="text-2xl font-normal text-slate-400"> / 20</span>
          </p>
          <p className="mt-3 text-sm text-slate-600">{validation.message}</p>
        </Card>

        <div>
          <h2 className="mb-4 text-lg font-medium text-slate-800">
            Détail par phase
          </h2>
          <PhaseScoreTable
            feedback={validation.feedback}
            adjustedScores={adjustedScores}
            originalScores={originalScores}
            onScoreChange={updatePhaseScore}
          />
        </div>

        <div className="flex flex-wrap gap-3 border-t border-slate-200 pt-6">
          <Button
            onClick={approveAsIs}
            isLoading={isProcessing}
            disabled={hasAdjustments}
          >
            Valider tel quel
          </Button>
          <Button
            variant="secondary"
            onClick={submitAdjustments}
            isLoading={isProcessing}
            disabled={!hasAdjustments}
          >
            Enregistrer les ajustements
          </Button>
        </div>
      </div>
    );
  }

  return (
    <Alert variant="info">
      Aucune donnée de correction trouvée. Retournez au formulaire de dépôt
      pour lancer une nouvelle analyse.
    </Alert>
  );
}

function CheckIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-8 w-8 text-emerald-600"
    >
      <path d="M20 6 9 17l-5-5" />
    </svg>
  );
}
