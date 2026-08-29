import jwt
from app.auth.security import decode_access_token


def verify_ws_token(token: str) -> dict | None:
    """Retourne le payload décodé si le token est valide, None sinon."""
    try:
        return decode_access_token(token)
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None
def require_role(payload: dict, required_role: str) -> bool:
    """Vérifie que le payload du token correspond au rôle requis."""
    return payload.get("role") == required_role