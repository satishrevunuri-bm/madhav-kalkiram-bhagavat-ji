# -*- coding: utf-8 -*-
"""
02_generate_language_jsons.py
State-of-the-Art, High-Fidelity Translation Pipeline for Śrīmad Bhāgavata Mahāpurāṇa
using Gemini 2.5 Flash on Vertex AI.

Core Architectural Innovations:
1. Implicit Prefix Caching via system_instruction:
   - Passes static system prompt (~7,800 chars) via types.GenerateContentConfig(system_instruction=...).
   - Token telemetry logged after each call (prompt, cached, candidates, thoughts).
2. Minified JSON Payloads:
   - Uses json.dumps(..., separators=(',', ':')) to eliminate whitespace token overhead.
3. Static UI Label & Canto Title Cache:
   - Reuses 14 static UI/Canto labels from ch01 or config/ui_cache to avoid re-translating them.
4. Non-Indic Anvaya Dictionary Transform:
   - Non-Indic languages receive compact indexed gloss dictionaries without echoing IAST roots.
   - Saves ~3,000 output tokens per language; pristine IAST roots reassembled deterministically in Python.
5. Deterministic Sanskrit Transliteration (Zero LLM Tokens):
   - Transliterate block (v{n}_sanskrit, v{n}_devanagari, v{n}_iast) is 100% deterministically
     constructed in local Python using indic_transliteration without spending any LLM tokens.
6. Zero Copy-Paste Token Overhead:
   - Meta, transliterate, and colophon blocks assembled locally in Python.
7. Dynamic Balanced 2-Batch Division:
   - Divides chapter verses into two balanced batches to prevent output token cutoff.
8. Optional Vertex AI Batch API Mode (--batch-api):
   - Supports asynchronous batch jobs with 50% discount while keeping ThreadPoolExecutor default.

Usage:
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 2 --lang te --force
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 2 --langs te,hi,es,ar,ru --workers 5
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 2 --all-langs --workers 8
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 2 --all-langs --batch-api
"""

import os
import sys
import re
import json
import time
import math
import logging
import argparse
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate
except ImportError:
    sanscript = None
    transliterate = None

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

# Mapping of language codes to indic_transliteration schemes
INDIC_SCHEME_MAP = {
    "te": sanscript.TELUGU if sanscript else "telugu",
    "ta": sanscript.TAMIL if sanscript else "tamil",
    "kn": sanscript.KANNADA if sanscript else "kannada",
    "ml": sanscript.MALAYALAM if sanscript else "malayalam",
    "bn": sanscript.BENGALI if sanscript else "bengali",
    "as": sanscript.BENGALI if sanscript else "bengali",
    "or": sanscript.ORIYA if sanscript else "oriya",
    "gu": sanscript.GUJARATI if sanscript else "gujarati",
    "pa": sanscript.GURMUKHI if sanscript else "gurmukhi",
    "tcy": sanscript.KANNADA if sanscript else "kannada",
}

DEVANAGARI_LANG_CODES = {
    "hi", "sa", "mr", "ne", "bho", "awa", "bra", "mai", "mag", 
    "hne", "bgc", "mwr", "raj", "kfy", "gbm", "doi", "kok", 
    "ks-deva", "sd-deva", "new", "brx"
}

# 1. 38 Indian & Subcontinental Languages (Strict Native Script Purity, ZERO Latin IAST)
INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

# 2. 25 Non-Indian, Non-Latin World Languages (Native Phonetics + Parenthetical Roman IAST)
NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "sr", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am"
}

# 3. Languages Requiring Enhanced Thinking Budget (10,000 tokens):
#    - Complex scripts, right-to-left morphology (Semitic, Perso-Arabic)
#    - Dense ideographic, unspaced tonal scripts & honorific-heavy registers (CJK, SE Asian)
#    - Complex morphological systems (14-18+ cases, polypersonal, agglutinative, isolates)
#    - Low-resource / dialectal / minority Indic, Himalayan, African, and indigenous languages
COMPLEX_AND_LOW_RESOURCE_LANGS = {
    # Semitic, Perso-Arabic & Right-to-Left
    "ar", "he", "fa", "ur", "ps", "ckb", "yi",

    # CJK & Southeast Asian
    "zh", "ja", "ko", "th", "my", "lo", "bo",

    # Complex Agglutinative, Poly-inflected & Isolates
    "fi", "hu", "et", "tr", "ka", "hy", "eu",

    # Low-Resource / Dialectal / Minority Indic & Himalayan
    "bho", "mai", "awa", "bra", "mag", "hne", "bgc", "raj", "mwr", 
    "kfy", "gbm", "doi", "kok", "tcy", "brx", "new", "sat", "mni",
    "ks", "ks-deva", "sd", "sd-deva",

    # Low-Resource African, Austronesian & Indigenous
    "am", "so", "ha", "ig", "yo", "zu", "xh", "st", "sn", "ny", 
    "mg", "ceb", "sm", "haw", "mi", "hmn", "lus", "ht"
}

