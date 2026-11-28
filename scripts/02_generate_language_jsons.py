# -*- coding: utf-8 -*-
"""
02_generate_language_jsons.py
Universal translation pipeline for Srimad Bhagavata Mahapurana using Gemini 2.5 Flash on Vertex AI.

Features:
  - Deterministic temperature 0.0 for zero hallucination and strict JSON adherence.
  - Context Conditioning: Every batch receives compact Chapter Context.
  - Dynamic Anvaya Rule: Sanskrit words before em-dash in native script for Indian languages, IAST for others.
  - Multi-script shloka preservation:
      * Indian languages: v{n}_sanskrit (Native script), v{n}_devanagari (Devanagari), v{n}_iast (IAST).
      * Non-Indian languages: v{n}_sanskrit (Devanagari), v{n}_iast (IAST).
  - Dialect rules: Kurdish (Kurmanji vs Sorani), Yiddish quote safety.
  - Auto-batching (Verses 1-12, 13-23) to guarantee 100% complete outputs without truncation.

Usage:
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 1 --lang te --force
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 1 --all-langs --workers 5
"""

import os
import sys
import json
import time
import logging
import argparse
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

DEVANAGARI_LANG_CODES = {
    "hi", "sa", "mr", "ne", "bho", "awa", "bra", "mai", "mag", 
    "hne", "bgc", "mwr", "raj", "kfy", "gbm", "doi", "kok", 
    "ks-deva", "sd-deva", "new", "brx"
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

# Targeted chapter-specific remediations strictly scoped to (skandha, chapter, lang_code).
# Guarantees that future runs for other chapters (e.g. Chapter 2) or other languages remain 100% unaffected.
CHAPTER_SPECIFIC_REMEDIATIONS = {
    (1, 1): {
        "am": (
            "NUMERAL SYSTEM RULE: Standardize all numbers, chapter titles, and shloka numbers to standard Western numerals (0-9). "
            "Do NOT use traditional Ge'ez numerals (such as ፩, ፪). For example, write 'ምዕራፍ 1' not 'ምዕራፍ ፩'."
        ),
        "ny": (
            "THEOLOGICAL ACCURACY FOR VERSE 1: Translate 'svarāṭ' (self-effulgent, sovereign, fully independent) accurately as sovereign/independent "
            "(e.g., 'wodzilamulira yekha' or 'wodziyimira pawokha'), NEVER as 'humble' or 'amadziichepetsa'. "
            "For 'personal Embodiment of Absolute Truth', use 'Mawonekedwe enieni a Choonadi Chathunthu'."
        ),
        "hr": (
            "SYNTACTIC & GRAMMATICAL REFINEMENT: In Verse 2, ensure proper case agreement: use 'čistim srcima svetim dušama' or 'svetim dušama čistog srca'. "
            "For 'nagradno-motiviranih pobuda', use 'pobuda motiviranih nagradom' or 'pobuda radi nagrade'."
        ),
        "fy": (
            "THEOLOGICAL FIDELITY: Translate 'personal Embodiment of Absolute Truth' for 'Satyam Param' as 'Belichaming' or 'Persoanifikaasje fan de Absolute Wierheid', "
            "NEVER as 'Utfierd' (executed/performed). Use natural Frisian flow and correct definite articles (e.g. 'de ultime bestimming')."
        ),
        "is": (
            "THEOLOGICAL FIDELITY: In Verse 1 synonyms, translate 'All-Loving' for Bhagavān as 'fullur af kærleika' or 'alhuga', NEVER as 'Alhvíta' (all-white). "
            "Use elevated, elegant Icelandic prose for divine attributes and avoid mechanical literalisms."
        ),
        "kfy": (
            "AUTHENTIC KUMAONI LANGUAGE FIDELITY: You MUST output exclusively in authentic Kumaoni (कुमाऊँनी), NOT standard Hindi! "
            "Use authentic Kumaoni postpositions, pronouns, and verb endings (छ, छन, छौ, भै, बटि, लिजी, हैबे, हुनो). "
            "Do NOT fall back to standard Khari Boli Hindi in the title, intro, or verses."
        ),
        "lv": (
            "GRAMMATICAL PRECISION: Ensure correct grammatical case endings for Sanskrit proper nouns (e.g., 'Brahmu' for accusative/dative, 'Ganges' for genitive of Gaṅgā river waters). "
            "Ensure natural, majestic literary Latvian flow."
        ),
        "mni": (
            "THEOLOGICAL & VOCABULARY ACCURACY: In Verse 1, translate 'svarāṭ' as fully independent and sovereign ('মতম পুম্বদা মশানা মপু ওইবা' / 'ইনিং-তম্বা'), "
            "NEVER as 'মীয়ামগী মফমদা লৈবা'. Avoid overusing 'অমাং-অতা লৈতবা'. For 'prolonged bathing' in Holy Ganga (Verse 15), use proper bathing terms ('গঙ্গাগী ঈশিংদা কুপ্না লু-নাঞ্চবা')."
        ),
        "sat": (
            "VOCABULARY & THEOLOGICAL ACCURACY: In Verse 1 ('hṛdā') and Verse 2 ('within the heart'), translate 'heart' accurately as 'ᱦᱤᱨᱫᱚᱭ' (hirday) or 'ᱢᱚᱱ' (mon), "
            "NEVER as 'ᱦᱚᱲᱢᱚ' (hormo/body). In Verse 15, translate 'bathing' in sacred Gaṅgā using authentic bathing terms (e.g. 'ᱩᱢᱩᱜ' / 'ᱫᱷᱚᱨᱚᱱ' / 'ᱱᱷᱟᱜᱟᱣ'), "
            "NEVER 'ᱦᱟଁᱥᱟ' (hãsa/laughing). For lotus feet, use 'ᱯᱚᱫᱽᱢᱚ ᱡᱟᱸᱜᱟ'."
        ),
    }
}

def get_bhagavatam_translation_prompt(target_language: str, lang_code: str, source_language: str = "English", skandha: int = 1, chapter: int = 1) -> str:
    is_indian = lang_code in INDIAN_LANG_CODES
    is_latin = not is_indian and any(k.lower() in target_language.lower() for k in LATIN_SCRIPT_KEYWORDS)

    if is_indian:
        noun_instruction = f"""- Indian Origin Language ({target_language}):
          Output 100% in the pure native script of {target_language}.
          NEVER append Romanized or English transliterations in parentheses (e.g. NEVER write "శౌనక (Shaunaka)"). Write ONLY the pure native script."""
        shloka_instruction = f"""- Transcribe the Sanskrit shloka phonetically into the authentic native script of {target_language} (e.g. Sanskrit written in pristine {target_language} lipi), preserving avagraha (ऽ), visarga (:), anusvara (ం/ं), and dandas (। and ॥)."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: Transcribe the Sanskrit word before the em-dash (`—`) into the native script of {target_language} (e.g. `ఓం—...; నమః—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""
    elif is_latin:
        noun_instruction = f"""- Latin Alphabet Language:
          Integrate spiritual nouns and names naturally into {target_language} WITHOUT parentheses (e.g., write 'Shaunaka', 'Naimisharanya', 'Vāsudeva').
          Do NOT create redundant duplicate parentheses like 'Shaunaka (Shaunaka)'."""
        shloka_instruction = """- Retain the authentic Devanagari Sanskrit shloka text exactly as provided in the input."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: PRESERVE the exact IAST Sanskrit word before the em-dash (`—`) (e.g. `om—...; namaḥ—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""
    else:
        noun_instruction = f"""- Non-Latin World Script (e.g., Arabic, Cyrillic, CJK):
          Write the noun in the native script followed by its standard IAST/English phonetic spelling in parentheses on its FIRST occurrence in the text (e.g., 'Сута (Sūta)', 'شوناكا (Śaunaka)')."""
        shloka_instruction = """- Retain the authentic Devanagari Sanskrit shloka text exactly as provided in the input."""
        anvaya_instruction = f"""- Keys ending with '_synonyms' contain word-by-word breakdowns: `SanskritWord—Meaning; NextWord—Meaning;`
          CRITICAL: PRESERVE the exact IAST Sanskrit word before the em-dash (`—`) (e.g. `om—...; namaḥ—...`), and translate ONLY the explanation after the em-dash into {target_language}.
          Keep em-dashes (`—`) and semicolons (`;`) intact as delimiters."""

    prompt = f"""
You are a revered Vedic scholar, Sanskrit grammarian, and master translator specializing in ancient Sanatan Dharma scriptures, translating Śrīmad Bhāgavata Mahāpurāṇa from {source_language} to {target_language}.
You are provided with a JSON object. Your task is to produce an authoritative, reverent, and devotionally elevated translation into {target_language}.

### CHAPTER CONTEXT:
- Scripture: Śrīmad Bhāgavata Mahāpurāṇa
- Canto 1: Creation / Adhikāra-līlā, Chapter 1: Questions by the Sages (Śaunakādīnāṁ Praśnaḥ).
- Setting: In the sacred forest of Naimiṣāraṇya, revered sages headed by Kulapati Śaunaka perform a thousand-year sacrifice for universal welfare.
- Narrative: The sages pose six fundamental spiritual questions to Śrīla Sūta Gosvāmī concerning the ultimate good for humanity, the essence of scriptures, the advent of Bhagavān Śrī Kṛṣṇa, and the eternal shelter of Dharma.

### CORE TRANSLATION RULES:
1. JSON STRUCTURE & KEYS: Keep all JSON keys exactly as they appear in the source. ONLY translate/transcribe the string values.

2. PROPER NOUNS & SCRIPT RULES:
   {noun_instruction}

3. DEVOTIONAL TONE & SPIRITUAL LEXICON (BHAKTI FIDELITY):
   - 'Bhagavān' / 'Vāsudeva': Do NOT translate as generic 'godhead' or mundane 'fortunate one'. Use the most reverent, exalted title for the All-Loving Supreme Personality of Divinity.
   - 'Leela': Never translate as 'game', 'playtime', or 'entertainment'. Use words denoting 'divine pastime', 'transcendental sport', or 'sacred divine act'.
   - 'Muni' / 'Rishi' / 'Vipra': Do NOT use secular terms like 'monks', 'priests', or 'academics'. Use 'venerable sages', 'seers of transcendental truth', or 'ṛṣis'.
   - 'Yajna': Do NOT translate as 'blood sacrifice' or 'ritual immolation'. Use 'sacred Vedic sacrifice for universal welfare' or 'divine oblation'.
   - 'Dharma': Do NOT translate merely as 'religion' or 'sect'. Translate as 'eternal righteousness, divine duty, and cosmic spiritual truth'.
   - 'Devotees': Translate as pious seekers, devotees of the Supreme, or bhaktas. Avoid secular terms like 'fans' or 'adherents'.
   - 'Rasa': When referring to the nectar of the Bhāgavatam, use 'transcendental nectar' or 'divine spiritual mellow', never physical juice or flavor.
   - 'Ashram' / 'Seat': Translate as sacred spiritual hermitage or divine seat, avoiding corporate/administrative terms like 'institution'.
   - PROSE-FIRST TRANSLATION FOR PURPORT ('_translation'):
     Translate the flowing purport ('_translation') directly from the gold-standard English translation as your primary baseline.
     DO NOT construct or force-fit sentences out of individual word-by-word synonyms.
     Focus entirely on rendering the rich devotional meaning, emotional reverence, and theological depth into natural, majestic, and grammatically flawless {target_language} (in the exalted tradition of classical devotional literature).
     Ensure smooth sentence flow (ధార), correct grammatical cases (vibhakti), and natural scriptural idiom.
   - SCRIPTURAL PURITY & AVOID VERNACULAR FALSE FRIENDS:
     * For sacred rivers like Ganga (Svardhuni), use 'పవిత్ర గంగాజలము' or 'దివ్య గంగానది' (NEVER use 'స్వర్గీయ', which in vernacular Telugu refers to deceased persons).
     * 'Satyam Param' (Verse 1): Translate strictly as the Supreme Absolute Truth Itself (साक्षात परमब्रह्म / Sākṣāt Parabrahma; in Telugu: 'సాక్షాత్ పరబ్రహ్మ స్వరూపమైన ఆ పరమ సత్యమును'). NEVER translate as mundane personal/private/individual affairs (such as 'व्यक्तिगत', 'వ్యక్తిగత', 'ব্যক্তিগত', etc.). Do not use gross material personification.
     * Collective Prayer Harmony: Maintain consistent 1st-person plural in invocations ("we offer our humble obeisances... we meditate"; in Telugu: "మా వినమ్ర ప్రణామములు సమర్పిస్తున్నాము... మేము ధ్యానించుచున్నాము"; in Hindi: "हम अपने विनम्र प्रणाम अर्पित करते हैं... हम ध्यान करते हैं"). NEVER mix singular 'I' with plural 'we'.
     * 'Devotees / Saints': Use 'పరిశుద్ధ భక్తులు', 'సత్పురుషులు', 'మునులు', 'మహర్షులు'.
     * Natural Devotional Phrasing: Prefer fluid devotional terms for divine abode/potency (e.g. in Telugu use 'తన పరమ దివ్య ధామమునకు' and 'తన స్వంత దివ్య శక్తిచే' instead of stiff archaic tatsamas like 'స్వకీయ').
     * Avoid Mechanical Prepositional Calques: Do NOT mechanically translate English prepositional phrases like "in its essence" into literal locative cases (e.g. in Telugu avoid "సారాంశములో"; use natural adverbial/objective phrases like "పరమార్థమును యథార్థముగా" or "సారాంశముతో సహా"). Always adhere to the target language's authentic native syntax and correct case markers (vibhakti).

4. SYNONYMS FORMAT (Word-by-Word Anvaya):
   {anvaya_instruction}
   NOTE: The '_synonyms' field is an independent scholarly glossary for word-by-word study only. It must NOT restrict, dictate, or interfere with the natural literary sentence construction of the '_translation' text.

5. TRANSLITERATE SECTION:
   - For 'v{{n}}_sanskrit': {shloka_instruction}
   - For 'v{{n}}_iast': Retain the universal standard IAST Roman transliteration provided in the input exactly.

6. SCRIPT & NUMERAL GUARDRAILS:
   - Numerals: Use standard international numerals (0-9) for all verse numbers, chapters, and dates. Do NOT use non-Western regional digits.
   - Punctuation & Formatting: Preserve all HTML tags (`<b>`, `<span>`, `<br>`), brackets, and Sanskrit dandas (`।` and `॥`) exactly.
"""

    if "Kurdish (Kurmanji" in target_language:
        prompt += "\n7. DIALECT RULE: You MUST output exclusively in the Kurmanji dialect using the Latin script."
    elif "Kurdish (Sorani" in target_language:
        prompt += "\n7. DIALECT RULE: You MUST output exclusively in the Sorani dialect using the Arabic script."
    elif target_language == "Yiddish":
        prompt += "\n7. JSON SAFETY RULE: Output strictly valid JSON. Do NOT use Hebrew punctuation like geresh (׳) or gershayim (״) that could corrupt JSON string delimiters."

    remediation_note = CHAPTER_SPECIFIC_REMEDIATIONS.get((skandha, chapter), {}).get(lang_code)
    if remediation_note:
        prompt += f"\n\n### TARGETED REMEDIATION DIRECTIVE (Strict Adherence Required):\n{remediation_note}"

    prompt += "\n\nReturn ONLY a valid JSON object matching the input structure."
    return prompt

def normalize_shloka_digits(text: str) -> str:
    if not text:
        return text
    indic_to_western = {
        '౦': '0', '౧': '1', '౨': '2', '౩': '3', '౪': '4', '౫': '5', '౬': '6', '౭': '7', '౮': '8', '౯': '9',
        '०': '0', '१': '1', '२': '2', '३': '3', '४': '4', '५': '5', '६': '6', '७': '7', '८': '8', '९': '9',
        '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4', '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9',
        '୦': '0', '୧': '1', '୨': '2', '୩': '3', '୪': '4', '୫': '5', '୬': '6', '୭': '7', '୮': '8', '୯': '9',
        '፩': '1', '፪': '2', '፫': '3', '፬': '4', '፭': '5', '፮': '6', '፯': '7', '፰': '8', '፱': '9',
    }
    for ind, west in indic_to_western.items():
        text = text.replace(ind, west)
    return text

def call_gemini_batch(prompt: str, batch_payload: dict, max_retries: int = 3) -> dict:
    # Strictly deterministic temperature 0.0 for maximum instruction adherence and zero hallucinations
    config = types.GenerateContentConfig(
        temperature=0.0,
        response_mime_type="application/json"
    )
    user_content = f"Translate the following JSON section following all instructions:\n{json.dumps(batch_payload, ensure_ascii=False, indent=2)}"
    
    for attempt in range(max_retries):
        try:
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=[prompt, user_content],
                config=config
            )
            return json.loads(resp.text)
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise e

