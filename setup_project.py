import os
from pathlib import Path

def create_project_structure():
    project_name = "reddit_profiling_dataset"
    
    # Structure des dossiers
    dirs = [
        f"{project_name}/data/raw",
        f"{project_name}/data/cleaned",
        f"{project_name}/data/final",
        f"{project_name}/scripts",
        f"{project_name}/notebooks",
        f"{project_name}/utils",
    ]
    
    # Création des dossiers
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
        print(f"✅ Dossier créé : {d}")
    
    # Fichiers principaux
    files = {
        f"{project_name}/config.py": """# Configuration du projet
MIN_COMMENTS = 30
MIN_WORDS_PER_COMMENT = 15
TARGET_USERS = 150
MAX_HISTORY_LENGTH = 20

# À remplir plus tard
REDDIT_CLIENT_ID = ""
REDDIT_CLIENT_SECRET = ""
REDDIT_USER_AGENT = "profiling_dataset_bot (by u/votre_username)"
""",

        f"{project_name}/scripts/01_select_users.py": """# Sélection des utilisateurs Reddit
print("Ce script servira à sélectionner les utilisateurs")
# On le remplira ensemble plus tard
""",

        f"{project_name}/scripts/02_fetch_comments.py": """import pandas as pd
# Script de récupération des commentaires
print("Script de fetch prêt")
""",

        f"{project_name}/scripts/03_clean.py": """# Nettoyage des données
print("Script de nettoyage")
""",

        f"{project_name}/scripts/04_build_histories.py": """# Création des historiques progressifs
print("Script d'historiques")
""",

        f"{project_name}/scripts/05_generate_profiles.py": """# Génération des hypothèses de profil avec LLM
print("Script de profilage LLM")
""",

        f"{project_name}/utils/helpers.py": """import json
from datetime import datetime

def save_json(data, filepath):
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ Sauvegardé : {filepath}")

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)
""",

        f"{project_name}/README.md": """# Reddit Profiling Dataset

Projet pour créer un dataset de traces utilisateurs Reddit pour l'étude du profilage implicite des LLMs.

## Structure
- `data/raw/` → données brutes
- `data/cleaned/` → données nettoyées
- `data/final/` → dataset final
- `scripts/` → scripts par étape

## Installation
pip install praw pandas requests tqdm
""",
    }
    
    for filepath, content in files.items():
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Fichier créé : {filepath}")

if __name__ == "__main__":
    create_project_structure()
    print("\n🎉 Structure du projet créée avec succès !")
    print(f"Va dans le dossier '{project_name}' et commence par lire le README.md")