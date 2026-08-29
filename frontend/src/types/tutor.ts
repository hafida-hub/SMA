export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: Date;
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
}

export type TutorInterrupt = VisionConfirmationInterrupt | StudentReplyInterrupt;

export interface TutorServerResponse {
  thread_id: string;
  interrupt: TutorInterrupt | null;
  is_resolved: boolean;
}

export type TutorSocketStatus =
  | "idle"
  | "connecting"
  | "waiting"
  | "vision_confirmation"
  | "chatting"
  | "resolved"
  | "error";
