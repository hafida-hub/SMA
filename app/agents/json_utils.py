import json


def extract_json_content(response) -> str:
    """Normalise la réponse d'un LLM en chaîne de texte propre,
    peu importe si le fournisseur retourne une string ou une liste de blocs
    (certains modèles Gemini renvoient response.content comme une liste)."""
    content = response.content

    if isinstance(content, list):
        # Concatène les blocs texte s'il y en a plusieurs
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and "text" in block:
                parts.append(block["text"])
        content = "".join(parts)

    content = content.strip()

    if content.startswith("```"):
        content = content.strip("`")
        if content.startswith("json"):
            content = content[4:]
        content = content.strip()

    return content


def safe_json_loads(response):
    """Combine extraction + parsing JSON en un seul appel."""
    content = extract_json_content(response)
    return json.loads(content)