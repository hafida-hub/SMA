"use client";

import { useEffect, useState } from "react";
import { useTranslations } from "next-intl";
import { useSearchParams } from "next/navigation";
import { useTutorSocket } from "@/hooks/useTutorSocket";
import { ChatHistory } from "./ChatHistory";
import { ChatInput } from "./ChatInput";
import { VisionConfirmationPanel } from "./VisionConfirmationPanel";
import { Alert } from "@/components/ui/Alert";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";

interface TutorChatViewProps {
  problemId: string;
}

export function TutorChatView({ problemId }: TutorChatViewProps) {
  const t = useTranslations("student");
  const searchParams = useSearchParams();
  const initialStatement =
    searchParams.get("statement") ??
    t("initial_statement");

  const [problemStatement, setProblemStatement] = useState(initialStatement);
  const [sessionStarted, setSessionStarted] = useState(false);

  const {
    status,
    messages,
    visionConfirmation,
    isResolved,
    error,
    startSession,
    confirmVision,
    sendReply,
    isWaiting,
  } = useTutorSocket(problemId);

  useEffect(() => {
    setProblemStatement(initialStatement);
  }, [initialStatement]);

  function handleInitialSend(message: string, imagePath: string | null) {
    startSession({
      problem_statement: problemStatement,
      message,
      uploaded_image: imagePath,
    });
    setSessionStarted(true);
  }

  function handleReply(message: string) {
    sendReply(message);
  }

  const inputDisabled =
    isWaiting ||
    status === "resolved" ||
    status === "error" ||
    !!visionConfirmation;

  return (
    <div className="flex h-[calc(100vh-12rem)] flex-col overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3">
        <div>
          <p className="text-sm font-medium text-slate-900">{t("header_title")}</p>
          <p className="text-xs text-slate-500">{t("problem_label")} {problemId}</p>
        </div>
        {isResolved && <Badge variant="success">{t("resolved_badge")}</Badge>}
      </div>

      {error && (
        <div className="px-4 pt-4">
          <Alert variant="error">{error}</Alert>
        </div>
      )}

      {isResolved && (
        <div className="px-4 pt-4">
          <Alert variant="success" title={t("session_ended_title")}>
            {t("session_ended_message")}
          </Alert>
        </div>
      )}

      <ChatHistory messages={messages} isWaiting={isWaiting} />

      {visionConfirmation && (
        <VisionConfirmationPanel
          interrupt={visionConfirmation}
          onConfirm={confirmVision}
          disabled={isWaiting}
        />
      )}

      {!sessionStarted ? (
        <ChatInput
          onSend={handleInitialSend}
          disabled={inputDisabled}
          showInitialFields
          problemStatement={problemStatement}
          onProblemStatementChange={setProblemStatement}
          placeholder={t("first_placeholder")}
        />
      ) : (
        <ChatInput
          onSend={(msg) => handleReply(msg)}
          disabled={inputDisabled || isResolved}
          placeholder={t("reply_placeholder")}
        />
      )}

      {status === "idle" && !sessionStarted && (
        <Card padding="sm" className="mx-4 mb-4 border-dashed">
          <p className="text-xs text-slate-500">{t("socratic_description")}</p>
        </Card>
      )}
    </div>
  );
}
