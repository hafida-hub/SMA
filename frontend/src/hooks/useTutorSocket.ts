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
  ChatMessage,
  TutorInitPayload,
  TutorInterrupt,
  TutorServerResponse,
  TutorSocketStatus,
  VisionConfirmationInterrupt,
} from "@/types/tutor";

function createMessage(
  role: ChatMessage["role"],
  content: string,
  suggestedResources?: Record<string, { title: string; type: string; excerpt?: string }[]>,
): ChatMessage {
  return {
    id: crypto.randomUUID(),
    role,
    content,
    suggestedResources,
    timestamp: new Date(),
  };
}

function handleInterrupt(
  interrupt: TutorInterrupt,
  setMessages: React.Dispatch<React.SetStateAction<ChatMessage[]>>,
  setVisionConfirmation: React.Dispatch<
    React.SetStateAction<VisionConfirmationInterrupt | null>
  >,
  setStatus: React.Dispatch<React.SetStateAction<TutorSocketStatus>>,
) {
  if (interrupt.type === "vision_confirmation") {
    setVisionConfirmation(interrupt);
    setMessages((prev) => [
      ...prev,
      createMessage("system", interrupt.message),
    ]);
    setStatus("vision_confirmation");
    return;
  }

  if (interrupt.type === "student_reply") {
    setMessages((prev) => [
      ...prev,
      createMessage(
        "assistant",
        interrupt.tutor_message,
        (interrupt as any).suggested_resources ?? undefined,
      ),
    ]);
    setStatus("chatting");
  }
}

export function useTutorSocket(problemId: string) {
  const router = useRouter();
  const wsRef = useRef<WebSocket | null>(null);

  const [status, setStatus] = useState<TutorSocketStatus>("idle");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [visionConfirmation, setVisionConfirmation] =
    useState<VisionConfirmationInterrupt | null>(null);
  const [threadId, setThreadId] = useState<string | null>(null);
  const [isResolved, setIsResolved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleServerResponse = useCallback(
    (data: TutorServerResponse) => {
      setThreadId(data.thread_id);

      if (data.is_resolved || !data.interrupt) {
        setIsResolved(true);
        setStatus("resolved");
        setVisionConfirmation(null);
        return;
      }

      handleInterrupt(
        data.interrupt,
        setMessages,
        setVisionConfirmation,
        setStatus,
      );
    },
    [],
  );

  const handleWsClose = useCallback(
    (code: number) => {
      if (code === WS_CLOSE_AUTH) {
        clearStoredToken();
        setError(getWsCloseMessage(code));
        router.push("/login");
        return;
      }

      if (status !== "resolved") {
        setError(getWsCloseMessage(code));
        setStatus("error");
      }
    },
    [router, status],
  );

  const startSession = useCallback(
    (payload: TutorInitPayload) => {
      if (wsRef.current) {
        wsRef.current.close();
      }

      setStatus("connecting");
      setError(null);
      setIsResolved(false);
      setVisionConfirmation(null);
      setMessages([createMessage("user", payload.message)]);

      const ws = createManagedWebSocket<TutorServerResponse>({
        path: `/ws/tutor/${problemId}`,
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
        setStatus("waiting");
      };
    },
    [problemId, handleServerResponse, handleWsClose],
  );

  const confirmVision = useCallback(
    (confirmed: boolean, correctedDescription?: string) => {
      if (!wsRef.current) return;

      sendJson(wsRef.current, {
        resume: confirmed
          ? { confirmed: true }
          : {
              confirmed: false,
              corrected_description: correctedDescription,
            },
      });

      setVisionConfirmation(null);
      setStatus("waiting");
    },
    [],
  );

  const sendReply = useCallback((message: string) => {
    if (!wsRef.current || !message.trim()) return;

    setMessages((prev) => [...prev, createMessage("user", message)]);
    sendJson(wsRef.current, { resume: { message } });
    setStatus("waiting");
  }, []);

  useEffect(() => {
    return () => {
      wsRef.current?.close();
    };
  }, []);

  return {
    status,
    messages,
    visionConfirmation,
    threadId,
    isResolved,
    error,
    startSession,
    confirmVision,
    sendReply,
    isWaiting: status === "waiting" || status === "connecting",
  };
}
