import os
import uuid
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from langgraph.types import Command
from langgraph.checkpoint.postgres import PostgresSaver
from sqlalchemy.orm import Session
from app.graph.build_graph import build_test_graph
from app.graph_prof.build_graph_prof import build_correction_graph
from app.config import POSTGRES_URL
from app.db.database import Base, engine, SessionLocal
from app.db.models import TutorSession, CorrectionRecord
from app.auth.routes import router as auth_router
from app.auth.dependencies import verify_ws_token, require_role
from app.agents_prof.conseiller_pedagogique import agent_conseiller_pedagogique
from app.agents_prof.resources_routes import router as resources_router
from datetime import datetime, timezone
from app.db.models import User, SpacedRepetitionItem
from app.config import INTERNAL_API_KEY
from app.db.database import get_db
from app import i18n as i18n_module
from fastapi import Request

app_graph = None
app_graph_prof = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global app_graph, app_graph_prof

    Base.metadata.create_all(bind=engine)

    with PostgresSaver.from_conn_string(POSTGRES_URL) as checkpointer:
        checkpointer.setup()
        app_graph = build_test_graph(checkpointer=checkpointer)
        app_graph_prof = build_correction_graph(checkpointer=checkpointer)
        print("Checkpointer PostgreSQL initialisé, graphes étudiant et professeur prêts.")
        yield
    print("Fermeture de la connexion PostgreSQL.")


app = FastAPI(title="SMA Tuteur API", lifespan=lifespan)


@app.middleware("http")
async def locale_middleware(request: Request, call_next):
    # Determine locale from cookie NEXT_LOCALE, query param, or Accept-Language header
    locale = None
    if "NEXT_LOCALE" in request.cookies:
        locale = request.cookies.get("NEXT_LOCALE")
    elif "locale" in request.query_params:
        locale = request.query_params.get("locale")
    else:
        al = request.headers.get("accept-language")
        if al:
            locale = al.split(",")[0].split("-")[0]
    if not locale:
        locale = "fr"
    try:
        i18n_module.i18n.set('locale', locale)
    except Exception:
        i18n_module.i18n.set('locale', 'fr')
    response = await call_next(request)
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(resources_router)

UPLOAD_DIR = Path("app/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_FILE_SIZE_MB = 10


@app.get("/health")
def health_check():
    return {"status": "ok", "message": i18n_module.t("app.health_message")}


@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=i18n_module.t("errors.upload_format")
        )

    content = await file.read()
    size_mb = len(content) / (1024 * 1024)

    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=i18n_module.t("errors.file_too_large", max_mb=MAX_FILE_SIZE_MB)
        )

    unique_filename = f"{uuid.uuid4()}{extension}"
    file_path = UPLOAD_DIR / unique_filename

    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "filename": unique_filename,
        "path": str(file_path).replace("\\", "/"),
        "size_mb": round(size_mb, 2),
    }


# ============================================================
# MODULE ÉTUDIANT
# ============================================================

def build_initial_state(
    problem_id: str,
    problem_statement: str,
    first_message: str,
    uploaded_image: str | None = None,
    thread_id: str = "",
    user_id: str = "",
) -> dict:
    return {
        "thread_id": thread_id,
        "user_id": user_id,
        "problem_id": problem_id,
        "problem_statement": problem_statement,
        "expected_solution_steps": [],
        "student_message": first_message,
        "uploaded_image": uploaded_image,
        "image_description": None,
        "vision_pending_confirmation": False,
        "vision_description_draft": None,
        "vision_confirmed": False,
        "_vision_error": False,
        "error_type": None,
        "diagnosis_details": None,
        "current_step_index": 0,
        "attempts_on_current_step": 0,
        "hint_level": 0,
        "next_agent": None,
        "is_resolved": False,
        "conversation_history": [],
        "_corrige_reference_temp": None,
        "_rag_found": False,
        "_planificateur_refused": False,
        "_needs_professor_alert": False,
        "step_validated": False,
        "needs_reorientation": False,
        "suggested_resources": {},
    }


