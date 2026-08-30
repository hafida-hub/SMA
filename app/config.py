import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
POSTGRES_URL = os.getenv("POSTGRES_URL")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
INTERNAL_API_KEY = os.getenv("INTERNAL_API_KEY", "changeme-en-production")

print("Clé chargée :", GOOGLE_API_KEY[:8] if GOOGLE_API_KEY else "AUCUNE CLÉ TROUVÉE")
print("Clé interne chargée :", INTERNAL_API_KEY[:8] if INTERNAL_API_KEY else "AUCUNE CLÉ TROUVÉE")