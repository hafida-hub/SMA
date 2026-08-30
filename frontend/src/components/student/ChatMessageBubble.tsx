"use client";

import type { ChatMessage } from "@/types/tutor";
import { useTranslations, useLocale } from "next-intl";

interface ChatMessageBubbleProps {
  message: ChatMessage;
}

interface SuggestedResource {
  title: string;
  type: string;
  excerpt?: string;
}

function ResourceCard({ title, type, excerpt }: SuggestedResource) {
  return (
    <div className="mt-2 flex items-start gap-3 rounded-md border border-slate-100 bg-slate-50 p-3">
      <div className="text-2xl">📚</div>
      <div>
        <div className="flex items-center gap-2">
          <strong className="text-sm">{title}</strong>
          <span className="text-xs text-slate-500">{type}</span>
        </div>
        {excerpt && <p className="mt-1 text-sm text-slate-600">{excerpt}</p>}
      </div>
    </div>
  );
}

export function ChatMessageBubble({ message }: ChatMessageBubbleProps) {
  const t = useTranslations("chat");
  const locale = useLocale();
  const isUser = message.role === "user";
  const isSystem = message.role === "system";

  if (isSystem) {
    return (
      <div className="flex justify-center">
        <p className="max-w-lg rounded-lg bg-slate-100 px-4 py-2 text-center text-xs text-slate-600">
          {message.content}
        </p>
      </div>
    );
  }

  const suggestedResources = message.suggestedResources as
    | Record<string, SuggestedResource[]>
    | undefined;

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "rounded-br-md bg-indigo-700 text-white"
            : "rounded-bl-md border border-slate-200 bg-white text-slate-800"
        }`}
      >
        {!isUser && (
          <p className="mb-1 text-xs font-medium text-indigo-600">{t("tutor_label")}</p>
        )}
        <p className="whitespace-pre-wrap">{message.content}</p>

        {!isUser && suggestedResources && (
          <div className="mt-3">
            {Object.entries(suggestedResources).map(([step, resources]) => (
              <div key={step} className="mt-2">
                <p className="text-xs text-slate-500">
                  {t("suggested_resources")} {step}
                </p>
                <div className="mt-2 space-y-2">
                  {resources.map((r) => (
                    <ResourceCard
                      key={r.title}
                      title={r.title}
                      type={r.type}
                      excerpt={r.excerpt}
                    />
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}

        <p
          className={`mt-1 text-[10px] ${isUser ? "text-indigo-200" : "text-slate-400"}`}
        >
          {message.timestamp.toLocaleTimeString(locale ?? "fr-FR", {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </p>
      </div>
    </div>
  );
}