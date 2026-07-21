# scripts/01_select_users.py
"""
Récupère automatiquement des utilisateurs Reddit actifs (version étendue)
"""
import sys
from pathlib import Path
import time
import random

# Ajoute la racine du projet
sys.path.append(str(Path(__file__).parent.parent))

import requests
from utils.helpers import save_json
from config import DATA_RAW, PROJECT_ROOT   # ← Import des chemins absolus

def get_active_users_from_subreddit(subreddit="AskReddit", limit=50, min_comments=2):
    """Récupère des auteurs avec plusieurs commentaires"""
    url = "https://api.pullpush.io/reddit/comment/search"
    params = {
        'subreddit': subreddit,
        'limit': 100,
        'sort': 'created_utc',
        'order': 'desc'
    }
    
    try:
        resp = requests.get(url, params=params, timeout=20)
        if resp.status_code != 200:
            print(f"  ❌ {subreddit} → {resp.status_code}")
            return []
            
        data = resp.json().get('data', [])
        
        users = {}
        for comment in data:
            author = comment.get('author')
            if author and author != "[deleted]" and not author.startswith("AutoModerator"):
                users[author] = users.get(author, 0) + 1
        
        active_users = [user for user, count in users.items() if count >= min_comments]
        return active_users[:limit]
    
    except Exception as e:
        print(f"  Erreur {subreddit}: {e}")
        return []


if __name__ == "__main__":
    print("🔍 Recherche étendue d'utilisateurs actifs...\n")
    
    # === Grande liste de subreddits ===
    subreddits = [
        "AskReddit", "explainlikeimfive", "showerthoughts", "mildlyinteresting",
        "LifeProTips", "GetMotivated", "todayilearned", "AskEurope", "AskMen",
        "AskWomen", "AskHistorians", "NoStupidQuestions",
        "python", "MachineLearning", "dataisbeautiful", "science", "technology",
        "programming", "datascience", "computerscience", "space", "Futurology",
        "books", "movies", "television", "music", "gaming", "anime", "manga",
        "Fantasy", "scifi", "boardgames", "truegaming",
        "personalfinance", "Fitness", "food", "DIY", "travel", "europe", "france",
        "worldnews", "news", "politics", "relationship_advice", "AmItheAsshole",
        "memes", "funny", "wholesomememes", "dankmemes", "aww", "sports",
        "history", "philosophy", "psychology", "productivity", "selfimprovement",
        "gardening", "cooking", "photography", "art", "cars", "buildapc"
    ]
    
    all_users = []
    seen = set()
    
    for i, sub in enumerate(subreddits):
        print(f"   → {i+1:2d}/{len(subreddits)} r/{sub}")
        users = get_active_users_from_subreddit(sub, limit=40, min_comments=2)
        
        for u in users:
            if u not in seen:
                seen.add(u)
                all_users.append(u)
        
        # Pause anti-rate limit
        time.sleep(1.8 + random.uniform(0, 1))
    
    # Limite à 250 utilisateurs max
    all_users = all_users[:250]
    
    data = {
        "users": all_users,
        "count": len(all_users),
        "source": "auto_extended",
        "timestamp": time.strftime("%Y-%m-%d %H:%M")
    }
    
    # === Sauvegarde avec chemin absolu ===
    output_path = DATA_RAW / "selected_users.json"
    save_json(data, output_path)
    
    print(f"\n✅ {len(all_users)} utilisateurs actifs récupérés !")
    print("Aperçu :", all_users[:15])
    print(f"📍 Fichier sauvegardé : {output_path}")