# utils/helpers.py
import json
import pandas as pd
from pathlib import Path
import sys

# Ajoute le dossier du projet au PYTHONPATH
sys.path.append(str(Path(__file__).parent.parent))

def save_json(data, filepath):
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✅ Sauvegardé : {filepath}")

def load_json(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_dataframe(df, filepath):
    """Sauvegarde en CSV (solution stable)"""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    
    # Force l'extension CSV
    if isinstance(filepath, str):
        if not filepath.endswith('.csv'):
            filepath = filepath.replace('.parquet', '.csv')
    
    df.to_csv(filepath, index=False, encoding='utf-8')
    print(f"✅ DataFrame sauvegardé : {filepath}")