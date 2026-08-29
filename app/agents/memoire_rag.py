from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from app.graph.state import StudentSessionState
from app.config import QDRANT_URL

client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")

COLLECTION_NAME = "corriges_types"
SIMILARITY_THRESHOLD = 0.5  

def agent_memoire_rag(state: StudentSessionState) -> StudentSessionState:
    query_vector = model.encode(state["problem_statement"]).tolist()

    # --- DEBUG : requête sans seuil pour voir les scores réels ---
    debug_results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=3,
    ).points
    print(f"[DEBUG] Requête : '{state['problem_statement']}'")
    print(f"[DEBUG] Nombre de points dans la collection trouvés (sans seuil) : {len(debug_results)}")
    for r in debug_results:
        extrait = r.payload.get("corrige_reference", "")[:60]
        print(f"[DEBUG] score={r.score:.3f} | extrait='{extrait}'")
    print(f"[DEBUG] Seuil actuel : {SIMILARITY_THRESHOLD}")
    # --- FIN DEBUG ---

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=3,
        score_threshold=SIMILARITY_THRESHOLD,
    ).points

    if results:
        # Concatène les chunks pertinents trouvés au-dessus du seuil
        corrige = "\n\n".join([r.payload.get("corrige_reference", "") for r in results])
        state["_corrige_reference_temp"] = corrige
        state["_rag_found"] = True
    else:
        state["_corrige_reference_temp"] = "AUCUN_CORRIGE_TROUVE"
        state["_rag_found"] = False

    return state
