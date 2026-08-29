import uuid
from pathlib import Path
from pypdf import PdfReader
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from app.config import QDRANT_URL

client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")

COLLECTION_NAME = "corriges_types"
CHUNK_SIZE = 800  # caractères par chunk, ajustable

def extract_text_from_pdf(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def chunk_text(text: str, chunk_size: int = CHUNK_SIZE) -> list[str]:
    # Découpage simple par paragraphes, regroupés jusqu'à la taille cible
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks = []
    current_chunk = ""
    for para in paragraphs:
        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += " " + para
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = para
    if current_chunk:
        chunks.append(current_chunk.strip())
    return chunks

def seed_from_pdf(pdf_path: str, problem_id: str, problem_statement: str):
    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )
        print(f"Collection '{COLLECTION_NAME}' créée.")

    text = extract_text_from_pdf(pdf_path)
    chunks = chunk_text(text)

    points = []
    for chunk in chunks:
        vector = model.encode(chunk).tolist()
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "problem_id": problem_id,
                    "problem_statement": problem_statement,
                    "corrige_reference": chunk,
                },
            )
        )

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"{len(points)} chunk(s) indexé(s) depuis {pdf_path}")

if __name__ == "__main__":
    seed_from_pdf(
        pdf_path="app/db/corriges/machine_learning_corrige.pdf",
        problem_id="ml-1",
        problem_statement="Expliquer et appliquer l'algorithme de descente de gradient",
    )