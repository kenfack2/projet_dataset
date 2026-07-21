# scripts/04_build_histories.py
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from utils.helpers import save_json
from config import DATA_CLEANED, MAX_HISTORY_LENGTH, PROJECT_ROOT

def build_histories_for_user(df, user_id):
    df = df.sort_values('timestamp').reset_index(drop=True)
    histories = []
    
    max_len = min(MAX_HISTORY_LENGTH, len(df))
    
    for length in range(1, max_len + 1):
        history = df.iloc[:length].to_dict('records')
        histories.append({
            "user_id": user_id,           # déjà anonymisé
            "history_length": length,
            "history": history
        })
    return histories


if __name__ == "__main__":
    print("📚 Construction des historiques (utilisateurs déjà anonymisés)...\n")
    
    cleaned_files = sorted(DATA_CLEANED.glob("cleaned_*.csv"))
    print(f"{len(cleaned_files)} fichiers nettoyés trouvés.\n")
    
    all_histories = []
    
    for file in cleaned_files:
        try:
            df = pd.read_csv(file)
            if df.empty:
                continue
            user_id = df.iloc[0]['user_id']
            histories = build_histories_for_user(df, user_id)
            all_histories.extend(histories)
            print(f"✅ {user_id} → {len(histories)} historiques")
        except Exception as e:
            print(f"❌ Erreur {file.name}: {e}")
    
    output_path = PROJECT_ROOT / "data" / "cleaned" / "all_histories.json"
    save_json(all_histories, output_path)
    
    print(f"\n🎉 Total : {len(all_histories)} historiques générés")
    print(f"📍 Sauvegardé dans : {output_path}")