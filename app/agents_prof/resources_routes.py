import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import PedagogicalResource
from app.auth.dependencies import verify_ws_token, require_role
from app.config import QDRANT_URL

router = APIRouter(prefix="/resources", tags=["resources"])

qdrant_client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")
RESOURCES_COLLECTION = "ressources_pedagogiques"


def ensure_collection():
    if not qdrant_client.collection_exists(RESOURCES_COLLECTION):
        qdrant_client.create_collection(
            collection_name=RESOURCES_COLLECTION,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )


class ResourceCreate(BaseModel):
    problem_id: str
    title: str
    content_or_url: str
    resource_type: str  # "extrait_cours" | "resume_notebooklm" | "exercice"


def _verify_professor(token: str):
    payload = verify_ws_token(token)
    if payload is None or not require_role(payload, "professeur"):
        raise HTTPException(status_code=403, detail="Accès réservé aux professeurs.")
    return payload


@router.post("")
def create_resource(resource: ResourceCreate, token: str = Query(...), db: Session = Depends(get_db)):
    """Dépose une nouvelle ressource, NON validée par défaut."""
    payload = _verify_professor(token)
    ensure_collection()

    new_resource = PedagogicalResource(
        problem_id=resource.problem_id,
        title=resource.title,
        content_or_url=resource.content_or_url,
        resource_type=resource.resource_type,
        added_by=uuid.UUID(payload["sub"]),
        validated=False,
    )
    db.add(new_resource)
    db.commit()
    db.refresh(new_resource)

    return {
        "id": str(new_resource.id),
        "title": new_resource.title,
        "validated": new_resource.validated,
        "message": "Ressource déposée, en attente de validation avant indexation.",
    }


@router.get("")
def list_resources(problem_id: str = Query(None), token: str = Query(...), db: Session = Depends(get_db)):
    """Liste les ressources, filtrable par problem_id."""
    _verify_professor(token)

    query = db.query(PedagogicalResource)
    if problem_id:
        query = query.filter(PedagogicalResource.problem_id == problem_id)

    resources = query.all()
    return [
        {
            "id": str(r.id),
            "problem_id": r.problem_id,
            "title": r.title,
            "resource_type": r.resource_type,
            "validated": r.validated,
            "content_preview": r.content_or_url[:150],
        }
        for r in resources
    ]


@router.post("/{resource_id}/validate")
def validate_resource(resource_id: str, token: str = Query(...), db: Session = Depends(get_db)):
    """
    Valide une ressource : à partir de ce moment, elle est indexée dans Qdrant
    et devient utilisable par le Planificateur. Sans validation explicite du
    prof, une ressource n'est JAMAIS visible par les agents (garde-fou HITL).
    """
    _verify_professor(token)
    ensure_collection()

    resource = db.query(PedagogicalResource).filter(PedagogicalResource.id == uuid.UUID(resource_id)).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Ressource introuvable.")

    resource.validated = True
    db.commit()

    # Indexation dans Qdrant, seulement maintenant qu'elle est validée
    vector = model.encode(resource.title + " " + resource.content_or_url).tolist()
    qdrant_client.upsert(
        collection_name=RESOURCES_COLLECTION,
        points=[
            PointStruct(
                id=str(resource.id),
                vector=vector,
                payload={
                    "problem_id": resource.problem_id,
                    "title": resource.title,
                    "content": resource.content_or_url,
                    "resource_type": resource.resource_type,
                },
            )
        ],
    )

    return {"id": str(resource.id), "validated": True, "message": "Ressource validée et indexée."}


@router.delete("/{resource_id}")
def delete_resource(resource_id: str, token: str = Query(...), db: Session = Depends(get_db)):
    """Supprime une ressource, y compris de Qdrant si elle y était indexée."""
    _verify_professor(token)

    resource = db.query(PedagogicalResource).filter(PedagogicalResource.id == uuid.UUID(resource_id)).first()
    if not resource:
        raise HTTPException(status_code=404, detail="Ressource introuvable.")

    db.delete(resource)
    db.commit()

    try:
        qdrant_client.delete(collection_name=RESOURCES_COLLECTION, points_selector=[resource_id])
    except Exception:
        pass  # pas grave si elle n'était pas indexée (jamais validée)

    return {"message": "Ressource supprimée."}
