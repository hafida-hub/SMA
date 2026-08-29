"use client";

import { useCallback, useState } from "react";
import { uploadImage, ApiError } from "@/lib/api";
import {
  ALLOWED_IMAGE_TYPES,
  MAX_IMAGE_SIZE_MB,
} from "@/lib/constants";

export interface ImagePreview {
  file: File;
  previewUrl: string;
  uploadedPath: string | null;
}

export function useImageUpload() {
  const [image, setImage] = useState<ImagePreview | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectFile = useCallback((file: File) => {
    setError(null);

    if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
      setError("Format non autorisé. Utilisez JPG, PNG ou WebP.");
      return;
    }

    const sizeMb = file.size / (1024 * 1024);
    if (sizeMb > MAX_IMAGE_SIZE_MB) {
      setError(
        `Fichier trop volumineux (${sizeMb.toFixed(1)} Mo). Maximum : ${MAX_IMAGE_SIZE_MB} Mo.`,
      );
      return;
    }

    setImage((prev) => {
      if (prev) URL.revokeObjectURL(prev.previewUrl);
      return {
        file,
        previewUrl: URL.createObjectURL(file),
        uploadedPath: null,
      };
    });
  }, []);

  const upload = useCallback(async (): Promise<string | null> => {
    if (!image) return null;

    if (image.uploadedPath) return image.uploadedPath;

    setIsUploading(true);
    setError(null);

    try {
      const result = await uploadImage(image.file);
      setImage((prev) =>
        prev ? { ...prev, uploadedPath: result.path } : null,
      );
      return result.path;
    } catch (err) {
      const message =
        err instanceof ApiError ? err.message : "Échec de l'upload.";
      setError(message);
      return null;
    } finally {
      setIsUploading(false);
    }
  }, [image]);

  const clear = useCallback(() => {
    setImage((prev) => {
      if (prev) URL.revokeObjectURL(prev.previewUrl);
      return null;
    });
    setError(null);
  }, []);

  return { image, isUploading, error, selectFile, upload, clear, setError };
}
