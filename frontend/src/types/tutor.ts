export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: Date;
  // optional suggested resources attached to assistant messages
  suggestedResources?: Record<string, { title: string; type: string; excerpt?: string }[]>;
}

export interface TutorInitPayload {
  problem_statement: string;
  message: string;
  uploaded_image: string | null;
}

export interface VisionConfirmationInterrupt {
  type: "vision_confirmation";
  description_draft: string;
  message: string;
}

export interface StudentReplyInterrupt {
  type: "student_reply";
  tutor_message: string;
  suggested_resources?: Record<string, { title: string; type: string; excerpt?: string }[]>;
}

export type TutorInterrupt = VisionConfirmationInterrupt | StudentReplyInterrupt;

export interface TutorServerResponse {
  thread_id: string;
  interrupt: TutorInterrupt | null;
  is_resolved: boolean;
  // backend may include suggested_resources at top level as well
  suggested_resources?: Record<string, { title: string; type: string; excerpt?: string }[]>;
}

export type TutorSocketStatus =
  | "idle"
  | "connecting"
  | "waiting"
  | "vision_confirmation"
  | "chatting"
  | "resolved"
  | "error";
