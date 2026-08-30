"use client";

import { useEffect, useRef } from "react";
import { useTranslations } from "next-intl";
import type { ChatMessage } from "@/types/tutor";
import { ChatMessageBubble } from "./ChatMessageBubble";
import { Spinner } from "@/components/ui/Spinner";

interface ChatHistoryProps {
  messages: ChatMessage[];
  isWaiting: boolean;
}

export function ChatHistory({ messages, isWaiting }: ChatHistoryProps) {
  const bottomRef = useRef<HTMLDivElement>(null);
  const t = useTranslations("student");

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isWaiting]);

  return (
    <div className="flex-1 space-y-4 overflow-y-auto px-4 py-6">
      {messages.length === 0 && (
        <p className="text-center text-sm text-slate-500">{t("start_conversation_prompt")}</p>
      )}
      {messages.map((msg) => (
        <ChatMessageBubble key={msg.id} message={msg} />
      ))}
      {isWaiting && (
        <div className="flex justify-start pl-2">
          <div className="flex items-center gap-2 rounded-2xl border border-slate-200 bg-white px-4 py-3">
            <Spinner size="sm" />
            <span className="text-sm text-slate-500">{t("thinking")}</span>
          </div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}