def extract_interrupt_payload(result: dict) -> dict | None:
    interrupts = result.get("__interrupt__")
    if interrupts:
        return interrupts[0].value
    return None


@app.websocket("/ws/tutor/{problem_id}")
async def websocket_tutor(websocket: WebSocket, problem_id: str, token: str = Query(...)):
    user_payload = verify_ws_token(token)
    if user_payload is None:
        await websocket.close(code=1008)
        return

    await websocket.accept()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    db: Session = SessionLocal()

    try:
        init_data = await websocket.receive_json()
        problem_statement = init_data.get("problem_statement", "")
        first_message = init_data.get("message", "")
        uploaded_image = init_data.get("uploaded_image")

        tutor_session = TutorSession(
            thread_id=thread_id,
            user_id=uuid.UUID(user_payload["sub"]),
            problem_id=problem_id,
            problem_statement=problem_statement,
        )
        db.add(tutor_session)
        db.commit()

        state = build_initial_state(
            problem_id, problem_statement, first_message, uploaded_image,
            thread_id=thread_id, user_id=user_payload["sub"],
        )

        result = app_graph.invoke(state, config=config)
        interrupt_payload = extract_interrupt_payload(result)

        await websocket.send_json({
            "thread_id": thread_id,
            "interrupt": interrupt_payload,
            "is_resolved": result.get("is_resolved", False),
            "suggested_resources": result.get("suggested_resources", {}),
        })

        while True:
            client_data = await websocket.receive_json()
            resume_payload = client_data.get("resume")

            result = app_graph.invoke(Command(resume=resume_payload), config=config)
            interrupt_payload = extract_interrupt_payload(result)

            await websocket.send_json({
                "thread_id": thread_id,
                "interrupt": interrupt_payload,
                "is_resolved": result.get("is_resolved", False),
                "suggested_resources": result.get("suggested_resources", {}),
            })

            if result.get("is_resolved", False) or not interrupt_payload:
                tutor_session.is_resolved = result.get("is_resolved", False)
                db.commit()
                break

    except WebSocketDisconnect:
        print(f"Client déconnecté (thread_id={thread_id}, user={user_payload.get('sub')})")
    finally:
        db.close()


# ============================================================
# MODULE PROFESSEUR
# ============================================================

def build_initial_correction_state(
    copy_id: str,
    scanned_image_path: str = "",
    raw_ocr_text: str | None = None,
    reference_correction: str | None = None,
    problem_statement: str | None = None,
    thread_id: str = "",
) -> dict:
    return {
        "thread_id": thread_id,
        "copy_id": copy_id,
        "problem_statement": problem_statement,
        "scanned_image_path": scanned_image_path,
        "raw_ocr_text": raw_ocr_text,
        "detected_format": None,
        "format_confidence": None,
        "format_reasoning": None,
        "structured_answers": None,
        "reference_correction": reference_correction,
        "_rag_found": bool(reference_correction),
        "phase_scores": None,
        "justifications": None,
        "final_grade": None,
        "needs_human_review": False,
        "professor_validated": False,
        "professor_adjustments": None,
    }


