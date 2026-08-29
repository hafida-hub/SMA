import asyncio
import websockets
import json
import requests

API_BASE = "http://localhost:8000"


def login(email: str, password: str) -> str:
    response = requests.post(f"{API_BASE}/auth/login", json={"email": email, "password": password})
    response.raise_for_status()
    return response.json()["access_token"]


def upload_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        response = requests.post(f"{API_BASE}/upload", files={"file": f})
    response.raise_for_status()
    return response.json()["path"]


async def test_session():
    # 1. Connexion pour récupérer le token
    token = login("dad@example.com", "string")  # ⚠️ remplace par les identifiants que tu as créés
    print(f"Token récupéré : {token[:30]}...")

    # 2. Upload de l'image
    uploaded_path = upload_image("app/db/test_images/test_images.png")
    print(f"Image uploadée : {uploaded_path}")

    # 3. Connexion WebSocket AVEC le token
    uri = f"ws://localhost:8000/ws/tutor/ml-1?token={token}"
    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({
            "problem_statement": "Expliquer la différence entre apprentissage supervisé et non supervisé",
            "message": "Voici mon schéma sur les types d'apprentissage",
            "uploaded_image": uploaded_path,
        }))
        response = await ws.recv()
        print("Reçu :", response)

        await ws.send(json.dumps({"resume": {"confirmed": True}}))
        response = await ws.recv()
        print("Reçu :", response)

        await ws.send(json.dumps({"resume": {"message": "Les données étiquetées, c'est quand on connaît déjà la bonne réponse."}}))
        response = await ws.recv()
        print("Reçu :", response)


asyncio.run(test_session())