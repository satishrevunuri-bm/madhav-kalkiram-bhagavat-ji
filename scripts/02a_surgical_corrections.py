# -*- coding: utf-8 -*-
"""
02a_surgical_corrections.py
Surgical correction pipeline for Srimad Bhagavatam Verse 1 across all languages.
Performs focused re-generation of Verse 1 with strict anti-calque instructions:
  1. Enforces collective first-person plural ("we offer our humble obeisances... we meditate")
  2. Mandates 'Satyam Param' as Sākṣāt Parabrahma (साक्षात परमब्रह्म), strictly forbidding
     mundane personal/private calques like 'व्यक्तिगत', 'వ్యక్తిగత', 'ব্যক্তিগত'.
  3. Eliminates repetitive tautologies ("अपने स्वयं के स्वयंप्रकाशित") and duplicate stutters.
  4. Surgically updates only v1_synonyms and v1_translation in each language base JSON.

Usage:
  py scripts/02a_surgical_corrections.py --skandha 1 --chapter 1 --all-langs --workers 10
  py scripts/02a_surgical_corrections.py --skandha 1 --chapter 1 --langs "te,hi,bn,mr"
"""

import os
import sys
import json
import time
import argparse
import logging
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(threadName)s: %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
SRC_DIR = PROJECT_ROOT / "src"
JSONS_ROOT = SRC_DIR / "jsons"

KEY_FILE = SCRIPT_DIR / "gcp_vertexai_key.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(KEY_FILE)

client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
MODEL_ID = "gemini-2.5-flash"

INDIAN_LANG_CODES = {
    "te", "hi", "bn", "or", "ta", "kn", "ml", "gu", "mr", "pa", "as", 
    "sa", "mai", "bho", "awa", "doi", "kok", "brx", "mni", "raj", "bgc", 
    "bra", "hne", "kfy", "mag", "mwr", "new", "tcy", "ks", "ks-deva", "sat", "sd", "sd-deva"
}

LATIN_SCRIPT_KEYWORDS = [
    "English", "Spanish", "French", "German", "Portuguese", "Italian", "Dutch", 
    "Polish", "Swedish", "Danish", "Finnish", "Czech", "Romanian", "Tagalog", 
    "Swahili", "Turkish", "Vietnamese", "Indonesian", "Malay", "Latin", "Croatian", 
    "Slovak", "Slovenian", "Estonian", "Latvian", "Lithuanian", "Hungarian", "Albanian",
    "Basque", "Catalan", "Filipino", "Galician", "Haitian", "Icelandic", "Maltese", 
    "Welsh", "Bosnian", "Cebuano", "Corsican", "Esperanto", "Frisian", "Irish", 
    "Scots Gaelic", "Hausa", "Hmong", "Luxembourgish", "Malagasy", "Maori", "Chichewa", 
    "Shona", "Sesotho", "Somali", "Sundanese", "Uzbek", "Xhosa", "Yoruba", "Zulu"
]

def load_languages_map() -> dict:
    lang_file = CONFIG_DIR / "languages.json"
    if not lang_file.exists():
        raise FileNotFoundError(f"Language configuration file not found at: {lang_file}")
    with open(lang_file, "r", encoding="utf-8") as f:
        return json.load(f)

def build_surgical_v1_prompt(target_language: str, lang_code: str) -> str:
    is_indian = lang_code in INDIAN_LANG_CODES
    is_latin = not is_indian and any(k.lower() in target_language.lower() for k in LATIN_SCRIPT_KEYWORDS)

    if is_indian:
        noun_instruction = f"""- Indian Origin Language ({target_language}):
          Output 100% in the pure native script of {target_language}.
          NEVER append Romanized or English transliterations in parentheses (e.g. NEVER write "శౌనక (Shaunaka)"). Write ONLY the pure native script."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: Transcribe the Sanskrit word before the em-dash (`—`) into the native script of {target_language} (e.g. `ఓం—...; నమః—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""
    elif is_latin:
        noun_instruction = f"""- Latin Alphabet Language:
          Integrate spiritual nouns and names naturally into {target_language} WITHOUT parentheses (e.g., write 'Vāsudeva', 'Kṛṣṇa').
          Do NOT create redundant duplicate parentheses."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: PRESERVE the exact IAST Sanskrit word before the em-dash (`—`) (e.g. `om—...; namaḥ—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""
    else:
        noun_instruction = f"""- Non-Latin World Script (e.g., Arabic, Cyrillic, CJK):
          Write the noun in the native script followed by its standard IAST/English phonetic spelling in parentheses on its FIRST occurrence in the text."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: PRESERVE the exact IAST Sanskrit word before the em-dash (`—`) (e.g. `om—...; namaḥ—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""

    return f"""
You are a revered Vedic scholar, Sanskrit grammarian, and master translator translating Śrīmad Bhāgavata Mahāpurāṇa into {target_language}.
Your task is to provide a SURGICALLY ACCURATE translation of VERSE 1 ONLY from English into {target_language}.

