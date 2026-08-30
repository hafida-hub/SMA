"use client";

import { useState } from "react";
import { useTranslations } from "next-intl";
import type { VisionConfirmationInterrupt } from "@/types/tutor";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Textarea } from "@/components/ui/Textarea";

interface VisionConfirmationPanelProps {
  interrupt: VisionConfirmationInterrupt;
  onConfirm: (confirmed: boolean, correctedDescription?: string) => void;
  disabled?: boolean;
}

export function VisionConfirmationPanel({
  interrupt,
  onConfirm,
  disabled = false,
}: VisionConfirmationPanelProps) {
  const t = useTranslations("student");
  const [isEditing, setIsEditing] = useState(false);
  const [correctedText, setCorrectedText] = useState(
    interrupt.description_draft,
  );

  return (
    <Card className="mx-4 mb-4 border-indigo-200 bg-indigo-50/50">
      <div className="mb-3 flex items-center gap-2">
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-indigo-100 text-indigo-700">
          <EyeIcon />
        </span>
        <div>
          <p className="text-sm font-semibold text-indigo-900">{t("vision.title")}</p>
          <p className="text-xs text-indigo-700">{interrupt.message}</p>
        </div>
      </div>

      {isEditing ? (
        <Textarea
          label={t("vision.corrected_description_label")}
          value={correctedText}
          onChange={(e) => setCorrectedText(e.target.value)}
          rows={4}
          disabled={disabled}
        />
      ) : (
        <div className="rounded-lg border border-indigo-100 bg-white p-4 text-sm leading-relaxed text-slate-700">
          {interrupt.description_draft}
        </div>
      )}

      <div className="mt-4 flex flex-wrap gap-2">
        {!isEditing ? (
          <>
            <Button onClick={() => onConfirm(true)} disabled={disabled}>
              {t("vision.correct_button")}
            </Button>
            <Button
              variant="secondary"
              onClick={() => setIsEditing(true)}
              disabled={disabled}
            >
              {t("vision.edit_button")}
            </Button>
          </>
        ) : (
          <>
            <Button
              onClick={() => {
                onConfirm(false, correctedText);
                setIsEditing(false);
              }}
              disabled={disabled || !correctedText.trim()}
            >
              {t("vision.send_correction")}
            </Button>
            <Button
              variant="ghost"
              onClick={() => {
                setIsEditing(false);
                setCorrectedText(interrupt.description_draft);
              }}
              disabled={disabled}
            >
              {t("vision.cancel")}
            </Button>
          </>
        )}
      </div>
    </Card>
  );
}

function EyeIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-4 w-4"
    >
      <path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );
}
