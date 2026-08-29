export interface PhaseFeedback {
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

export const PHASE_KEYS = [
  "phase_1",
  "phase_2",
  "phase_3",
  "phase_4",
  "phase_5",
  "phase_6",
  "phase_7",
] as const;

export type PhaseKey = (typeof PHASE_KEYS)[number];

export type AdjustedScores = Record<PhaseKey, number>;
