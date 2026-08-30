"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { clearStoredToken } from "@/lib/auth";
import {
  createManagedWebSocket,
  getWsCloseMessage,
  sendJson,
  WS_CLOSE_AUTH,
} from "@/lib/websocket";
import type {
  AdjustedScores,
  CorrectionInitPayload,
  CorrectionServerResponse,
  CorrectionSocketStatus,
  PhaseKey,
  ProfessorValidationInterrupt,
} from "@/types/correction";

function parseScoreValue(score: string): number {
  const value = parseInt(score.split("/")[0], 10);
  return Number.isNaN(value) ? 0 : value;
}

function buildAdjustedScoresFromFeedback(
  interrupt: ProfessorValidationInterrupt,
): AdjustedScores {
  const scores: AdjustedScores = {};
  interrupt.feedback.forEach((item) => {
    const key = (item as any).key ?? item.phase;
    scores[key] = parseScoreValue(item.score);
  });
  return scores;
}

export function useCorrectionSocket(copyId: string) {
  const router = useRouter();
  const wsRef = useRef<WebSocket | null>(null);

  const [status, setStatus] = useState<CorrectionSocketStatus>("idle");
  const [validation, setValidation] =
    useState<ProfessorValidationInterrupt | null>(null);
  const [adjustedScores, setAdjustedScores] = useState<AdjustedScores | null>(
    null,
  );
  const [originalScores, setOriginalScores] = useState<AdjustedScores | null>(
    null,
  );
  const [threadId, setThreadId] = useState<string | null>(null);
  const [finalGrade, setFinalGrade] = useState<number | null>(null);
  const [error, setError] = useState<string | null>(null);

  const hasAdjustments =
    adjustedScores !== null &&
    originalScores !== null &&
    Object.keys(adjustedScores).some(
      (key) => adjustedScores[key] !== originalScores[key],
    );

  const handleWsClose = useCallback(
    (code: number) => {
      if (code === WS_CLOSE_AUTH) {
        clearStoredToken();
        setError(getWsCloseMessage(code));
        router.push("/login");
        return;
      }

      if (status !== "validated") {
        setError(getWsCloseMessage(code));
        setStatus("error");
      }
    },
    [router, status],
  );

  const handleServerResponse = useCallback(
    (data: CorrectionServerResponse) => {
      setThreadId(data.thread_id);

      if (data.interrupt?.type === "professor_validation") {
        const scores = buildAdjustedScoresFromFeedback(data.interrupt);
        setValidation(data.interrupt);
        setAdjustedScores(scores);
        setOriginalScores({ ...scores });
        setFinalGrade(data.interrupt.final_grade);
        setStatus("validation");
        return;
      }

      if (!data.interrupt && data.professor_validated) {
        setFinalGrade(data.final_grade ?? null);
        setStatus("validated");
      }
    },
    [],
  );

  const startCorrection = useCallback(
    (payload: CorrectionInitPayload) => {
      if (wsRef.current) {
        wsRef.current.close();
      }

      setStatus("connecting");
      setError(null);
      setValidation(null);
      setAdjustedScores(null);
      setOriginalScores(null);
      setFinalGrade(null);

      const ws = createManagedWebSocket<CorrectionServerResponse>({
        path: `/ws/correction/${copyId}`,
        onMessage: handleServerResponse,
        onClose: (code) => handleWsClose(code),
        onError: (message) => {
          setError(message);
          setStatus("error");
        },
      });

      wsRef.current = ws;

      ws.onopen = () => {
        sendJson(ws, payload);
        setStatus("processing");
      };
    },
    [copyId, handleServerResponse, handleWsClose],
  );

  const updatePhaseScore = useCallback((phase: PhaseKey, score: number) => {
    setAdjustedScores((prev) =>
      prev ? { ...prev, [phase]: score } : prev,
    );
  }, []);

  const approveAsIs = useCallback(() => {
    if (!wsRef.current) return;
    sendJson(wsRef.current, { resume: { approved: true } });
    setStatus("processing");
  }, []);

  const submitAdjustments = useCallback(() => {
    if (!wsRef.current || !adjustedScores) return;
    sendJson(wsRef.current, {
      resume: { approved: false, adjusted_scores: adjustedScores },
    });
    setStatus("processing");
  }, [adjustedScores]);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  return {
    status,
    validation,
    adjustedScores,
    originalScores,
    threadId,
    finalGrade,
    error,
    hasAdjustments,
    startCorrection,
    updatePhaseScore,
    approveAsIs,
    submitAdjustments,
    isProcessing: status === "processing" || status === "connecting",
  };
}