import i18n
from pathlib import Path

LOCALES_DIR = Path(__file__).parent / "locales"

# Configure python-i18n
i18n.load_path.append(str(LOCALES_DIR))
i18n.set('fallback', 'fr')

def t(key: str, **kwargs) -> str:
    return i18n.t(key, **kwargs)