@app.websocket("/ws/correction/{copy_id}")
async def websocket_correction(websocket: WebSocket, copy_id: str, token: str = Query(...)):
    user_payload = verify_ws_token(token)
    if user_payload is None or not require_role(user_payload, "professeur"):
        await websocket.close(code=1008)
        return

    await websocket.accept()
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    db: Session = SessionLocal()

    try:
        init_data = await websocket.receive_json()
        scanned_image_path = init_data.get("scanned_image_path", "")
        raw_ocr_text = init_data.get("raw_ocr_text")
        reference_correction = init_data.get("reference_correction")
        problem_statement = init_data.get("problem_statement")

        correction_record = CorrectionRecord(
            thread_id=thread_id,
            professor_id=uuid.UUID(user_payload["sub"]),
            copy_id=copy_id,
        )
        db.add(correction_record)
        db.commit()

        state = build_initial_correction_state(
            copy_id, scanned_image_path, raw_ocr_text, reference_correction, problem_statement, thread_id=thread_id
        )

        result = app_graph_prof.invoke(state, config=config)
        interrupt_payload = extract_interrupt_payload(result)

        correction_record.detected_format = result.get("detected_format")
        db.commit()

        await websocket.send_json({
            "thread_id": thread_id,
            "interrupt": interrupt_payload,
        })

        while True:
            client_data = await websocket.receive_json()
            resume_payload = client_data.get("resume")

            result = app_graph_prof.invoke(Command(resume=resume_payload), config=config)
            interrupt_payload = extract_interrupt_payload(result)

            await websocket.send_json({
                "thread_id": thread_id,
                "interrupt": interrupt_payload,
                "final_grade": result.get("final_grade"),
                "professor_validated": result.get("professor_validated", False),
            })

            if not interrupt_payload:
                correction_record.final_grade = result.get("final_grade")
                correction_record.needs_human_review = result.get("needs_human_review", False)
                correction_record.professor_validated = result.get("professor_validated", False)
                correction_record.phase_scores = result.get("phase_scores")
                db.commit()
                break

    except WebSocketDisconnect:
        print(f"Prof déconnecté (thread_id={thread_id}, user={user_payload.get('sub')})")
    finally:
        db.close()


# ============================================================
# ANALYTICS — AGENT CONSEILLER PÉDAGOGIQUE
# ============================================================

@app.get("/analytics/class/{problem_id}")
def get_class_analytics(problem_id: str, token: str = Query(...)):
    user_payload = verify_ws_token(token)
    if user_payload is None or not require_role(user_payload, "professeur"):
        raise HTTPException(status_code=403, detail="Accès réservé aux professeurs.")

    return agent_conseiller_pedagogique(problem_id)


# Liste des corrections pour le professeur connecté
@app.get("/corrections")
def list_corrections(token: str = Query(...), problem_id: str | None = Query(None)):
    user_payload = verify_ws_token(token)
    if user_payload is None or not require_role(user_payload, "professeur"):
        raise HTTPException(status_code=403, detail="Accès réservé aux professeurs.")

    db: Session = SessionLocal()
    try:
        # Récupère les corrections pour ce professeur
        q = db.query(CorrectionRecord).filter(CorrectionRecord.professor_id == uuid.UUID(user_payload["sub"]))

        # paramètre optionnel pour filtrer plus tard (non utilisé si non fourni)
        # la table CorrectionRecord ne contient pas de problem_id directement, on ignore pour l'instant
        if problem_id:
            # Implémentation future : filtrer par problem_id si disponible
            pass

        records = q.order_by(CorrectionRecord.created_at.desc()).all()

        result = []
        for r in records:
            result.append({
                "thread_id": r.thread_id,
                "copy_id": r.copy_id,
                "detected_format": r.detected_format,
                "final_grade": r.final_grade,
                "professor_validated": bool(r.professor_validated),
                "needs_human_review": bool(r.needs_human_review),
                "created_at": r.created_at.isoformat() if r.created_at is not None else None,
            })

        return result
    finally:
        db.close()
        # ============================================================
# RÉVISION ESPACÉE — endpoint interne pour n8n
# ============================================================

@app.get("/spaced-repetition/due")
def get_due_reviews(internal_key: str = Query(...), db: Session = Depends(get_db)):
    """
    Expose les révisions dues aujourd'hui (ou en retard), pour que n8n
    puisse envoyer les rappels par email. Protégé par une clé interne,
    pas par un token utilisateur (ce n'est pas un utilisateur qui appelle).
    """
    if internal_key != INTERNAL_API_KEY:
        raise HTTPException(status_code=403, detail="Clé invalide.")

    now = datetime.now(timezone.utc)
    items = db.query(SpacedRepetitionItem).filter(
        SpacedRepetitionItem.next_review_date <= now
    ).all()

    results = []
    for item in items:
        user = db.query(User).filter(User.id == item.user_id).first()
        if not user:
            continue
        results.append({
            "user_email": user.email,
            "user_name": user.full_name or "Étudiant",
            "problem_id": item.problem_id,
            "step_description": item.step_description,
            "next_review_date": item.next_review_date.isoformat(),
        })

    return results