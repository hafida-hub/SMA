from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, UserRole
from app.auth.schemas import UserCreate, UserLogin, Token
from app.auth.security import hash_password, verify_password, create_access_token
from app.auth.security import decode_access_token
from fastapi import Header
from app.i18n import t as _t
import uuid

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Token)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé.")

    try:
        role = UserRole(user_data.role)
    except ValueError:
        raise HTTPException(status_code=400, detail="Rôle invalide. Utilisez 'etudiant' ou 'professeur'.")

    user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
        role=role,
        preferred_locale=user_data.preferred_locale or "fr",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"access_token": token, "token_type": "bearer"}


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect.")

    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"access_token": token, "token_type": "bearer"}


@router.get("/me")
def get_me(authorization: str | None = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail=_t("errors.token_missing"))
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail=_t("errors.token_invalid"))

    user = db.query(User).filter(User.id == uuid.UUID(payload.get("sub"))).first()
    if not user:
        raise HTTPException(status_code=404, detail=_t("errors.user_not_found"))

    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role.value,
        "preferred_locale": user.preferred_locale or "fr",
    }


@router.patch("/me")
def update_me(data: dict, authorization: str | None = Header(None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail=_t("errors.token_missing"))
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail=_t("errors.token_invalid"))

    user = db.query(User).filter(User.id == uuid.UUID(payload.get("sub"))).first()
    if not user:
        raise HTTPException(status_code=404, detail=_t("errors.user_not_found"))

    # Allow updating preferred_locale only for now
    if "preferred_locale" in data:
        user.preferred_locale = data["preferred_locale"]
    db.commit()
    return {"message": "Profil mis à jour.", "preferred_locale": user.preferred_locale}