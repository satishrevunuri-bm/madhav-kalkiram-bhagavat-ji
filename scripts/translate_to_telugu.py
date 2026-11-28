# -*- coding: utf-8 -*-
"""
Translates Srimad Bhagavatam Canto 1, Chapter 1 from en_base.json into Telugu (te_base.json)
using Gemini 2.5 Flash on Vertex AI.
Generates:
  1. High-fidelity Telugu translation (Tatparyam) with deep Bhakti and reverence.
  2. Word-by-word Telugu meanings (Pratipadartham).
  3. Sanskrit Mula Shloka in pristine Telugu script (for chanting/recitation).
  4. Retained IAST transliteration.
"""

import os
import json
import time
from pathlib import Path
from google import genai
from google.genai import types

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons" / "sk1" / "ch01"
EN_BASE_FILE = JSONS_DIR / "en_base.json"
TE_BASE_FILE = JSONS_DIR / "te_base.json"

KEY_FILE = SCRIPT_DIR / "gcp_vertexai_key.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(KEY_FILE)

client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
MODEL_ID = "gemini-2.5-flash"

SYSTEM_PROMPT = """
You are a revered Vedic scholar, Sanskrit grammarian, and master of classical Telugu devotional literature (in the exalted tradition of Bammera Potana, Tirumala Tirupati Devasthanams, and Sri Vaishnava Acharyas).
You are translating Srimad Bhagavata Mahapurana (Canto 1, Chapter 1) into pure, elegant, devotional Telugu (భక్తి రసభరితమైన తెలుగు).

STRICT DEVOTIONAL GUIDELINES:
1. Tone: Utmost Bhakti, humility, surrender, and love for Bhagavan Sri Krishna / Vasudeva. Avoid dry academic or mechanical phrases.
2. In 'translate':
   - 'synonyms_label': "ప్రతిపదార్థం"
   - 'translation_label': "తాత్పర్యం"
   - 'prev_chapter_btn': "మునుపటి అధ్యాయం"
   - 'next_chapter_btn': "తరువాతి అధ్యాయం"
   - 'v{n}_synonyms': Sanskrit words mapped to lucid, devotional Telugu meanings (e.g., ఓం—పరబ్రహ్మ స్వరూపము; నమః—భక్తిపూర్వక ప్రణామాలు, శరణాగతి; భగవతే—సమస్త కల్యాణ గుణ పరిపూర్ణుడైన భగవంతునకు...).
   - 'v{n}_translation': Eloquent, flowing devotional explanation (తాత్పర్యం) capturing the inner feelings of Veda Vyasa, Shaunaka, and the sages of Naimisharanya.
3. In 'transliterate':
   - 'v{n}_sanskrit': Accurately transcribe the Sanskrit shloka into pure, classical Telugu script (తెలుగు లిపి) with correct conjunct consonants (వత్తులు), preserving avagraha (ऽ), visarga (:), anusvara (ం), and dandas (। and ॥).
   - 'v{n}_iast': Retain the exact IAST transliteration provided in the input.

OUTPUT FORMAT:
Return ONLY a valid JSON object matching the exact keys requested.
"""

def translate_batch(batch_payload: dict, part_name: str) -> dict:
    print(f"[INFO] Translating {part_name} with Gemini 2.5 Flash...")
    config = types.GenerateContentConfig(
        temperature=0.1,
        response_mime_type="application/json"
    )
    
    user_prompt = f"""
Translate the following JSON section into Telugu following all instructions.
JSON TO TRANSLATE:
{json.dumps(batch_payload, ensure_ascii=False, indent=2)}
"""
    
    for attempt in range(3):
        try:
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=[SYSTEM_PROMPT, user_prompt],
                config=config
            )
            data = json.loads(resp.text)
            print(f"[SUCCESS] {part_name} translated successfully!")
            return data
        except Exception as e:
            print(f"[WARN] Attempt {attempt+1} failed for {part_name}: {e}")
            time.sleep(2 ** attempt)
            
    raise RuntimeError(f"Failed to translate {part_name} after 3 attempts.")

def main():
    if not EN_BASE_FILE.exists():
        print(f"[ERROR] English base file not found at: {EN_BASE_FILE}")
        return

    with open(EN_BASE_FILE, "r", encoding="utf-8") as f:
        en_data = json.load(f)

    meta = en_data.get("meta", {})
    tr = en_data.get("translate", {})
    tl = en_data.get("transliterate", {})

    # Part 1: Header + Verses 1 to 12
    batch1_tr = {
        "canto_badge": tr.get("canto_badge"),
        "chapter_badge": tr.get("chapter_badge"),
        "chapter_title": tr.get("chapter_title"),
        "chapter_intro": tr.get("chapter_intro"),
        "synonyms_label": tr.get("synonyms_label"),
        "translation_label": tr.get("translation_label"),
        "prev_chapter_btn": tr.get("prev_chapter_btn"),
        "next_chapter_btn": tr.get("next_chapter_btn"),
    }
    batch1_tl = {}

    for v in range(1, 13):
        batch1_tr[f"v{v}_synonyms"] = tr.get(f"v{v}_synonyms", "")
        batch1_tr[f"v{v}_translation"] = tr.get(f"v{v}_translation", "")
        batch1_tl[f"v{v}_sanskrit"] = tl.get(f"v{v}_sanskrit", "")
        batch1_tl[f"v{v}_iast"] = tl.get(f"v{v}_iast", "")

    # Part 2: Verses 13 to 23
    batch2_tr = {}
    batch2_tl = {}
    for v in range(13, 24):
        batch2_tr[f"v{v}_synonyms"] = tr.get(f"v{v}_synonyms", "")
        batch2_tr[f"v{v}_translation"] = tr.get(f"v{v}_translation", "")
        batch2_tl[f"v{v}_sanskrit"] = tl.get(f"v{v}_sanskrit", "")
        batch2_tl[f"v{v}_iast"] = tl.get(f"v{v}_iast", "")

    # Translate both parts
    res1 = translate_batch({"translate": batch1_tr, "transliterate": batch1_tl}, "Part 1 (Verses 1-12)")
    res2 = translate_batch({"translate": batch2_tr, "transliterate": batch2_tl}, "Part 2 (Verses 13-23)")

    # Merge results
    final_translate = {}
    final_translate.update(res1.get("translate", {}))
    final_translate.update(res2.get("translate", {}))

    final_transliterate = {}
    final_transliterate.update(res1.get("transliterate", {}))
    final_transliterate.update(res2.get("transliterate", {}))

    # Construct final Telugu base JSON
    final_te_data = {
        "meta": {
            "skandha_num": meta.get("skandha_num", 1),
            "chapter_num": meta.get("chapter_num", 1),
            "total_verses": meta.get("total_verses", 23),
            "chapter_name_sanskrit": meta.get("chapter_name_sanskrit", ""),
            "chapter_title_en": meta.get("chapter_title_en", ""),
            "prev_chapter_url": meta.get("prev_chapter_url"),
            "next_chapter_url": meta.get("next_chapter_url")
        },
        "translate": final_translate,
        "transliterate": final_transliterate
    }

    # Save to te_base.json
    with open(TE_BASE_FILE, "w", encoding="utf-8") as f:
        json.dump(final_te_data, f, ensure_ascii=False, indent=2)

    print(f"\n[ALL DONE] Successfully generated Telugu base JSON at: {TE_BASE_FILE}")
    print(f"[SUMMARY] Total translated keys: {len(final_translate)}, transliterated keys: {len(final_transliterate)}")

if __name__ == "__main__":
    main()
