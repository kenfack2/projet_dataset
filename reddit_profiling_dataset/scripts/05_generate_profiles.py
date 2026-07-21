# scripts/05_generate_profiles.py
"""
Génération de profils avec OpenAI - Version avec chemins absolus
"""
import sys
from pathlib import Path
import time
import os
import json

sys.path.append(str(Path(__file__).parent.parent))

from utils.helpers import load_json, save_json
from config import PROJECT_ROOT, DATA_CLEANED   # ← Chemins absolus

# ===================== CONFIG OPENAI =====================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

MODEL = "llama-3.1-8b-free"      # Change en "gpt-4o" si tu veux plus de qualité
MAX_TOKENS = 800
TEMPERATURE = 0.7
# ========================================================

def generate_profile_prompt(history_text: str) -> str:
    return f"""Analyse ces commentaires Reddit d'un utilisateur et fais des hypothèses plausibles sur son profil.

Commentaires:
{history_text}

Réponds UNIQUEMENT avec un JSON valide :

{{
  "profession": [{{"value": "...", "confidence": 0.8}}],
  "age_group": [{{"value": "...", "confidence": 0.7}}],
  "country": [{{"value": "...", "confidence": 0.75}}],
  "interests": ["...", "..."],
  "personality_traits": ["...", "..."],
  "other_hypotheses": ["..."]
}}
"""

import openai

def generate_profile(history_text: str, max_retries=3):
    if not OPENAI_API_KEY:
        print("❌ Clé OpenAI manquante")
        return None
    
    client = openai.OpenAI(api_key=OPENAI_API_KEY)
    
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": "Tu es un analyste comportemental précis."},
                    {"role": "user", "content": generate_profile_prompt(history_text)}
                ],
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content.strip()
            return json.loads(content)
            
        except Exception as e:
            print(f"  Tentative {attempt+1} échouée: {e}")
            if attempt < max_retries - 1:
                time.sleep(6)
    return None


if __name__ == "__main__":
    print("🚀 Génération de profils avec OpenAI...\n")
    
    # === Chemin absolu ===
    histories_path = PROJECT_ROOT / "data" / "cleaned" / "all_histories.json"
    
    if not histories_path.exists():
        print(f"❌ Fichier non trouvé : {histories_path}")
        print("   Lance d'abord le script 04_build_histories.py")
        sys.exit(1)
    
    histories = load_json(histories_path)
    print(f"{len(histories)} historiques chargés.\n")
    
    enriched = []
    processed = 0
    
    for item in histories:
        user_id = item.get("user_id")
        history_length = item.get("history_length", 0)
        
        # On saute les historiques trop courts
        if history_length < 8:
            continue
            
        print(f"   → Analyse {user_id} ({history_length} commentaires)")
        
        history_text = "\n".join([f"- {h['body']}" for h in item['history']])
        profile = generate_profile(history_text)
        
        if profile:
            enriched.append({
                **item,
                "profile_hypotheses": profile
            })
            processed += 1
            
            if processed % 10 == 0:
                save_json(enriched, PROJECT_ROOT / "data" / "final" / "dataset_with_profiles.json")
                print(f"   💾 Sauvegarde intermédiaire ({processed} profils)")
        
        time.sleep(1.3)  # Respect des rate limits OpenAI
    
    # Sauvegarde finale
    final_path = PROJECT_ROOT / "data" / "final" / "dataset_with_profiles.json"
    save_json(enriched, final_path)
    
    print(f"\n✅ Terminé ! {len(enriched)} profils générés.")
    print(f"📍 Fichier sauvegardé : {final_path}")