# scripts/03_clean.py
import sys
from pathlib import Path
import json

sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from utils.helpers import save_dataframe
from config import DATA_RAW, DATA_CLEANED, MIN_WORDS_PER_COMMENT

# Dictionnaire global pour garder la même ID anonyme partout
global_user_mapping = {}

def clean_text(text):
    if not isinstance(text, str):
        return None
    text = text.strip()
    if len(text.split()) < MIN_WORDS_PER_COMMENT:
        return None
    if text.lower() in ["[deleted]", "[removed]"]:
        return None
    return text

def get_anonymous_id(original_username):
    """Retourne le même ID anonyme pour le même utilisateur"""
    if original_username not in global_user_mapping:
        next_id = len(global_user_mapping) + 1
        global_user_mapping[original_username] = f"user_{next_id:03d}"
    return global_user_mapping[original_username]

def clean_user_comments(input_path, output_path):
    df = pd.read_csv(input_path)
    
    if df.empty:
        return None
    
    original_username = df.iloc[0]['user_id']
    anon_id = get_anonymous_id(original_username)
    
    # Nettoyage du texte
    df['body'] = df['body'].apply(clean_text)
    df = df.dropna(subset=['body']).reset_index(drop=True)
    
    if len(df) < 20:
        print(f"❌ Trop peu de commentaires ({len(df)}) → {input_path.name}")
        return None
    
    # Anonymisation
    df = df.copy()
    df['user_id'] = anon_id
    
    save_dataframe(df, output_path)
    
    print(f"✅ {anon_id} ({original_username}) → {len(df)} commentaires")
    return df


if __name__ == "__main__":
    print("🧹 Nettoyage + Anonymisation globale...\n")
    
    raw_files = sorted(DATA_RAW.glob("comments_*.csv"))
    print(f"{len(raw_files)} fichiers utilisateurs trouvés.\n")
    
    for file in raw_files:
        # Nom du fichier de sortie avec ID anonyme
        output_path = DATA_CLEANED / f"cleaned_userXXX.csv"  # temporaire
        # On va renommer après traitement
        temp_df = clean_user_comments(file, output_path)
        
        if temp_df is not None:
            anon_id = temp_df.iloc[0]['user_id']
            final_output = DATA_CLEANED / f"cleaned_{anon_id}.csv"
            # On renomme le fichier
            if output_path.exists():
                output_path.rename(final_output)
            else:
                save_dataframe(temp_df, final_output)
    
    # Sauvegarde du mapping global
    mapping_path = DATA_CLEANED / "user_mapping_global.json"
    with open(mapping_path, 'w', encoding='utf-8') as f:
        json.dump(global_user_mapping, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ Anonymisation terminée ! Mapping sauvegardé dans : {mapping_path}")