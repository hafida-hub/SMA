export interface PhaseFeedback {
  // 'key' may be provided by the backend (e.g. "phase_1" or "question_1").
  // If absent, the human-readable `phase` field will be used as a fallback
  // (the UI will generate keys from it when necessary).
  key?: string;
  phase: string;
  score: string;
  commentaire: string;
}

export interface ProfessorValidationInterrupt {
  type: "professor_validation";
  copy_id: string;
  final_grade: number;
  feedback: PhaseFeedback[];
  needs_human_review: boolean;
  message: string;
  // Optional detected format reported by the backend (ex: 'c2pct' or 'exercice_classique')
  detected_format?: string;
}

export interface CorrectionInitPayload {
  scanned_image_path?: string;
  raw_ocr_text: string | null;
  reference_correction: string | null;
  problem_statement: string | null;
}

export interface CorrectionServerResponse {
  thread_id: string;
  interrupt: ProfessorValidationInterrupt | null;
  final_grade?: number;
  professor_validated?: boolean;
}

export type CorrectionSocketStatus =
  | "idle"
  | "connecting"
  | "processing"
  | "validation"
  | "validated"
  | "error";

// La clé n'est plus une liste fixe : elle dépend du format détecté
// ("phase_1".."phase_7" pour C2PCT, "question_1".."question_N" pour un
// exercice classique). On utilise directement les clés reçues du backend.
export type PhaseKey = string;

export type AdjustedScores = Record<PhaseKey, number>;