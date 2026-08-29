"use client";

import { FormEvent, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { useImageUpload } from "@/hooks/useImageUpload";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Textarea } from "@/components/ui/Textarea";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";

export function CorrectionForm() {
  const router = useRouter();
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
          label="Identifiant de la copie"
          placeholder="ex: copy-2024-004"
          value={copyId}
          onChange={(e) => setCopyId(e.target.value)}
          required
        />

        <Textarea
          label="Énoncé du problème"
          placeholder="Énoncé utilisé pour la recherche du corrigé de référence (RAG)..."
          value={problemStatement}
          onChange={(e) => setProblemStatement(e.target.value)}
          rows={3}
        />

        <Textarea
          label="Corrigé de référence (optionnel)"
          placeholder="Si renseigné, remplace la recherche RAG automatique..."
          value={referenceCorrection}
          onChange={(e) => setReferenceCorrection(e.target.value)}
          rows={3}
        />

        <div>
          <p className="mb-3 text-sm font-medium text-slate-700">
            Source de la copie
          </p>
          <div className="mb-4 flex gap-2">
            <Button
              type="button"
              variant={mode === "image" ? "primary" : "secondary"}
              size="sm"
              onClick={() => setMode("image")}
            >
              Image scannée
            </Button>
            <Button
              type="button"
              variant={mode === "text" ? "primary" : "secondary"}
              size="sm"
              onClick={() => setMode("text")}
            >
              Texte extrait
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
                    alt="Copie scannée"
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
                      Retirer
                    </Button>
                  </div>
                </div>
              ) : (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => fileInputRef.current?.click()}
                >
                  Sélectionner une image
                </Button>
              )}
            </div>
          ) : (
            <Textarea
              label="Texte OCR / réponses de l'étudiant"
              placeholder="Collez ici le texte extrait de la copie..."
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
          Lancer la correction
        </Button>
      </form>
    </Card>
  );
}