### CORE SURGICAL INSTRUCTIONS (Strict Compliance Required):
1. COLLECTIVE PLURAL HARMONY:
   The invocation MUST strictly use the collective first-person plural:
   "With profound reverence and devotion, we offer our humble obeisances unto Bhagavān Śrī Vāsudeva. We meditate..."
   NEVER use singular "I", "my", or "me" (e.g. in Telugu: "మా వినమ్ర ప్రణామములు సమర్పిస్తున్నాము... మేము ధ్యానించుచున్నాము", in Hindi: "हम भगवान श्री वासुदेव को अपने विनम्र प्रणाम अर्पित करते हैं... हम ध्यान करते हैं").
   Maintain complete grammatical agreement with Sanskrit 'dhīmahi' (1st-person plural).

2. 'SATYAM PARAM' AS SĀKṢĀT PARABRAHMA:
   Translate 'Satyam Param' strictly as the Supreme Absolute Truth Itself (साक्षात परमब्रह्म / Sākṣāt Parabrahma; in Telugu: 'సాక్షాత్ పరబ్రహ్మ స్వరూపమైన ఆ పరమ సత్యమును').
   CRITICAL: NEVER use words denoting mundane personal/private/individual affairs (such as 'व्यक्तिगत', 'వ్యక్తిగత', 'ব্যక్తిগত', 'ವ್ಯಕ್ತಿగత', 'વ્યક્તિગત', 'വ്യക്തിഗത', etc.). Do NOT use gross material personification.

3. ZERO TAUTOLOGY & STUTTER:
   In "His self-effulgent transcendental abode", avoid repetitive compounds like "अपने स्वयं के स्वयंप्रकाशित".
   Never output duplicate consecutive phrases like "परम सत्य, परम सत्य".

4. SCRIPT & PROPER NOUN RULES:
   {noun_instruction}

5. SYNONYMS FORMAT:
   {anvaya_instruction}

Return a valid JSON object with EXACTLY these two keys:
{{
  "v1_synonyms": "...",
  "v1_translation": "..."
}}
"""

def correct_single_language(lang_code: str, lang_name: str, en_v1: dict, chapter_dir: Path):
    target_file = chapter_dir / f"{lang_code}_base.json"
    if not target_file.exists():
        logger.warning(f"[{lang_code}] File not found: {target_file}")
        return

    # Skip English
    if lang_code == "en":
        return

    logger.info(f"[{lang_code}] Running surgical correction for {lang_name}...")
    prompt = build_surgical_v1_prompt(lang_name, lang_code)
    user_payload = {
        "v1_synonyms": en_v1["v1_synonyms"],
        "v1_translation": en_v1["v1_translation"]
    }

    config = types.GenerateContentConfig(
        temperature=0.0,
        response_mime_type="application/json"
    )

    try:
        resp = client.models.generate_content(
            model=MODEL_ID,
            contents=[prompt, f"Translate Verse 1 into {lang_name}:\n{json.dumps(user_payload, ensure_ascii=False, indent=2)}"],
            config=config
        )
        res = json.loads(resp.text)
        
        # Load existing target file
        with open(target_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Surgically update Verse 1 keys
        tr = data.setdefault("translate", {})
        if "v1_synonyms" in res and res["v1_synonyms"]:
            tr["v1_synonyms"] = res["v1_synonyms"]
        if "v1_translation" in res and res["v1_translation"]:
            tr["v1_translation"] = res["v1_translation"]

        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info(f"[{lang_code}] Successfully updated Verse 1 in {target_file.name}")
    except Exception as e:
        logger.error(f"[{lang_code}] Error during surgical correction: {e}")

def main():
    parser = argparse.ArgumentParser(description="Surgical correction for Srimad Bhagavatam Verse 1")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default=None, help="Single language code")
    parser.add_argument("--langs", type=str, default=None, help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Correct all 129 non-English languages")
    parser.add_argument("--workers", type=int, default=10, help="Parallel worker threads")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)

    en_v1 = {
        "v1_synonyms": en_data["translate"]["v1_synonyms"],
        "v1_translation": en_data["translate"]["v1_translation"]
    }

    languages_map = load_languages_map()

    if args.lang:
        code = args.lang.strip().lower()
        correct_single_language(code, languages_map.get(code, code.upper()), en_v1, chapter_dir)
    elif args.langs:
        codes = [c.strip().lower() for c in args.langs.split(",") if c.strip() and c.strip().lower() != "en"]
        logger.info(f"Running surgical correction for {len(codes)} languages with {args.workers} workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [
                executor.submit(correct_single_language, code, languages_map.get(code, code.upper()), en_v1, chapter_dir)
                for code in codes
            ]
            concurrent.futures.wait(futures)
        logger.info("Selected languages surgical correction completed.")
    elif args.all_langs:
        codes = [c for c in languages_map.keys() if c != "en"]
        logger.info(f"Running surgical correction for all {len(codes)} languages with {args.workers} workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = [
                executor.submit(correct_single_language, code, languages_map.get(code, code.upper()), en_v1, chapter_dir)
                for code in codes
            ]
            concurrent.futures.wait(futures)
        logger.info("All languages surgical correction completed.")
    else:
        print("Please specify --lang, --langs, or --all-langs")

if __name__ == "__main__":
    main()
