"use client";

import { FormEvent, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { useImageUpload } from "@/hooks/useImageUpload";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Textarea } from "@/components/ui/Textarea";
import { useTranslations } from "next-intl";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";

export function CorrectionForm() {
  const router = useRouter();
  const t = useTranslations("correction");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const { image, isUploading, error: uploadError, selectFile, upload, clear } =
    useImageUpload();

  const [copyId, setCopyId] = useState("");
  const [rawOcrText, setRawOcrText] = useState("");
  const [problemStatement, setProblemStatement] = useState("");
  const [referenceCorrection, setReferenceCorrection] = useState("");
  const [mode, setMode] = useState<"image" | "text">("image");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!copyId.trim()) return;

    sessionStorage.setItem(
      `correction_init_${copyId}`,
      JSON.stringify({
        scanned_image_path: mode === "image" ? await getImagePath() : "",
        raw_ocr_text: mode === "text" ? rawOcrText || null : null,
        reference_correction: referenceCorrection || null,
        problem_statement: problemStatement || null,
      }),
    );

    router.push(`/professor/correction/${copyId}`);
  }

  async function getImagePath(): Promise<string> {
    if (!image) return "";
    const path = await upload();
    return path ?? "";
  }

  return (
    <Card className="max-w-2xl">
      <form onSubmit={handleSubmit} className="space-y-6">
        <Input
          label={t("copy_id_label")}
          placeholder={t("copy_id_placeholder")}
          value={copyId}
          onChange={(e) => setCopyId(e.target.value)}
          required
        />

        <Textarea
          label={t("problem_statement_label")}
          placeholder={t("problem_statement_placeholder")}
          value={problemStatement}
          onChange={(e) => setProblemStatement(e.target.value)}
          rows={3}
        />

        <Textarea
          label={t("reference_label")}
          placeholder={t("reference_placeholder")}
          value={referenceCorrection}
          onChange={(e) => setReferenceCorrection(e.target.value)}
          rows={3}
        />

        <div>
          <p className="mb-3 text-sm font-medium text-slate-700">{t("source_label")}</p>
          <div className="mb-4 flex gap-2">
              <Button
                type="button"
                variant={mode === "image" ? "primary" : "secondary"}
                size="sm"
                onClick={() => setMode("image")}
              >
                {t("image_option")}
              </Button>
              <Button
                type="button"
                variant={mode === "text" ? "primary" : "secondary"}
                size="sm"
                onClick={() => setMode("text")}
              >
                {t("text_option")}
              </Button>
          </div>

          {mode === "image" ? (
            <div className="space-y-3">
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
              {image ? (
                <div className="flex items-start gap-3 rounded-lg border border-slate-200 bg-slate-50 p-3">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img
                    src={image.previewUrl}
                    alt={t("scanned_copy_alt")}
                    className="h-32 rounded-md object-contain"
                  />
                  <div className="flex-1">
                    <p className="text-sm font-medium">{image.file.name}</p>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={clear}
                    >
                      {t("remove_button")}
                    </Button>
                  </div>
                </div>
              ) : (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => fileInputRef.current?.click()}
                >
                  {t("select_image")}
                </Button>
              )}
            </div>
          ) : (
            <Textarea
              label={t("ocr_label")}
              placeholder={t("ocr_placeholder")}
              value={rawOcrText}
              onChange={(e) => setRawOcrText(e.target.value)}
              rows={8}
            />
          )}
        </div>

        {(uploadError) && (
          <Alert variant="error">{uploadError}</Alert>
        )}

        <Button
          type="submit"
          size="lg"
          isLoading={isUploading}
          disabled={!copyId.trim() || (mode === "image" && !image) || (mode === "text" && !rawOcrText.trim())}
        >
          {t("launch_button")}
        </Button>
      </form>
    </Card>
  );
}
