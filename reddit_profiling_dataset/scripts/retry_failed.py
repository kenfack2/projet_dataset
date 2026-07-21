# scripts/retry_failed.py
"""
Relance uniquement les utilisateurs qui ont échoué précédemment
"""
import sys
from pathlib import Path
import time
import random
import json

sys.path.append(str(Path(__file__).parent.parent))

import pandas as pd
from tqdm import tqdm
from utils.helpers import save_dataframe
from config import DATA_RAW, PROJECT_ROOT   # ← Chemins absolus

def fetch_user_comments(username, limit=200):
    import requests
    url = "https://api.pullpush.io/reddit/comment/search"
    params = {
        'author': username,
        'limit': limit,
        'sort': 'created_utc',
        'order': 'asc'
    }
    
    try:
        resp = requests.get(url, params=params, timeout=20)
        
        if resp.status_code == 429:
            print(f"  ⏳ Rate limit → pause longue pour {username}")
            time.sleep(15)
            return None
            
        if resp.status_code != 200:
            print(f"  ❌ {username} → HTTP {resp.status_code}")
            return None
        
        data = resp.json().get('data', [])
        if len(data) < MIN_COMMENTS:   # Attention : MIN_COMMENTS doit être importé
            print(f"  ❌ {username} : seulement {len(data)} commentaires")
            return None
            
        comments = [{
            'user_id': username,
            'timestamp': c['created_utc'],
            'subreddit': c['subreddit'],
            'body': c['body'],
            'post_title': c.get('link_title', ''),
            'comment_id': c['id']
        } for c in data]
        
        return pd.DataFrame(comments)
    
    except Exception as e:
        print(f"  Erreur {username}: {e}")
        return None


if __name__ == "__main__":
    # Chemins absolus
    raw_dir = DATA_RAW
    
    # === Trouve les utilisateurs déjà traités avec succès ===
    existing_files = list(raw_dir.glob("comments_*.csv"))
    processed_users = {f.stem.replace("comments_", "") for f in existing_files}
    
    # Charge la liste complète
    selected_path = PROJECT_ROOT / "data" / "raw" / "selected_users.json"
    with open(selected_path, encoding='utf-8') as f:
        all_users = json.load(f)["users"]
    
    # Utilisateurs à retenter
    to_retry = [u for u in all_users if u not in processed_users]
    
    print(f"🔄 {len(to_retry)} utilisateurs à retenter ({len(processed_users)} déjà OK)")
    
    if not to_retry:
        print("✅ Tous les utilisateurs ont été traités avec succès !")
        sys.exit(0)
    
    print(f"📍 Sauvegarde dans : {raw_dir}\n")
    
    for username in tqdm(to_retry):
        df = fetch_user_comments(username)
        if df is not None and not df.empty:
            csv_path = raw_dir / f"comments_{username}.csv"
            save_dataframe(df, csv_path)
        
        # Pause anti-rate limit
        time.sleep(2.5 + random.uniform(0.5, 1.5))