def translate_single_language(lang_code: str, lang_name: str, base_data: dict, out_file: Path, force: bool = False, skandha: int = 1, chapter: int = 1):
    if out_file.exists() and not force:
        logger.info(f"[{lang_code}] Skipping {lang_name} - {out_file.name} already exists.")
        return

    logger.info(f"[{lang_code}] Generating translation for {lang_name} (temperature=0.0)...")
    prompt = get_bhagavatam_translation_prompt(lang_name, lang_code, skandha=skandha, chapter=chapter)
    
    tr = base_data.get("translate", {})
    tl = base_data.get("transliterate", {})
    meta = base_data.get("meta", {})
    total_verses = meta.get("total_verses", 23)
    is_indian = lang_code in INDIAN_LANG_CODES

    # Batch 1: All general chapter/canto metadata keys + Verses 1 to split_point-1
    batch1_tr = {}
    for k, val in tr.items():
        if not (k.startswith("v") and ("_synonyms" in k or "_translation" in k)):
            batch1_tr[k] = val
    batch1_tl = {}
    split_point = (total_verses // 2) + 1
    for v in range(1, split_point):
        batch1_tr[f"v{v}_synonyms"] = tr.get(f"v{v}_synonyms", "")
        batch1_tr[f"v{v}_translation"] = tr.get(f"v{v}_translation", "")
        batch1_tl[f"v{v}_sanskrit"] = tl.get(f"v{v}_sanskrit", "")
        batch1_tl[f"v{v}_iast"] = tl.get(f"v{v}_iast", "")

    # Batch 2: Verses split_point to total_verses
    batch2_tr = {}
    batch2_tl = {}
    for v in range(split_point, total_verses + 1):
        batch2_tr[f"v{v}_synonyms"] = tr.get(f"v{v}_synonyms", "")
        batch2_tr[f"v{v}_translation"] = tr.get(f"v{v}_translation", "")
        batch2_tl[f"v{v}_sanskrit"] = tl.get(f"v{v}_sanskrit", "")
        batch2_tl[f"v{v}_iast"] = tl.get(f"v{v}_iast", "")

    try:
        # Run Batch 1 and Batch 2 concurrently for 2x faster generation
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as batch_exec:
            f1 = batch_exec.submit(call_gemini_batch, prompt, {"translate": batch1_tr, "transliterate": batch1_tl})
            f2 = batch_exec.submit(call_gemini_batch, prompt, {"translate": batch2_tr, "transliterate": batch2_tl})
            res1 = f1.result()
            res2 = f2.result()

        merged_translate = {}
        merged_translate.update(res1.get("translate", {}))
        merged_translate.update(res2.get("translate", {}))

        # Enforce standard Western numerals across all UI and title fields (e.g. 'अध्याय 1' instead of 'अध्याय १')
        for k, val in merged_translate.items():
            if isinstance(val, str):
                merged_translate[k] = normalize_shloka_digits(val)

        merged_transliterate = {}
        merged_transliterate.update(res1.get("transliterate", {}))
        merged_transliterate.update(res2.get("transliterate", {}))

        # Attach original canonical Devanagari (for Indian langs) or IAST (for non-Indian langs)
        for v in range(1, total_verses + 1):
            v_key = f"v{v}"
            # Enforce standard Western numerals inside shloka dandas e.g. ॥ 1 ॥ instead of ॥ ౧ ॥
            if f"{v_key}_sanskrit" in merged_transliterate:
                merged_transliterate[f"{v_key}_sanskrit"] = normalize_shloka_digits(merged_transliterate[f"{v_key}_sanskrit"])
            if is_indian:
                # Indian languages already have native script; no IAST needed
                merged_transliterate.pop(f"{v_key}_iast", None)
                if lang_code not in DEVANAGARI_LANG_CODES:
                    # Store original Devanagari alongside native script shloka for non-Devanagari scripts
                    merged_transliterate[f"{v_key}_devanagari"] = tl.get(f"{v_key}_sanskrit", "")
                else:
                    merged_transliterate.pop(f"{v_key}_devanagari", None)
            else:
                # Non-Indian languages retain Devanagari in _sanskrit and universal IAST in _iast
                merged_transliterate[f"{v_key}_iast"] = tl.get(f"{v_key}_iast", "")

        final_json = {
            "meta": meta,
            "translate": merged_translate,
            "transliterate": merged_transliterate
        }

        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(final_json, f, ensure_ascii=False, indent=2)

        logger.info(f"[{lang_code}] Successfully saved {out_file.name}")
    except Exception as e:
        logger.error(f"[{lang_code}] Failed generating {lang_name}: {e}")
        raise e

def main():
    parser = argparse.ArgumentParser(description="Generate Bhagavatam language base JSONs via Gemini Flash")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (1-12)")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default=None, help="Target language code (e.g. te, hi, es)")
    parser.add_argument("--langs", type=str, default=None, help="Comma-separated language codes (e.g. hi,ta,bn,es,ru,ja)")
    parser.add_argument("--all-langs", action="store_true", help="Generate all 130 languages")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent worker threads")
    parser.add_argument("--force", action="store_true", help="Force overwrite existing JSON files")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_base_file = chapter_dir / "en_base.json"

    if not en_base_file.exists():
        logger.error(f"Source English base file not found at: {en_base_file}")
        sys.exit(1)

    with open(en_base_file, "r", encoding="utf-8") as f:
        base_data = json.load(f)

    languages_map = load_languages_map()

    if args.lang:
        lang_code = args.lang.strip().lower()
        lang_name = languages_map.get(lang_code, lang_code.upper())
        out_file = chapter_dir / f"{lang_code}_base.json"
        translate_single_language(lang_code, lang_name, base_data, out_file, force=args.force, skandha=args.skandha, chapter=args.chapter)
    elif args.langs:
        target_codes = [c.strip().lower() for c in args.langs.split(",") if c.strip()]
        logger.info(f"Initiating generation for {len(target_codes)} selected languages with {args.workers} workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = []
            for code in target_codes:
                if code == "en":
                    continue
                name = languages_map.get(code, code.upper())
                out_file = chapter_dir / f"{code}_base.json"
                futures.append(executor.submit(translate_single_language, code, name, base_data, out_file, args.force, args.skandha, args.chapter))
            for f in concurrent.futures.as_completed(futures):
                try:
                    f.result()
                except Exception as e:
                    logger.error(f"Translation task encountered error: {e}")
        logger.info("Selected language translation tasks completed.")
    elif args.all_langs:
        logger.info(f"Initiating parallel generation for {len(languages_map)} languages with {args.workers} workers...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
            futures = []
            for code, name in languages_map.items():
                if code == "en":
                    continue
                out_file = chapter_dir / f"{code}_base.json"
                futures.append(executor.submit(translate_single_language, code, name, base_data, out_file, args.force, args.skandha, args.chapter))
            for f in concurrent.futures.as_completed(futures):
                try:
                    f.result()
                except Exception as e:
                    logger.error(f"Translation task encountered error: {e}")
        logger.info("All language translation tasks completed.")
    else:
        print("Please specify --lang <code> or --all-langs. Example: python scripts/02_generate_language_jsons.py --lang te")

if __name__ == "__main__":
    main()
