from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from app.graph_prof.state import CorrectionState
from app.config import QDRANT_URL

client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")

COLLECTION_NAME = "corriges_types"
SIMILARITY_THRESHOLD = 0.5


def agent_memoire_rag_prof(state: CorrectionState) -> CorrectionState:
    # Si un corrigé a déjà été fourni directement (ex: tests manuels, ou le prof
    # l'a associé lui-même à l'exercice), on ne l'écrase pas par une recherche RAG.
    if state.get("reference_correction"):
        state["_rag_found"] = True
        return state

    problem_statement = state.get("problem_statement")
    if not problem_statement:
        state["reference_correction"] = None
        state["_rag_found"] = False
        state["needs_human_review"] = True
        return state

    query_vector = model.encode(problem_statement).tolist()

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=3,
        score_threshold=SIMILARITY_THRESHOLD,
    ).points

    if results:
        corrige = "\n\n".join([r.payload.get("corrige_reference", "") for r in results])
        state["reference_correction"] = corrige
        state["_rag_found"] = True
    else:
        state["reference_correction"] = None
        state["_rag_found"] = False
        state["needs_human_review"] = True

    return state
