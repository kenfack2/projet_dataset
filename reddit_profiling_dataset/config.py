from pathlib import Path

# config.py
MIN_COMMENTS = 30
MIN_WORDS_PER_COMMENT = 15
TARGET_USERS_COUNT = 150
MAX_HISTORY_LENGTH = 50      
# Racine du projet (très important)
PROJECT_ROOT = Path(__file__).parent.resolve()

# Dossiers principaux
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_CLEANED = PROJECT_ROOT / "data" / "cleaned"
DATA_FINAL = PROJECT_ROOT / "data" / "final"

# Création automatique des dossiers
for folder in [DATA_RAW, DATA_CLEANED, DATA_FINAL]:
    folder.mkdir(parents=True, exist_ok=True)