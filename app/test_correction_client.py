import asyncio
import websockets
import json
import requests

API_BASE = "http://localhost:8000"


def login(email: str, password: str) -> str:
    response = requests.post(f"{API_BASE}/auth/login", json={"email": email, "password": password})
    response.raise_for_status()
    return response.json()["access_token"]


async def test_correction_session():
    # 1. Connexion avec le compte professeur
    token = login("prof@example.com", "motdepasse123")  # ⚠️ remplace par tes vrais identifiants prof
    print(f"Token récupéré : {token[:30]}...")

    # 2. Texte de la copie imparfaite (celle qu'on a déjà testée en local)
    texte_copie = """
Part 1
1.1- BER = 10^-4, taille frame = 256 bytes.
1.2- Il faut trouver le nombre de frames avec erreur.
1.3- Data: BER, taille frame. Unknown: nombre erreurs.
1.4-
1.5- Non, je n'ai pas besoin de données supplémentaires.

Part 2
2.1- Pc = (1-BER)^L
2.2- Non

Part 3
3.1- Je vais calculer la probabilité puis le débit.
3.2-

Part 4
4- On pourrait utiliser ça pour le wifi peut-être.

Part 5
5- Nerr = 100 x 0.1852 = 18.52. Deff = 83435 bps.

Part 6
6.1- Oui ça semble correct.
6.2- Non je ne sais pas comment faire mieux.

Part 7
7.1- Oui, j'ai eu du mal avec les conversions d'unités.
7.2- Oui c'était utile pour m'organiser.
"""

    corrige_reference = """
Probability of a correct bit: P(bit_ok) = 1 - BER.
Probability of a completely correct frame: Pc = (1-BER)^Lbits.
Probability of an erroneous frame: Pe = 1 - Pc.
Effective throughput formula: Deff = (Correct frames x Lbits) / T.
Important: frame size must be converted from bytes to bits before applying BER.
"""

    # 3. Connexion WebSocket avec le token professeur
    uri = f"ws://localhost:8000/ws/correction/copy-test-1?token={token}"
    async with websockets.connect(uri) as ws:
        await ws.send(json.dumps({
            "scanned_image_path": "",
            "raw_ocr_text": texte_copie,
            "reference_correction": corrige_reference,
        }))

        response = await ws.recv()
        data = json.loads(response)
        print("\n=== Réponse reçue (pause HITL) ===")
        print(json.dumps(data, indent=2, ensure_ascii=False))

        # 4. Le prof valide tel quel
        await ws.send(json.dumps({"resume": {"approved": True}}))
        response = await ws.recv()
        print("\n=== Réponse finale ===")
        print(json.dumps(json.loads(response), indent=2, ensure_ascii=False))


asyncio.run(test_correction_session())