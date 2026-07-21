# scripts/02_fetch_comments.py
import sys
from pathlib import Path
import time
import random
import json

# Ajoute la racine du projet
sys.path.append(str(Path(__file__).parent.parent))

import requests
import pandas as pd
from tqdm import tqdm
from utils.helpers import save_dataframe
from config import DATA_RAW, PROJECT_ROOT, MIN_COMMENTS   # ← Chemins absolus

def fetch_user_comments(username, limit=200):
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
            print(f"  ⏳ Rate limit → pause 12s pour {username}")
            time.sleep(12)
            return None
            
        if resp.status_code != 200:
            print(f"  ❌ {username} → HTTP {resp.status_code}")
            return None
        
        data = resp.json().get('data', [])
        if len(data) < MIN_COMMENTS:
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
    print("📥 Récupération des commentaires (version avec chemins absolus)...\n")
    
    # Chargement de la liste d'utilisateurs
    users_path = PROJECT_ROOT / "data" / "raw" / "selected_users.json"
    
    with open(users_path, encoding='utf-8') as f:
        users = json.load(f)["users"]
    
    print(f"{len(users)} utilisateurs chargés.\n")
    
    for username in tqdm(users):
        df = fetch_user_comments(username)
        if df is not None and not df.empty:
            csv_path = DATA_RAW / f"comments_{username}.csv"
            save_dataframe(df, csv_path)
        
        # Pause importante pour éviter le rate limit
        time.sleep(2.8 + random.uniform(0.4, 1.2))
    
    print("\n✅ Récupération terminée !")