import uuid
import enum
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Boolean, Float, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.database import Base
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Boolean, Float, Text, Integer
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, Boolean, Float, Text, Integer, JSON


class UserRole(str, enum.Enum):
    etudiant = "etudiant"
    professeur = "professeur"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.etudiant)
    preferred_locale = Column(String, nullable=True, default="fr")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class TutorSession(Base):
    __tablename__ = "tutor_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    problem_id = Column(String, nullable=False)
    problem_statement = Column(String, nullable=False)
    is_resolved = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AgentTrace(Base):
    __tablename__ = "agent_traces"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id = Column(String, index=True, nullable=False)
    agent_name = Column(String, nullable=False)
    input_summary = Column(Text, nullable=True)
    output_summary = Column(Text, nullable=True)
    duration_ms = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CorrectionRecord(Base):
    __tablename__ = "correction_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id = Column(String, unique=True, index=True, nullable=False)
    professor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    copy_id = Column(String, nullable=False)
    detected_format = Column(String, nullable=True)
    final_grade = Column(Float, nullable=True)
    needs_human_review = Column(Boolean, default=False)
    professor_validated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    phase_scores = Column(JSON, nullable=True)
class SpacedRepetitionItem(Base):
    __tablename__ = "spaced_repetition_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    problem_id = Column(String, nullable=False)
    step_description = Column(Text, nullable=False)  # la notion/étape concernée
    repetitions = Column(Integer, default=0)
    easiness_factor = Column(Float, default=2.5)
    interval_days = Column(Integer, default=0)
    next_review_date = Column(DateTime(timezone=True), nullable=False)
    last_reviewed_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
class PedagogicalResource(Base):
    __tablename__ = "pedagogical_resources"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    problem_id = Column(String, nullable=False, index=True)
    title = Column(String, nullable=False)
    content_or_url = Column(Text, nullable=False)
    resource_type = Column(String, nullable=False)  # "extrait_cours", "resume_notebooklm", "exercice"
    added_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    validated = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())