def resolve_thinking_budget(lang_code: str, base_budget: int = 6000, high_budget: int = 10000) -> int:
    """
    Dynamically returns the calibrated thinking budget for a given language.
    If base_budget is disabled (0) or unrestricted (-1), preserves user choice.
    Otherwise, applies high_budget to complex and low-resource languages.
    """
    if base_budget in (0, -1):
        return base_budget
    if lang_code in COMPLEX_AND_LOW_RESOURCE_LANGS:
        return high_budget
    return base_budget

# Static UI keys that do not change from chapter to chapter
STATIC_UI_KEYS = [
    "view_mode_label", "mode_all_btn", "mode_shloka_btn", "mode_meaning_btn",
    "verses_label", "shloka_prefix", "synonyms_label", "translation_label",
    "prev_chapter_btn", "next_chapter_btn", "contents_btn", "back_to_top_btn"
]

def load_languages_map() -> dict:
    lang_file = CONFIG_DIR / "languages.json"
    with open(lang_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def load_remediations_map() -> dict:
    remed_file = CONFIG_DIR / "language_remediations.json"
    if not remed_file.exists():
        return {}
    with open(remed_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    flat_map = {}
    for group_key in ["indian_languages", "non_indian_non_latin_languages", "latin_languages"]:
        if group_key in data and isinstance(data[group_key], dict):
            for k, v in data[group_key].items():
                flat_map[k] = "\n".join(v) if isinstance(v, list) else v

    if not flat_map:
        for k, v in data.items():
            flat_map[k] = "\n".join(v) if isinstance(v, list) else v

    return flat_map

def load_common_rules() -> dict:
    rules_file = CONFIG_DIR / "language_common_rules.json"
    if not rules_file.exists():
        return {}
    with open(rules_file, "r", encoding="utf-8") as f:
        return json.load(f)

def get_cached_ui_translations(skandha: int, chapter: int, lang_code: str) -> dict:
    """
    Retrieves static UI labels and Canto title/badge from ch01 or config/ui_cache/{lang_code}.json.
    """
    ui_cache = {}
    keys_to_fetch = list(STATIC_UI_KEYS)
    if chapter > 1:
        keys_to_fetch.extend(["canto_badge", "canto_title"])

    # 1. Try reading from ch01 base JSON
    ch1_file = JSONS_ROOT / f"sk{skandha}" / "ch01" / f"{lang_code}_base.json"
    if ch1_file.exists():
        try:
            with open(ch1_file, "r", encoding="utf-8") as f:
                ch1_data = json.load(f)
            ch1_tr = ch1_data.get("translate", {})
            for k in keys_to_fetch:
                if k in ch1_tr and ch1_tr[k]:
                    ui_cache[k] = ch1_tr[k]
        except Exception as e:
            logger.debug(f"[{lang_code}] Error reading ch01 UI cache: {e}")

    # 2. Fallback to config/ui_cache/{lang_code}.json
    if len(ui_cache) < len(keys_to_fetch):
        cache_file = CONFIG_DIR / "ui_cache" / f"{lang_code}.json"
        if cache_file.exists():
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cached_data = json.load(f)
                for k in keys_to_fetch:
                    if k not in ui_cache and k in cached_data and cached_data[k]:
                        ui_cache[k] = cached_data[k]
            except Exception as e:
                logger.debug(f"[{lang_code}] Error reading disk UI cache: {e}")

    return ui_cache

def persist_ui_translations(lang_code: str, translated_dict: dict):
    """
    Saves UI labels to config/ui_cache/{lang_code}.json for future chapter reuse.
    """
    cache_dir = CONFIG_DIR / "ui_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{lang_code}.json"

    to_save = {}
    for k in STATIC_UI_KEYS + ["canto_badge", "canto_title"]:
        if k in translated_dict and translated_dict[k]:
            to_save[k] = translated_dict[k]
    
    if to_save:
        try:
            existing = {}
            if cache_file.exists():
                with open(cache_file, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            existing.update(to_save)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(existing, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.debug(f"[{lang_code}] Failed to persist UI cache: {e}")

def extract_non_indic_synonyms_payload(en_synonyms_str: str) -> tuple[dict, list[str], bool]:
    """
    Parses 'iast_root—en_gloss; ...' into a compact indexed dictionary of glosses
    and a list of canonical IAST roots.
    """
    cleaned = en_synonyms_str.strip()
    has_period = cleaned.endswith(".")
    if has_period:
        cleaned = cleaned[:-1].strip()

    items = [x.strip() for x in cleaned.split(";") if x.strip()]
    gloss_dict = {}
    iast_roots = []

    for idx, item in enumerate(items):
        if "—" in item:
            parts = item.split("—", 1)
            iast_roots.append(parts[0].strip())
            gloss_dict[str(idx)] = parts[1].strip()
        else:
            iast_roots.append("")
            gloss_dict[str(idx)] = item.strip()

    return gloss_dict, iast_roots, has_period

def reassemble_non_indic_synonyms(translated_obj, iast_roots: list[str], has_period: bool, original_en_str: str) -> str:
    """
    Deterministically reassembles 'iast_root—translated_gloss; ...' using pristine IAST roots.
    """
    if isinstance(translated_obj, str):
        return translated_obj

    if not isinstance(translated_obj, dict):
        return original_en_str

    items = []
    for idx, root in enumerate(iast_roots):
        val = translated_obj.get(str(idx), translated_obj.get(idx, ""))
        if not val and idx < len(iast_roots):
            val = ""
        if root:
            items.append(f"{root}—{val}")
        else:
            items.append(str(val))

    reassembled = "; ".join(items)
    if has_period and not reassembled.endswith("."):
        reassembled += "."
    return reassembled

def build_deterministic_transliterate_block(en_data: dict, lang_code: str, total_verses: int) -> dict:
    """
    Constructs the entire `transliterate` dictionary 100% deterministically in Python.
    Zero LLM tokens spent. Guaranteed 100% Sanskrit fidelity.
    """
    en_tl = en_data.get("transliterate", {})
    tl_block = {}

    for i in range(1, total_verses + 1):
        devanagari_verse = en_tl.get(f"v{i}_sanskrit") or en_tl.get(f"v{i}_devanagari", "")
        iast_verse = en_tl.get(f"v{i}_iast", "")

        # 1. Native Indic Script Transliteration
        if lang_code in INDIC_SCHEME_MAP and sanscript is not None:
            scheme = INDIC_SCHEME_MAP[lang_code]
            native_verse = transliterate(devanagari_verse, sanscript.DEVANAGARI, scheme)
            tl_block[f"v{i}_sanskrit"] = native_verse
            tl_block[f"v{i}_devanagari"] = devanagari_verse
            if lang_code not in INDIAN_SUBCONTINENTAL_CODES:
                tl_block[f"v{i}_iast"] = iast_verse

        # 2. Devanagari Indic Script Languages
        elif lang_code in DEVANAGARI_LANG_CODES:
            tl_block[f"v{i}_sanskrit"] = devanagari_verse
            if lang_code not in INDIAN_SUBCONTINENTAL_CODES:
                tl_block[f"v{i}_iast"] = iast_verse

        # 3. All Other Languages (Latin, Cyrillic, Arabic, African, Asian, etc.)
        else:
            tl_block[f"v{i}_sanskrit"] = devanagari_verse
            tl_block[f"v{i}_iast"] = iast_verse

    return tl_block

def get_translation_system_prompt(skandha: int, chapter: int, en_data: dict, common_rules: dict) -> str:
    # 1. Clean Chapter Context & Overview
    en_tr = en_data.get("translate", {})
    canto_title = en_tr.get("canto_title", f"Canto {skandha}")
    chapter_title = en_tr.get("chapter_title", f"Chapter {chapter}")
    chapter_intro = en_tr.get("chapter_intro", "")

    # 2. Politeness & Formatting Rules (from common_rules)
    politeness_text = "\n".join(common_rules.get("politeness_honorifics_and_register", []))
    formatting_text = "\n".join(common_rules.get("formatting_and_structural_rules", []))

    system_prompt = f"""You are a revered Śrīmad Bhāgavata Mahāpurāṇa preacher (Pravacana-kāra / Kathā-vācaka) deeply versed in Sanskrit, English, and sacred languages.
You know Canto {skandha} and Chapter {chapter} inside and out.
Your sacred duty is to deliver the sublime, devotionally elevated, and deeply moving message of Śrīmad Bhāgavata Mahāpurāṇa into natural, flowing, and majestic prose in the requested target language (Pravacana-śailī / sacred discourse).
Do NOT mechanically or literally translate English sentence structures word-for-word with awkward conjunctions or stacked accusatives. Instead, express the full spiritual vision and profound devotional realization of each verse in graceful, authentic, and reverential prose, faithful to the traditional commentary of the Vaiṣṇava ācāryas.

### CHAPTER CONTEXT:
- Scripture: Śrīmad Bhāgavata Mahāpurāṇa
- Canto {skandha}: {canto_title}
- Chapter {chapter}: {chapter_title}
- Core Spiritual Theme: {chapter_intro}

### {politeness_text}

### {formatting_text}
"""
    return system_prompt

def build_cached_system_and_user_prompts(system_prompt: str, batch_payload: dict, target_language: str, lang_code: str) -> tuple[str, str]:
    """
    Moves the invariant English chapter JSON into system_instruction (>1,024 tokens)
    so Vertex AI implicit prefix caching hits across all languages, keeping only the
    target language directive (and any uncached UI keys) in the user prompt.
    """
    ui_key_set = set(STATIC_UI_KEYS + ["canto_badge", "canto_title"])
    static_payload = {k: v for k, v in batch_payload.items() if k not in ui_key_set}
    extra_ui_payload = {k: v for k, v in batch_payload.items() if k in ui_key_set}

    full_system_prompt = (
        f"{system_prompt}\n"
        f"### SOURCE CHAPTER JSON TO TRANSLATE:\n"
        f"{json.dumps(static_payload, ensure_ascii=False, separators=(',', ':'))}\n"
    )

    extra_block = ""
    if extra_ui_payload:
        extra_block = (
            f"\nADDITIONAL UI KEYS TO TRANSLATE AND INCLUDE IN THE SAME JSON OBJECT:\n"
            f"{json.dumps(extra_ui_payload, ensure_ascii=False, separators=(',', ':'))}\n"
        )

    script_clarifications = {
        "ks": "Kashmiri (STRICTLY in Perso-Arabic / Nasta'līq Kashmiri script — DO NOT use Devanagari; Devanagari is handled separately by 'ks-deva')",
        "sd": "Sindhi (STRICTLY in Perso-Arabic Sindhi script — DO NOT use Devanagari; Devanagari is handled separately by 'sd-deva')",
    }
    display_target = script_clarifications.get(lang_code, target_language)

    user_prompt = (
        f"Translate every key from SOURCE CHAPTER JSON TO TRANSLATE in the system instructions"
        f"{' along with the additional UI keys below' if extra_ui_payload else ''} "
        f"into the requested target language, returning a single valid JSON object with the exact same keys."
        f"{extra_block}\n"
        f"### TARGET LANGUAGE DIRECTIVE:\n"
        f"- Target Language: {display_target} (Language Code: '{lang_code}')\n"
        f"- Render all requested translation keys with complete devotional majesty, natural grammatical flow, and zero literal translation artifacts.\n"
    )
    return full_system_prompt, user_prompt

def translate_batch(batch_payload: dict, system_prompt: str, part_label: str, target_language: str, lang_code: str, thinking_budget: int = 10000, max_output_tokens: int = 28000) -> dict:
    logger.info(f"Translating {part_label} to {target_language} with Gemini 2.5 Flash (thinking_budget={thinking_budget}, max_output_tokens={max_output_tokens})...")
    full_system_prompt, user_prompt = build_cached_system_and_user_prompts(system_prompt, batch_payload, target_language, lang_code)

    gen_config = {
        "system_instruction": full_system_prompt,
        "temperature": 0.0,
        "response_mime_type": "application/json",
        "max_output_tokens": max_output_tokens
    }
    if thinking_budget is not None and thinking_budget >= 0:
        gen_config["thinking_config"] = types.ThinkingConfig(thinking_budget=thinking_budget)

    config = types.GenerateContentConfig(**gen_config)

    for attempt in range(5):
        try:
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=user_prompt,
                config=config
            )
            usage = getattr(resp, "usage_metadata", None)
            if usage:
                prompt_toks = getattr(usage, "prompt_token_count", 0) or 0
                cached_toks = getattr(usage, "cached_content_token_count", 0) or 0
                cand_toks = getattr(usage, "candidates_token_count", 0) or 0
                thought_toks = getattr(usage, "thoughts_token_count", 0) or 0
                cache_pct = (cached_toks / prompt_toks * 100) if prompt_toks > 0 else 0.0
                logger.info(
                    f"[{part_label}] Tokens: prompt={prompt_toks} (cached={cached_toks}, {cache_pct:.1f}%), "
                    f"candidates={cand_toks}, thoughts={thought_toks}"
                )
            data = json.loads(resp.text)
            logger.info(f"{part_label} translated successfully!")
            return data
        except Exception as e:
            wait_sec = min(30, 3 * (2 ** attempt))
            logger.warning(f"Attempt {attempt + 1}/5 failed for {part_label}: {e} (retrying in {wait_sec}s)")
            time.sleep(wait_sec)

    raise RuntimeError(f"Failed to translate {part_label} after 5 attempts.")

def generate_language_chapter(lang_code: str, lang_name: str, skandha: int, chapter: int, en_data: dict, remediations_map: dict, common_rules: dict, force: bool = False, thinking_budget: int = 10000, skip_synonyms: bool = False, high_thinking_budget: int = 10000, max_output_tokens: int = 28000) -> bool:
    ch_str = f"ch{chapter:02d}"
    out_dir = JSONS_ROOT / f"sk{skandha}" / ch_str
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{lang_code}_base.json"

    if out_file.exists() and not force:
        logger.info(f"[{lang_code}] Already exists at {out_file.name}. Skipping (use --force to overwrite).")
        return True

    actual_budget = resolve_thinking_budget(lang_code, thinking_budget, high_thinking_budget)
    tier_label = "Complex/Low-Resource" if lang_code in COMPLEX_AND_LOW_RESOURCE_LANGS else "Standard"
    logger.info(f"[{lang_code}] Starting generation for {lang_name} (Skandha {skandha}, Chapter {chapter}, thinking_budget={actual_budget} [{tier_label}], skip_synonyms={skip_synonyms})...")

    en_meta = en_data.get("meta", {})
    en_tr = en_data.get("translate", {})
    total_verses = en_meta.get("total_verses", 23)

    is_indic = lang_code in INDIC_SCHEME_MAP or lang_code in DEVANAGARI_LANG_CODES

    # 1. Deterministic Sanskrit Transliteration Block (Zero LLM Tokens)
    tl_block = build_deterministic_transliterate_block(en_data, lang_code, total_verses)

    # 2. Fetch Cached Static UI Translations & Canto Titles
    ui_cache = get_cached_ui_translations(skandha, chapter, lang_code)

    # 3. Divide `translate` payload into batches (single batch if skip_synonyms & total_verses <= 45)
    single_batch = skip_synonyms and total_verses <= 45
    mid_verse = total_verses if single_batch else math.ceil(total_verses / 2)

    all_batch1_keys = [
        "canto_badge", "chapter_badge", "canto_title", "chapter_title",
        "chapter_overview_label", "chapter_intro", "view_mode_label",
        "mode_all_btn", "mode_shloka_btn", "mode_meaning_btn",
        "verses_label", "shloka_prefix", "synonyms_label", "translation_label",
        "prev_chapter_btn", "next_chapter_btn", "contents_btn", "back_to_top_btn"
    ]
    # Filter out keys already resolved from UI cache
    batch1_keys = [k for k in all_batch1_keys if k not in ui_cache]

    for i in range(1, mid_verse + 1):
        if not skip_synonyms and f"v{i}_synonyms" in en_tr:
            batch1_keys.append(f"v{i}_synonyms")
        if f"v{i}_translation" in en_tr:
            batch1_keys.append(f"v{i}_translation")

    if single_batch and "colophon_translation" in en_tr:
        batch1_keys.append("colophon_translation")

    batch1_synonyms_meta = {}
    batch1_payload = {}

    for k in batch1_keys:
        if k not in en_tr:
            continue
        val = en_tr[k]
        if k.endswith("_synonyms") and not is_indic:
            gloss_dict, roots, has_period = extract_non_indic_synonyms_payload(val)
            batch1_synonyms_meta[k] = (roots, has_period, val)
            batch1_payload[k] = gloss_dict
        else:
            batch1_payload[k] = val

    batch2_keys = []
    batch2_synonyms_meta = {}
    batch2_payload = {}

    if not single_batch:
        for i in range(mid_verse + 1, total_verses + 1):
            if not skip_synonyms and f"v{i}_synonyms" in en_tr:
                batch2_keys.append(f"v{i}_synonyms")
            if f"v{i}_translation" in en_tr:
                batch2_keys.append(f"v{i}_translation")
        if "colophon_translation" in en_tr:
            batch2_keys.append("colophon_translation")

        for k in batch2_keys:
            if k not in en_tr:
                continue
            val = en_tr[k]
            if k.endswith("_synonyms") and not is_indic:
                gloss_dict, roots, has_period = extract_non_indic_synonyms_payload(val)
                batch2_synonyms_meta[k] = (roots, has_period, val)
                batch2_payload[k] = gloss_dict
            else:
                batch2_payload[k] = val

    # 4. Assemble System Prompt (100% static across all languages for maximum cache hits)
    system_prompt = get_translation_system_prompt(skandha, chapter, en_data, common_rules)

    try:
        part1_label = f"[{lang_code}] Complete Chapter (Verses 1-{total_verses})" if single_batch else f"[{lang_code}] Part 1 (Verses 1-{mid_verse})"
        tr_part1 = translate_batch(batch1_payload, system_prompt, part1_label, target_language=lang_name, lang_code=lang_code, thinking_budget=actual_budget, max_output_tokens=max_output_tokens)
        if "synonyms_reference" in tr_part1:
            tr_part1.pop("synonyms_reference", None)

        tr_part2 = {}
        if not single_batch:
            tr_part2 = translate_batch(batch2_payload, system_prompt, f"[{lang_code}] Part 2 (Verses {mid_verse+1}-{total_verses})", target_language=lang_name, lang_code=lang_code, thinking_budget=actual_budget, max_output_tokens=max_output_tokens)

        # 5. Deterministically Reassemble Non-Indic Synonyms
        if not is_indic and not skip_synonyms:
            for k, (roots, has_period, orig_str) in batch1_synonyms_meta.items():
                if k in tr_part1:
                    tr_part1[k] = reassemble_non_indic_synonyms(tr_part1[k], roots, has_period, orig_str)
            for k, (roots, has_period, orig_str) in batch2_synonyms_meta.items():
                if k in tr_part2:
                    tr_part2[k] = reassemble_non_indic_synonyms(tr_part2[k], roots, has_period, orig_str)

        # 6. Merge translated parts and static UI translations
        final_tr = dict(ui_cache)
        final_tr.update(tr_part1)
        if tr_part2:
            final_tr.update(tr_part2)

        # Ensure colophon_sanskrit is copied verbatim from en_base
        if "colophon_sanskrit" in en_tr:
            final_tr["colophon_sanskrit"] = en_tr["colophon_sanskrit"]

        # Deterministic Chapter Badge Fallback Check:
        # If target language is not English and "Chapter " leaked into chapter_badge
        if lang_code != "en":
            cb = final_tr.get("chapter_badge", "")
            if cb.startswith("Chapter ") or "Chapter " in cb or cb == en_tr.get("chapter_badge", ""):
                ch1_file = JSONS_ROOT / f"sk{skandha}" / "ch01" / f"{lang_code}_base.json"
                if ch1_file.exists():
                    try:
                        with open(ch1_file, "r", encoding="utf-8") as f:
                            ch1_d = json.load(f)
                        ch1_cb = ch1_d.get("translate", {}).get("chapter_badge", "")
                        if ch1_cb:
                            m = re.match(r"^(.*?)\b1\b(.*?)(\b23\b)(.*?)$", ch1_cb)
                            if m:
                                reconstructed_cb = f"{m.group(1)}{chapter}{m.group(2)}{total_verses}{m.group(4)}"
                            else:
                                reconstructed_cb = ch1_cb.replace("23", str(total_verses)).replace("1", str(chapter))
                            final_tr["chapter_badge"] = reconstructed_cb
                            logger.info(f"[{lang_code}] Reconstructed chapter_badge from ch1: '{reconstructed_cb}'")
                    except Exception as err:
                        logger.warning(f"[{lang_code}] Could not reconstruct chapter_badge: {err}")

        # Persist UI translations if this is chapter 1 or newly resolved
        if chapter == 1:
            persist_ui_translations(lang_code, final_tr)

        # 7. Deterministic Meta
        final_meta = dict(en_meta)

        # 8. Assemble complete JSON
        final_data = {
            "meta": final_meta,
            "translate": final_tr,
            "transliterate": tl_block
        }

        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(final_data, f, ensure_ascii=False, indent=2)
            f.write("\n")

        logger.info(f"[{lang_code}] Successfully generated and saved to {out_file.name}")
        return True
    except Exception as e:
        logger.error(f"[{lang_code}] Generation failed: {e}")
        return False

def generate_batch_api_file(langs_to_process: list, skandha: int, chapter: int, en_data: dict, remediations_map: dict, common_rules: dict, gcs_bucket: str = "", thinking_budget: int = 10000, skip_synonyms: bool = False, high_thinking_budget: int = 10000, max_output_tokens: int = 28000):
    """
    Builds the JSONL file required for Vertex AI Batch Prediction and optionally submits the job.
    """
    batch_jsonl_file = PROJECT_ROOT / f"batch_requests_sk{skandha}_ch{chapter:02d}.jsonl"
    logger.info(f"Building Vertex AI Batch Prediction requests (skip_synonyms={skip_synonyms}) to: {batch_jsonl_file}...")

    en_meta = en_data.get("meta", {})
    en_tr = en_data.get("translate", {})
    total_verses = en_meta.get("total_verses", 23)
    single_batch = skip_synonyms and total_verses <= 45
    mid_verse = total_verses if single_batch else math.ceil(total_verses / 2)

    all_batch1_keys = [
        "canto_badge", "chapter_badge", "canto_title", "chapter_title",
        "chapter_overview_label", "chapter_intro", "view_mode_label",
        "mode_all_btn", "mode_shloka_btn", "mode_meaning_btn",
        "verses_label", "shloka_prefix", "synonyms_label", "translation_label",
        "prev_chapter_btn", "next_chapter_btn", "contents_btn", "back_to_top_btn"
    ]

    total_requests = 0
    with open(batch_jsonl_file, "w", encoding="utf-8") as out_f:
        for lang_code, lang_name in langs_to_process:
            is_indic = lang_code in INDIC_SCHEME_MAP or lang_code in DEVANAGARI_LANG_CODES
            ui_cache = get_cached_ui_translations(skandha, chapter, lang_code)
            batch1_keys = [k for k in all_batch1_keys if k not in ui_cache]

            for i in range(1, mid_verse + 1):
                if not skip_synonyms and f"v{i}_synonyms" in en_tr:
                    batch1_keys.append(f"v{i}_synonyms")
                if f"v{i}_translation" in en_tr:
                    batch1_keys.append(f"v{i}_translation")

            if single_batch and "colophon_translation" in en_tr:
                batch1_keys.append("colophon_translation")

            batch1_payload = {}
            for k in batch1_keys:
                if k not in en_tr:
                    continue
                val = en_tr[k]
                if k.endswith("_synonyms") and not is_indic:
                    gloss_dict, _, _ = extract_non_indic_synonyms_payload(val)
                    batch1_payload[k] = gloss_dict
                else:
                    batch1_payload[k] = val

            batch2_keys = []
            batch2_payload = {}
            if not single_batch:
                for i in range(mid_verse + 1, total_verses + 1):
                    if not skip_synonyms and f"v{i}_synonyms" in en_tr:
                        batch2_keys.append(f"v{i}_synonyms")
                    if f"v{i}_translation" in en_tr:
                        batch2_keys.append(f"v{i}_translation")
                if "colophon_translation" in en_tr:
                    batch2_keys.append("colophon_translation")

                for k in batch2_keys:
                    if k not in en_tr:
                        continue
                    val = en_tr[k]
                    if k.endswith("_synonyms") and not is_indic:
                        gloss_dict, _, _ = extract_non_indic_synonyms_payload(val)
                        batch2_payload[k] = gloss_dict
                    else:
                        batch2_payload[k] = val

            system_prompt = get_translation_system_prompt(skandha, chapter, en_data, common_rules)

            lang_budget = resolve_thinking_budget(lang_code, thinking_budget, high_thinking_budget)
            parts_to_emit = [(1, batch1_payload)] if single_batch else [(1, batch1_payload), (2, batch2_payload)]
            for part_idx, payload in parts_to_emit:
                full_system_prompt, user_prompt = build_cached_system_and_user_prompts(system_prompt, payload, lang_name, lang_code)
                req = {
                    "custom_id": f"{lang_code}_part{part_idx}",
                    "request": {
                        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                        "system_instruction": {"parts": [{"text": full_system_prompt}]},
                        "generation_config": {
                            "temperature": 0.0,
                            "response_mime_type": "application/json",
                            "max_output_tokens": max_output_tokens,
                            **({"thinking_config": {"thinking_budget": lang_budget}} if lang_budget is not None and lang_budget >= 0 else {})
                        }
                    }
                }
                out_f.write(json.dumps(req, ensure_ascii=False) + "\n")
                total_requests += 1

    logger.info(f"Successfully generated {total_requests} batch requests in: {batch_jsonl_file}")

    if gcs_bucket:
        try:
            gcs_src = f"{gcs_bucket.rstrip('/')}/batch_requests_sk{skandha}_ch{chapter:02d}.jsonl"
            gcs_dest = f"{gcs_bucket.rstrip('/')}/batch_output_sk{skandha}_ch{chapter:02d}/"
            logger.info(f"Submitting Batch Prediction Job via Vertex AI (src={gcs_src}, dest={gcs_dest})...")
            job = client.batches.create(
                model=MODEL_ID,
                src=gcs_src,
                config=types.CreateBatchJobConfig(
                    dest=gcs_dest,
                    display_name=f"sb_sk{skandha}_ch{chapter:02d}_translation"
                )
            )
            logger.info(f"Batch prediction job created successfully! Job ID: {job.name}, State: {job.state}")
        except Exception as e:
            logger.error(f"Failed to submit batch job to Vertex AI: {e}")
            logger.info("Batch JSONL file is available locally for manual upload or retry.")

def process_batch_results(batch_results_path: Path, skandha: int, chapter: int, en_data: dict, force: bool = False):
    """
    Parses Vertex AI Batch Prediction output JSONL file(s) and reconstructs individual
    {lang_code}_base.json files with deterministic transliteration and UI cache.
    """
    logger.info(f"Processing Batch Prediction results from: {batch_results_path}...")
    if not batch_results_path.exists():
        logger.error(f"Batch results file/dir not found: {batch_results_path}")
        return

    en_meta = en_data.get("meta", {})
    en_tr = en_data.get("translate", {})
    total_verses = en_meta.get("total_verses", 23)
    out_dir = JSONS_ROOT / f"sk{skandha}" / f"ch{chapter:02d}"
    out_dir.mkdir(parents=True, exist_ok=True)

    files_to_read = []
    if batch_results_path.is_dir():
        files_to_read = list(batch_results_path.glob("*.jsonl"))
    else:
        files_to_read = [batch_results_path]

    lang_results = {}
    for fpath in files_to_read:
        with open(fpath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    custom_id = item.get("custom_id", "")
                    if not custom_id:
                        continue
                    lang_code = custom_id.split("_")[0]
                    resp = item.get("response", {})
                    candidates = resp.get("candidates", [])
                    if not candidates:
                        logger.warning(f"No candidates found for {custom_id}")
                        continue
                    text_content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    if not text_content:
                        continue
                    cleaned_text = text_content.strip()
                    if cleaned_text.startswith("```json"):
                        cleaned_text = cleaned_text[7:]
                    if cleaned_text.startswith("```"):
                        cleaned_text = cleaned_text[3:]
                    if cleaned_text.endswith("```"):
                        cleaned_text = cleaned_text[:-3]
                    parsed_json = json.loads(cleaned_text.strip())
                    parsed_json.pop("synonyms_reference", None)

                    if lang_code not in lang_results:
                        lang_results[lang_code] = {}
                    lang_results[lang_code].update(parsed_json)
                except Exception as e:
                    logger.warning(f"Error parsing line in {fpath.name}: {e}")

    success_count = 0
    for lang_code, tr_dict in lang_results.items():
        try:
            out_file = out_dir / f"{lang_code}_base.json"
            if out_file.exists() and not force:
                logger.info(f"[{lang_code}] Already exists at {out_file.name}. Skipping (use --force to overwrite).")
                continue

            ui_cache = get_cached_ui_translations(skandha, chapter, lang_code)
            final_tr = dict(ui_cache)
            final_tr.update(tr_dict)

            if "colophon_sanskrit" in en_tr:
                final_tr["colophon_sanskrit"] = en_tr["colophon_sanskrit"]

            # Deterministic Chapter Badge Fallback Check
            if lang_code != "en":
                cb = final_tr.get("chapter_badge", "")
                if cb.startswith("Chapter ") or "Chapter " in cb or cb == en_tr.get("chapter_badge", ""):
                    ch1_file = JSONS_ROOT / f"sk{skandha}" / "ch01" / f"{lang_code}_base.json"
                    if ch1_file.exists():
                        try:
                            with open(ch1_file, "r", encoding="utf-8") as f:
                                ch1_d = json.load(f)
                            ch1_cb = ch1_d.get("translate", {}).get("chapter_badge", "")
                            if ch1_cb:
                                m = re.match(r"^(.*?)\b1\b(.*?)(\b23\b)(.*?)$", ch1_cb)
                                if m:
                                    final_tr["chapter_badge"] = f"{m.group(1)}{chapter}{m.group(2)}{total_verses}{m.group(4)}"
                                else:
                                    final_tr["chapter_badge"] = ch1_cb.replace("23", str(total_verses)).replace("1", str(chapter))
                        except Exception as err:
                            logger.warning(f"[{lang_code}] Could not reconstruct chapter_badge: {err}")

            tl_block = build_deterministic_transliterate_block(en_data, lang_code, total_verses)
            final_meta = dict(en_meta)

            final_data = {
                "meta": final_meta,
                "translate": final_tr,
                "transliterate": tl_block
            }

            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(final_data, f, ensure_ascii=False, indent=2)
                f.write("\n")

            logger.info(f"[{lang_code}] Successfully assembled and saved to {out_file.name}")
            success_count += 1
        except Exception as e:
            logger.error(f"[{lang_code}] Failed to assemble: {e}")

    logger.info(f"Batch processing complete: {success_count}/{len(lang_results)} languages successfully saved!")

def main():
    parser = argparse.ArgumentParser(description="Generate high-fidelity Bhagavatam chapter JSONs.")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (1-12)")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default="", help="Single language code (e.g. te, hi, es)")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Generate all 130 languages")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent workers (default: 5)")
    parser.add_argument("--force", action="store_true", help="Overwrite existing files")
    parser.add_argument("--batch-api", action="store_true", help="Generate Vertex AI Batch Prediction JSONL file")
    parser.add_argument("--gcs-bucket", type=str, default="", help="Optional GCS bucket URI (e.g. gs://my-bucket) for batch submission")
    parser.add_argument("--thinking-budget", type=int, default=10000, help="Thinking budget tokens per batch (default: 10000, 0=disable, -1=unrestricted)")
    parser.add_argument("--high-thinking-budget", type=int, default=10000, help="Thinking budget for complex/low-resource languages (default: 10000)")
    parser.add_argument("--max-output-tokens", type=int, default=28000, help="Maximum output tokens per request including thinking (default: 28000)")
    parser.add_argument("--skip-synonyms", action="store_true", help="Omit v{i}_synonyms word meanings to generate lean translation JSONs in a single call")
    parser.add_argument("--process-batch-results", type=str, default="", help="Path to Vertex AI Batch Prediction output JSONL file or directory to unpack")

    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    if not en_file.exists():
        logger.error(f"English reference file not found at: {en_file}")
        sys.exit(1)

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)

    if args.process_batch_results:
        process_batch_results(Path(args.process_batch_results), args.skandha, args.chapter, en_data, args.force)
        return

    languages_map = load_languages_map()
    remediations_map = load_remediations_map()
    common_rules = load_common_rules()

    if args.lang:
        langs_to_process = [(args.lang, languages_map.get(args.lang, args.lang.upper()))]
    elif args.langs:
        req_codes = [c.strip() for c in args.langs.split(",") if c.strip()]
        langs_to_process = [(code, languages_map.get(code, code.upper())) for code in req_codes]
    elif args.all_langs:
        langs_to_process = [(code, name) for code, name in languages_map.items() if code != "en"]
    else:
        logger.error("Please specify --lang, --langs, or --all-langs")
        sys.exit(1)

    if args.batch_api:
        generate_batch_api_file(langs_to_process, args.skandha, args.chapter, en_data, remediations_map, common_rules, args.gcs_bucket, args.thinking_budget, args.skip_synonyms, args.high_thinking_budget, args.max_output_tokens)
        return

    logger.info(f"Starting generation for {len(langs_to_process)} languages on Skandha {args.skandha}, Chapter {args.chapter} (base_budget={args.thinking_budget}, high_budget={args.high_thinking_budget}, max_output_tokens={args.max_output_tokens}, skip_synonyms={args.skip_synonyms})...")

    success_count = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {
            executor.submit(
                generate_language_chapter,
                code,
                name,
                args.skandha,
                args.chapter,
                en_data,
                remediations_map,
                common_rules,
                args.force,
                args.thinking_budget,
                args.skip_synonyms,
                args.high_thinking_budget,
                args.max_output_tokens
            ): code
            for code, name in langs_to_process
        }
        for future in concurrent.futures.as_completed(future_map):
            code = future_map[future]
            try:
                res = future.result()
                if res:
                    success_count += 1
            except Exception as e:
                logger.error(f"[{code}] Worker raised exception: {e}")

    logger.info(f"Generation complete: {success_count}/{len(langs_to_process)} languages successfully created!")

if __name__ == "__main__":
    main()
