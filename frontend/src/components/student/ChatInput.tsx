"use client";

import { FormEvent, useRef, useState } from "react";
import { useTranslations } from "next-intl";
import { Button } from "@/components/ui/Button";
import { Textarea } from "@/components/ui/Textarea";
import { Alert } from "@/components/ui/Alert";
import { useImageUpload } from "@/hooks/useImageUpload";

interface ChatInputProps {
  onSend: (message: string, imagePath: string | null) => void;
  disabled?: boolean;
  showInitialFields?: boolean;
  problemStatement?: string;
  onProblemStatementChange?: (value: string) => void;
  placeholder?: string;
}

export function ChatInput({
  onSend,
  disabled = false,
  showInitialFields = false,
  problemStatement = "",
  onProblemStatementChange,
  placeholder,
}: ChatInputProps) {
  const t = useTranslations("student");
  const [message, setMessage] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { image, isUploading, error, selectFile, upload, clear } =
    useImageUpload();

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!message.trim() || disabled || isUploading) return;

    let imagePath: string | null = null;
    if (image) {
      imagePath = await upload();
      if (image && !imagePath) return;
    }

    onSend(message.trim(), imagePath);
    setMessage("");
    clear();
  }

  return (
    <form
      onSubmit={handleSubmit}
      className="border-t border-slate-200 bg-white p-4"
    >
        {showInitialFields && onProblemStatementChange && (
        <div className="mb-4">
          <Textarea
            label={t("custom_statement_label")}
            value={problemStatement}
            onChange={(e) => onProblemStatementChange(e.target.value)}
            rows={3}
            required
            disabled={disabled}
          />
        </div>
      )}

      {error && (
        <div className="mb-3">
          <Alert variant="error">{error}</Alert>
        </div>
      )}

      {image && (
        <div className="mb-3 flex items-start gap-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={image.previewUrl}
            alt={t("image_preview_alt")}
            className="h-20 w-20 rounded-md object-cover"
          />
          <div className="flex-1">
            <p className="text-sm font-medium text-slate-700">
              {image.file.name}
            </p>
            <p className="text-xs text-slate-500">
              {(image.file.size / 1024).toFixed(0)} Ko
            </p>
          </div>
          <Button type="button" variant="ghost" size="sm" onClick={clear}>
            {t("remove_button")}
          </Button>
        </div>
      )}

      <div className="flex items-end gap-2">
        <input
          ref={fileInputRef}
          type="file"
          accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) selectFile(file);
            e.target.value = "";
          }}
        />
        <Button
          type="button"
          variant="ghost"
          size="sm"
          disabled={disabled || isUploading}
          onClick={() => fileInputRef.current?.click()}
          aria-label={t("attach_image_aria")}
        >
          <PaperclipIcon />
        </Button>
        <Textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder={placeholder ?? t("input_placeholder")}
          rows={2}
          disabled={disabled || isUploading}
          className="flex-1 resize-none"
        />
        <Button
          type="submit"
          disabled={disabled || isUploading || !message.trim()}
          isLoading={isUploading}
        >
          {t("send_button")}
        </Button>
      </div>
    </form>
  );
}

function PaperclipIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className="h-5 w-5"
    >
      <path d="m21.44 11.05-9.19 9.19a6 6 0 0 1-8.49-8.49l9.19-9.19a4 4 0 0 1 5.66 5.66l-9.2 9.19a2 2 0 0 1-2.83-2.83l8.49-8.48" />
    </svg>
  );
}
