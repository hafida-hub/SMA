from typing import TypedDict, Optional, Literal


class CorrectionState(TypedDict):
    thread_id: str
    copy_id: str
    problem_statement: Optional[str]
    scanned_image_path: str
    raw_ocr_text: Optional[str]

    detected_format: Optional[Literal["c2pct", "exercice_classique", "inconnu"]]
    format_confidence: Optional[float]
    format_reasoning: Optional[str]

    structured_answers: Optional[dict]

    reference_correction: Optional[str]
    _rag_found: bool

    phase_scores: Optional[dict]
    justifications: Optional[dict]

    final_grade: Optional[float]
    needs_human_review: bool

    professor_validated: bool
    professor_adjustments: Optional[dict]