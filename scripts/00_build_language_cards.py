# -*- coding: utf-8 -*-
"""
00_build_language_cards.py — Stage 0 of Śrīmad Bhāgavata Mahāpurāṇa Pipeline v3
1. Permanent Master Language Cards (`config/language_cards/{lang}.json`):
   Generated ONCE per language using `gemini-2.5-pro` from `config/master_glossary_en.json`,
   reused across all 335 chapters. Holds:
     - register_and_grammar_rules (4-6 language-specific rules)
     - core_sacred_glossary (~42 evergreen Bhāgavatam concepts)
     - global_hard_bans (ONLY non-Sanātana religious imports + raw English loanwords for Gate 9)
2. Chapter-Specific Glossary Delta (`src/jsons/sk{sk}/ch{ch}/chapter_glossary_delta.json`):
   Extracted once per chapter from `en_base.json` (only the 8-15 new proper nouns & unique
   metaphors/tricky phrases of that chapter).

Usage:
  # Build 7-family pilot cards:
  python scripts/00_build_language_cards.py --langs te,bgc,ckb,ar,ja,lt,xh --workers 7 --force

  # Build batch of 20 languages:
  python scripts/00_build_language_cards.py --langs ... --workers 8

  # Extract English Chapter-Specific Delta:
  python scripts/00_build_language_cards.py --extract-delta --skandha 1 --chapter 1
"""

import os
import re
import json
import time
import argparse
import logging
import unicodedata
import concurrent.futures
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
CARDS_DIR = CONFIG_DIR / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
CARDS_DIR.mkdir(parents=True, exist_ok=True)

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(SCRIPT_DIR / "gcp_vertexai_key.json")

PRO_MODEL = "gemini-2.5-pro"
PRO_LOCATION = "us-central1"
FLASH_LITE_MODEL = "gemini-3.1-flash-lite"
FLASH_LITE_LOCATION = "global"

INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am", "el"
}

SCRIPT_LOCK_HINTS = {
    "ks": "Perso-Arabic (Kashmiri Nastaliq/Naskh) script ONLY — zero Devanagari, zero Latin.",
    "ks-deva": "Devanagari script ONLY — zero Perso-Arabic, zero Latin.",
    "sd": "Perso-Arabic Sindhi script ONLY — zero Devanagari, zero Latin.",
    "sd-deva": "Devanagari script ONLY — zero Perso-Arabic, zero Latin.",
    "bgc": "Authentic Haryanvi in Devanagari (preserve 'सै/सैं', 'अर', 'तै', 'खातिर', 'करया', 'होया') — NEVER standardize into Standard Hindi.",
    "bho": "Authentic Bhojpuri in Devanagari — NEVER standardize into Standard Hindi.",
    "awa": "Authentic Awadhi in Devanagari — NEVER standardize into Standard Hindi.",
    "bra": "Authentic Braj Bhāṣā in Devanagari — NEVER standardize into Standard Hindi.",
    "mag": "Authentic Magahi in Devanagari — NEVER standardize into Standard Hindi.",
    "hne": "Authentic Chhattisgarhi in Devanagari — NEVER standardize into Standard Hindi.",
    "raj": "Authentic Rajasthani in Devanagari — NEVER standardize into Standard Hindi.",
    "mwr": "Authentic Marwari in Devanagari — NEVER standardize into Standard Hindi.",
    "mai": "Authentic Maithili in Devanagari — NEVER standardize into Standard Hindi.",
    "gbm": "Authentic Garhwali in Devanagari — NEVER standardize into Standard Hindi.",
    "kfy": "Authentic Kumaoni in Devanagari — NEVER standardize into Standard Hindi.",
    "doi": "Authentic Dogri in Devanagari — NEVER standardize into Standard Hindi.",
    "new": "Authentic Newari (Nepal Bhasa) in Devanagari — NEVER mix Nepali verbs like 'हुनुहुन्छ' or '-हरू'.",
    "tcy": "Authentic Tulu in Kannada script — NEVER overwrite into Kannada.",
    "mni": "Authentic Manipuri written strictly in BENGALI script ONLY (e.g., 'ইবুঙো', 'ভগৱান', 'শ্লোক') — ZERO Meitei Mayek characters, ZERO Latin.",
    "sr": "Serbian in Latin script with proper IAST diacritics and preserved Serbian case inflections.",
    "ku-Latn": "Kurdish Kurmanji in Latin script with proper IAST diacritics.",
    "pt": "Portuguese maintaining classical elevated scriptural honorific register (consistent 'vós' or formal devotional register).",
    "te": "Uniform classical Granthika / Purāṇa-pravacana Telugu verb endings ('-ఇరి', '-ఎను', '-చుండిరి', '-ఉదురు', '-ఉను', '-ఉడు', '-ఐతిమి'); NEVER colloquial spoken endings ('-స్తున్నారు', '-చారు', '-స్తాడు', '-స్తాయి', 'త్రాగండి', 'చెప్పండి'). In Telugu, 'అతీంద్రియ' IS a valid sacred word for transcendental (do NOT put it in [avoid: ...]); for Vedic Seer use natural scholarly 'వేదద్రష్ట / మహాజ్ఞాని / తత్త్వవేత్త' (do NOT use obscure 'సూరి').",
    "ckb": "Classical literary Sorani Kurdish ('پەخشانی ئەدەبی') with plural honorific 'ئێوە' for the Supreme Lord and sages; use 'باگاڤان' for Bhagavān, 'شلۆکە / شلۆکەکان' for Shloka/Shlokas, and include '[avoid: ڕێبوار, گەشتیار]' on Sage.",
    "xh": "Elevated literary Xhosa with honorific Class 2a plural 'oo-' for venerable sages; for Bhagavān describe spiritual opulence/majesty (NEVER 'iimpahla' which means clothes/goods); do NOT put polysemous 'umfundisi' in global_hard_bans.",
}

def load_languages_map() -> dict:
    with open(CONFIG_DIR / "languages.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def get_script_group(lang_code: str) -> str:
    if lang_code in INDIAN_SUBCONTINENTAL_CODES:
        return "indian_pure_native"
    if lang_code in NON_INDIAN_NON_LATIN_CODES:
        return "non_indian_non_latin_iast"
    return "latin_iast"

def build_card_for_language(
    client,
    lang_code: str,
    lang_name: str,
    master_spec: dict,
    force: bool = False,
    thinking_budget: int = 6000,
    max_output_tokens: int = 10000,
) -> dict:
    out_path = CARDS_DIR / f"{lang_code}.json"
    if out_path.exists() and not force:
        logger.info(f"[{lang_code}] Skipping existing card: {out_path.name}")
        return {"lang_code": lang_code, "status": "SKIPPED", "cost": 0.0}

    if lang_code == "en":
        card = {
            "lang_code": "en",
            "language": "English",
            "script_group": "latin_iast",
            "register_and_grammar_rules": master_spec["register_requirements_en"],
            "core_sacred_glossary": master_spec["evergreen_core_sacred_terms"],
            "global_hard_bans": ["prophet", "church", "mosque", "bible", "quran", "gospel", "baptism"],
        }
        out_path.write_text(json.dumps(card, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"lang_code": "en", "status": "SAVED", "cost": 0.0}

    sgroup = get_script_group(lang_code)
    if sgroup == "indian_pure_native":
        script_rule = (
            "INDIAN PURE NATIVE SCRIPT: 100% pure native script ONLY inside glossary terms — ZERO Latin/English characters "
            "(except the fixed ASCII wrapper '[avoid: ...]') and ZERO parentheses '(...)' anywhere in `core_sacred_glossary`."
        )
    elif sgroup == "non_indian_non_latin_iast":
        script_rule = (
            "NON-INDIAN NON-LATIN SCRIPT WITH FIRST-MENTION IAST: In `register_and_grammar_rules`, instruct the translator "
            "to render Sanskrit divine/scriptural names in native script and attach Roman '(IAST)' on FIRST mention only. "
            "In `core_sacred_glossary` itself, write ONLY pure native-script terms with ZERO parentheses '(...)' and ZERO "
            "Roman/IAST/Romaji/Pinyin inside glossary values (the English key already supplies the IAST spelling)."
        )
    else:
        script_rule = (
            "LATIN SCRIPT WITH IAST: Preserve proper IAST diacritics on Sanskrit divine names and scriptural terms "
            "with ZERO parentheses '(...)' anywhere in `core_sacred_glossary` (separate alternatives cleanly with ' / ', "
            "e.g., 'Išminčius / Ṛṣis', NEVER 'Išminčius (Ṛṣis)' or '(iDhīmahi)'), while keeping required native grammatical case inflections."
        )

    extra_hint = SCRIPT_LOCK_HINTS.get(lang_code, "")
    hint_block = f"\nSPECIFIC LANGUAGE DIRECTIVE:\n- {extra_hint}\n" if extra_hint else ""

    system_instruction = (
        "You are a world-class Sanskrit & comparative linguistics scholar and revered Śrīmad Bhāgavata "
        "Mahāpurāṇa literary editor.\n"
        "Your task is to author a PERMANENT, CHAPTER-AGNOSTIC Master Language Card for ONE target language "
        "that will guide translation and auditing across ALL 335 chapters (18,000 verses) of Śrīmad Bhāgavata Mahāpurāṇa.\n\n"
        "STRICT RULES (BE CONCISE, CLEAN & SURGICAL):\n"
        "1. `register_and_grammar_rules`: Write 5 to 6 crisp, concrete rules (MAX 28 words per rule) **IN CLEAR ENGLISH**, "
        "quoting specific native-script examples in single quotes (e.g., `Use classical verb endings ('-ఇరి', '-ఎను'); avoid colloquial ('-చారు').`). "
        "MUST explicitly cover: (a) classical register vs colloquialisms, (b) highest honorific pronouns/verbs, "
        "(c) authentic case inflections/postpositions on Sanskrit names, AND (d) exact preservation of narrative tense "
        "(past vs. habitual present), grammatical person, and active/passive voice. NEVER write rules in the target language.\n"
        "2. `core_sacred_glossary`: Map EVERY evergreen English key in the input spec (exact same 42 keys) to ONLY its "
        "clean, natural, widely understood, reverent target-language term(s) separated by ' / '.\n"
        "   - ZERO explanatory definitions or dictionary glosses in parentheses (e.g., write 'భగవాన్ / భగవానుడు', "
        "NEVER 'భగవాన్ (సర్వ ఐశ్వర్య సంపన్నుడైన ప్రభువు)').\n"
        "   - Sanskrit words inside the English keys (like Draṣṭā/Sūri) are concept hints ONLY—always pick natural, "
        "well-known reverent equivalents in the target language, NEVER obscure unfamiliar Sanskrit loans.\n"
        "   - STRICT NEGATIVE-HINT SYNTAX: Where a dangerous false friend exists (e.g., traveler for sage, writer for seer, "
        "games for līlā, honey for nectar, passive 'worshipped' for devotee), append `[avoid: bad1, bad2]` in SQUARE BRACKETS "
        "at the end of the value—NEVER parentheses `(NOT ...)` and NEVER target-language '(ليس: ...)'.\n"
        "   - STRICT UNIVERSAL ZERO-PARENTHESES RULE: Use ZERO `(...)` parentheses anywhere in `core_sacred_glossary` "
        "for ANY language or script group—no explanatory definitions, no Romaji/Pinyin, and no repeated '(IAST)' tags "
        "inside glossary values (Stage 1 handles first-mention '(IAST)' automatically from the English keys).\n"
        "   - COLOPHON CLOSING FORMULA: MUST be written 100% in the TARGET LANGUAGE (NEVER Sanskrit!), using placeholders "
        "like [N] for chapter/canto numbers.\n"
        "3. `global_hard_bans`: List ONLY 8 to 15 exact single words/short phrases that can NEVER validly appear in ANY "
        "Hindu/Vaiṣṇava Purāṇa story: unambiguously non-Sanātana religious imports (prophet, apostle, pastor, bishop, imam, "
        "church, mosque, synagogue, Bible, Quran, gospel, Quranic āyat, baptism, Allah) AND raw English loanword transliterations "
        "(e.g., transliterated 'Lord', 'polished', 'captain').\n"
        "   - CRITICAL EXCLUSION: NEVER put everyday secular or polysemous words in `global_hard_bans`—including words for "
        "messenger/envoy (e.g., Arabic 'رسول'), craftsmen/masters (e.g., Lithuanian 'meistrai'), teacher/minister (e.g., Xhosa "
        "'umfundisi'), charioteer, honey, traveler, game, temple, king, forest, or casual pronouns! Those belong ONLY in "
        "`[avoid: ...]` inside `core_sacred_glossary`.\n"
        "4. Return ONLY valid JSON matching the exact schema."
    )

    user_prompt = (
        f"TARGET LANGUAGE: {lang_name} ({lang_code})\n"
        f"SCRIPT GROUP: {sgroup}\n"
        f"SCRIPT RULE: {script_rule}\n"
        f"{hint_block}\n"
        "ENGLISH MASTER SPEC:\n"
        + json.dumps({
            "register_requirements_en": master_spec["register_requirements_en"],
            "evergreen_core_sacred_terms": master_spec["evergreen_core_sacred_terms"],
            "global_hard_ban_categories": master_spec["global_hard_ban_categories"],
        }, ensure_ascii=False, separators=(",", ":"))
        + "\n\nReturn JSON with exact keys: "
        '{"lang_code":"' + lang_code + '","language":"' + lang_name + '","script_group":"' + sgroup + '",'
        '"register_and_grammar_rules":[...],"core_sacred_glossary":{...},"global_hard_bans":[...]}'
    )

    from google.genai import types
    cfg = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.0,
        response_mime_type="application/json",
        max_output_tokens=max_output_tokens,
        thinking_config=types.ThinkingConfig(thinking_budget=thinking_budget),
    )

    t0 = time.time()
    for attempt in range(1, 6):
        try:
            resp = client.models.generate_content(model=PRO_MODEL, contents=user_prompt, config=cfg)
            card = json.loads(resp.text.strip())
            card["lang_code"] = lang_code
            card["language"] = lang_name
            card["script_group"] = sgroup
            out_path.write_text(json.dumps(card, ensure_ascii=False, indent=2), encoding="utf-8")

            usage = resp.usage_metadata
            in_tok = getattr(usage, "prompt_token_count", 0) or 0
            out_tok = getattr(usage, "candidates_token_count", 0) or 0
            thk_tok = getattr(usage, "thoughts_token_count", 0) or 0
            cost = (in_tok / 1e6) * 1.25 + ((out_tok + thk_tok) / 1e6) * 10.00
            logger.info(
                f"[{lang_code:8s}] Built in {time.time()-t0:4.1f}s | in={in_tok} out={out_tok} thk={thk_tok} | "
                f"rules={len(card.get('register_and_grammar_rules',[]))} "
                f"terms={len(card.get('core_sacred_glossary',{}))} "
                f"bans={len(card.get('global_hard_bans',[]))} | ${cost:.4f}"
            )
            return {"lang_code": lang_code, "status": "BUILT", "cost": cost}
        except Exception as e:
            wait_s = min(30, 4 * attempt)
            logger.warning(f"[{lang_code}] Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"[{lang_code}] Failed to build Language Card after 5 attempts")

def extract_chapter_delta(client, skandha: int, chapter: int, master_spec: dict):
    ch_dir = JSONS_ROOT / f"sk{skandha}" / f"ch{chapter:02d}"
    en_path = ch_dir / "en_base.json"
    if not en_path.exists():
        raise FileNotFoundError(f"en_base.json not found at {en_path}")
    en_data = json.loads(en_path.read_text(encoding="utf-8"))
    en_tr = {k: v for k, v in en_data["translate"].items() if k != "colophon_sanskrit"}

    system_instruction = (
        "You are a Śrīmad Bhāgavata Mahāpurāṇa translation architect.\n"
        "Given the English base of one chapter and our evergreen master glossary keys, extract ONLY the "
        "NEW chapter-specific proper names, rare epithets, and potentially tricky metaphors/phrases that "
        "could mistranslate across 130 languages (8 to 20 items max).\n"
        "Return ONLY valid JSON:\n"
        "{\n"
        '  "skandha": <int>,\n'
        '  "chapter": <int>,\n'
        '  "chapter_proper_nouns_iast": ["<IAST proper noun>", ...],\n'
        '  "chapter_tricky_phrases": {\n'
        '    "<exact English phrase from this chapter>": "<concise translation guidance & false friends to avoid across languages>"\n'
        "  }\n"
        "}"
    )

    user_prompt = (
        f"SKANDHA {skandha}, CHAPTER {chapter}\n"
        "ALREADY IN EVERGREEN MASTER GLOSSARY:\n"
        + json.dumps(list(master_spec["evergreen_core_sacred_terms"].keys()), ensure_ascii=False)
        + "\n\nCHAPTER ENGLISH BASE:\n"
        + json.dumps(en_tr, ensure_ascii=False, separators=(",", ":"))
    )

    from google.genai import types
    from google.genai import types
    cfg = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.0,
        response_mime_type="application/json",
        max_output_tokens=8192,
        thinking_config=types.ThinkingConfig(thinking_budget=2048),
    )

    resp = client.models.generate_content(model=PRO_MODEL, contents=user_prompt, config=cfg)
    delta = json.loads(resp.text.strip())
    delta["skandha"] = skandha
    delta["chapter"] = chapter
    out_path = ch_dir / "chapter_glossary_delta.json"
    out_path.write_text(json.dumps(delta, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info(
        f"[DELTA Sk{skandha} Ch{chapter}] Saved {out_path} "
        f"(nouns={len(delta.get('chapter_proper_nouns_iast',[]))}, phrases={len(delta.get('chapter_tricky_phrases',{}))})"
    )

EXPECTED_SCRIPTS = {
    "hi": {"DEVANAGARI"}, "sa": {"DEVANAGARI"}, "mr": {"DEVANAGARI"}, "ne": {"DEVANAGARI"},
    "kok": {"DEVANAGARI"}, "brx": {"DEVANAGARI"}, "bgc": {"DEVANAGARI"}, "awa": {"DEVANAGARI"},
    "bho": {"DEVANAGARI"}, "mai": {"DEVANAGARI"}, "raj": {"DEVANAGARI"}, "bra": {"DEVANAGARI"},
    "gbm": {"DEVANAGARI"}, "hne": {"DEVANAGARI"}, "kfy": {"DEVANAGARI"}, "mag": {"DEVANAGARI"},
    "mwr": {"DEVANAGARI"}, "new": {"DEVANAGARI"}, "doi": {"DEVANAGARI"}, "ks-deva": {"DEVANAGARI"},
    "sd-deva": {"DEVANAGARI"},
    "bn": {"BENGALI"}, "as": {"BENGALI"}, "mni": {"BENGALI"},
    "or": {"ORIYA"}, "gu": {"GUJARATI"}, "pa": {"GURMUKHI"},
    "kn": {"KANNADA"}, "tcy": {"KANNADA"}, "ml": {"MALAYALAM"}, "ta": {"TAMIL"},
    "te": {"TELUGU"}, "si": {"SINHALA"}, "sat": {"OL CHIKI"}, "bo": {"TIBETAN"},
    "ur": {"ARABIC"}, "ks": {"ARABIC"}, "sd": {"ARABIC"}, "ar": {"ARABIC"},
    "fa": {"ARABIC"}, "ckb": {"ARABIC"}, "ps": {"ARABIC"},
    "he": {"HEBREW"}, "yi": {"HEBREW"},
    "ru": {"CYRILLIC"}, "uk": {"CYRILLIC"}, "be": {"CYRILLIC"}, "bg": {"CYRILLIC"},
    "mk": {"CYRILLIC"}, "kk": {"CYRILLIC"}, "ky": {"CYRILLIC"}, "tg": {"CYRILLIC"}, "mn": {"CYRILLIC"},
    "el": {"GREEK"}, "ka": {"GEORGIAN"}, "hy": {"ARMENIAN"}, "am": {"ETHIOPIC"},
    "th": {"THAI"}, "lo": {"LAO"}, "my": {"MYANMAR"},
    "zh": {"CJK"}, "ko": {"HANGUL", "CJK"}, "ja": {"HIRAGANA", "KATAKANA", "CJK"},
}

def _detect_script(ch: str):
    name = unicodedata.name(ch, "")
    for blk in (
        "DEVANAGARI", "BENGALI", "ORIYA", "GUJARATI", "GURMUKHI", "KANNADA",
        "MALAYALAM", "TAMIL", "TELUGU", "SINHALA", "OL CHIKI", "TIBETAN", "MEITEI",
        "ARABIC", "HEBREW", "CYRILLIC", "GREEK", "GEORGIAN", "ARMENIAN",
        "ETHIOPIC", "THAI", "LAO", "MYANMAR", "HIRAGANA", "KATAKANA", "HANGUL", "CJK", "LATIN"
    ):
        if blk in name:
            return blk
    return None

def refactor_glossary_for_language(
    client,
    lang_code: str,
    lang_name: str,
    en_atomic_glossary: dict,
    thinking_level: str = "MEDIUM",
    max_output_tokens: int = 16384,
) -> dict:
    """
    Refactors ONLY `core_sacred_glossary` of an existing Permanent Master Language Card
    to match the canonical 1-to-1 atomic keys in `config/language_cards/en.json` using
    `gemini-3.1-flash-lite` (MEDIUM thinking). Preserves `register_and_grammar_rules`,
    `global_hard_bans`, `script_group`, and existing `Colophon closing formula` verbatim.
    """
    if lang_code == "en":
        return {"lang_code": "en", "status": "SKIPPED", "cost": 0.0}

    card_path = CARDS_DIR / f"{lang_code}.json"
    if not card_path.exists():
        raise FileNotFoundError(f"Existing Language Card missing: {card_path}")
    card = json.loads(card_path.read_text(encoding="utf-8"))
    sgroup = card.get("script_group", get_script_group(lang_code))
    old_glossary = card.get("core_sacred_glossary", {})
    existing_colophon = old_glossary.get("Colophon closing formula", "")
    bans = card.get("global_hard_bans", [])

    keys_to_generate = {k: v for k, v in en_atomic_glossary.items() if k != "Colophon closing formula"}

    if sgroup == "indian_pure_native":
        script_rule = "100% pure native script ONLY — ZERO Latin letters and ZERO parentheses `(...)`."
    elif sgroup == "non_indian_non_latin_iast":
        script_rule = "Pure native script ONLY inside glossary values — ZERO Latin/IAST letters and ZERO parentheses `(...)`."
    else:
        script_rule = "Latin script with proper IAST diacritics on Sanskrit names — ZERO parentheses `(...)`."

    extra_hint = SCRIPT_LOCK_HINTS.get(lang_code, "")
    # Strip any [avoid: ...] from hint so we stay 100% positive
    extra_hint_clean = re.sub(r"[^.;]*\[avoid:[^\]]*\][^.;]*[.;]?", "", extra_hint).strip()
    hint_block = f"\nLANGUAGE NOTE: {extra_hint_clean}\n" if extra_hint_clean else ""

    n_keys = len(keys_to_generate)
    system_instruction = (
        "You are a revered Śrīmad Bhāgavata Mahāpurāṇa scholar and lexicographer.\n"
        "Your task is to author a STRICT 1-to-1 ATOMIC `core_sacred_glossary` JSON object for one target language "
        "mapping every English key in the specification to its exact, concise, reverent classical equivalent(s).\n\n"
        "STRICT 1-TO-1 ATOMIC LAWS:\n"
        "1. EXACT 1-TO-1 MEANING MATCH: Match the exact part of speech and scope of each English key (noun → noun, "
        "adjective → adjective, verb → verb). NEVER bake unrequested adjectives into the translation—do NOT add "
        "'divine', 'sacred', 'holy', 'spiritual', 'great', 'humble', 'cosmic', 'eternal', 'immortal', or 'absolute' "
        "when the English key does not include that adjective (e.g., 'Nectar / Ambrosia / Amṛta' = nectar/amṛta ONLY; "
        "'Abode / Dhāma' = abode/realm ONLY; 'Gaṅgā' = proper river name ONLY; 'Prostrations / Praṇāma' = prostrations ONLY).\n"
        "2. ACCURATE SACRED LEXICON (NO FALSE FRIENDS): For 'Vedic Seer', use enlightened seer/knower (NEVER spectator/viewer/writer). "
        "For 'Auspiciousness / Maṅgala', use auspiciousness/blessing/welfare (NEVER charity/alms). "
        "For 'Nectar / Ambrosia / Amṛta', use immortal nectar/ambrosia (NEVER bee honey or fruit juice/sharbat). "
        "For 'Meditate / Dhyāna', use deep meditation (NEVER casual 'think about'). "
        "For 'Connoisseurs / Rasika', use refined relisher/aesthete (NEVER culinary food-taster).\n"
        "3. SINGLE BEST WORD BY DEFAULT (EQUAL-STRENGTH RULE): Provide ONLY ONE best-fitting, dignified, reverent word "
        "that can be used safely and respectfully in EVERY context of a Mahāpurāṇa. Only add a second (or third) synonym "
        "separated by ' / ' if EVERY listed synonym has EQUAL reverent strength and can be used safely in ALL contexts "
        "(never mix a revered classical term with a narrower, casual, harsh, or less respectful word). "
        "ZERO obscure unintelligible loans, ZERO sentences, ZERO dictionary definitions, ZERO parentheses `(...)`, and ZERO `[avoid: ...]` brackets.\n"
        "4. SCRIPT & BANS: Follow the script rule strictly and NEVER emit any word from `global_hard_bans`.\n"
        f"5. OUTPUT: Return ONLY a single valid JSON object with the exact {n_keys} requested keys."
    )

    user_prompt = (
        f"TARGET LANGUAGE: {lang_name} (code: '{lang_code}')\n"
        f"SCRIPT GROUP: {sgroup}\n"
        f"SCRIPT RULE: {script_rule}\n"
        f"{hint_block}"
        f"GLOBAL HARD BANS (NEVER USE): {json.dumps(bans, ensure_ascii=False)}\n\n"
        "CANONICAL 1-TO-1 ATOMIC KEYS & SEMANTIC GUIDES:\n"
        + json.dumps(keys_to_generate, ensure_ascii=False, separators=(",", ":"))
        + "\n\nPREVIOUS CARD GLOSSARY (reference ONLY for consistent transliteration of proper names like Bhagavān/Brahmā/Gaṅgā/Shloka — strip all bundled adjectives and avoid-tags):\n"
        + json.dumps(old_glossary, ensure_ascii=False, separators=(",", ":"))
        + f"\n\nReturn ONLY a valid JSON object containing the exact {n_keys} keys above."
    )

    from google.genai import types
    t0 = time.time()
    for attempt in range(1, 6):
        cur_thinking = thinking_level.upper()
        cur_temp = 0.0 if attempt == 1 else 0.15
        tcfg = types.ThinkingConfig(thinking_level=cur_thinking) if cur_thinking and cur_thinking != "NONE" else None
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=cur_temp,
            response_mime_type="application/json",
            max_output_tokens=max_output_tokens,
            **({"thinking_config": tcfg} if tcfg else {}),
        )
        try:
            resp = client.models.generate_content(model=FLASH_LITE_MODEL, contents=user_prompt, config=cfg)
            usage = getattr(resp, "usage_metadata", None)
            in_tok = getattr(usage, "prompt_token_count", 0) or 0
            out_tok = getattr(usage, "candidates_token_count", 0) or 0
            thk_tok = getattr(usage, "thoughts_token_count", 0) or 0
            cost = (in_tok / 1e6) * 0.25 + ((out_tok + thk_tok) / 1e6) * 1.50
            raw = (resp.text or "").strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
            new_gloss = json.loads(raw)

            # Enforce exact key order matching en.json and preserve Colophon verbatim
            ordered_gloss = {}
            for k in en_atomic_glossary.keys():
                if k == "Colophon closing formula":
                    ordered_gloss[k] = existing_colophon
                else:
                    val = str(new_gloss.get(k, "")).strip()
                    val = re.sub(r"\s*\[avoid:[^\]]*\]", "", val).strip()
                    ordered_gloss[k] = val

            missing = [k for k, v in ordered_gloss.items() if not v]
            if missing:
                raise ValueError(f"Missing/empty atomic keys: {missing[:5]}")

            card["core_sacred_glossary"] = ordered_gloss
            card_path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            logger.info(
                f"[{lang_code:8s}] Refactored atomic glossary in {time.time()-t0:4.1f}s | "
                f"in={in_tok} out={out_tok} thk={thk_tok} | terms={len(ordered_gloss)} | ${cost:.4f}"
            )
            return {"lang_code": lang_code, "status": "REFACTORED", "cost": cost}
        except Exception as e:
            wait_s = min(30, 4 * attempt)
            logger.warning(f"[{lang_code}] Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"[{lang_code}] Failed to refactor atomic glossary after 5 attempts")

def add_missing_keys_for_language(
    client,
    lang_code: str,
    lang_name: str,
    en_atomic_glossary: dict,
    thinking_level: str = "MEDIUM",
    max_output_tokens: int = 8192,
) -> dict:
    """
    Additive-only delta patch: preserves EVERY existing manually-vetted key in
    `core_sacred_glossary` 100% untouched, and generates ONLY the canonical keys
    from `en.json` that are currently missing from this language card.
    """
    if lang_code == "en":
        return {"lang_code": "en", "status": "SKIPPED", "cost": 0.0}

    card_path = CARDS_DIR / f"{lang_code}.json"
    if not card_path.exists():
        raise FileNotFoundError(f"Existing Language Card missing: {card_path}")
    card = json.loads(card_path.read_text(encoding="utf-8"))
    sgroup = card.get("script_group", get_script_group(lang_code))
    old_glossary = card.get("core_sacred_glossary", {})
    bans = card.get("global_hard_bans", [])

    missing_spec = {k: v for k, v in en_atomic_glossary.items() if k not in old_glossary}
    if not missing_spec:
        return {"lang_code": lang_code, "status": "UP_TO_DATE", "cost": 0.0}

    if sgroup == "indian_pure_native":
        script_rule = "100% pure native script ONLY — ZERO Latin letters and ZERO parentheses `(...)`."
    elif sgroup == "non_indian_non_latin_iast":
        script_rule = "Pure native script ONLY inside glossary values — ZERO Latin/IAST letters and ZERO parentheses `(...)`."
    else:
        script_rule = "Latin script with proper IAST diacritics on Sanskrit names — ZERO parentheses `(...)`."

    extra_hint = SCRIPT_LOCK_HINTS.get(lang_code, "")
    extra_hint_clean = re.sub(r"[^.;]*\[avoid:[^\]]*\][^.;]*[.;]?", "", extra_hint).strip()
    hint_block = f"\nLANGUAGE NOTE: {extra_hint_clean}\n" if extra_hint_clean else ""

    n_keys = len(missing_spec)
    system_instruction = (
        "You are a revered Śrīmad Bhāgavata Mahāpurāṇa scholar and lexicographer.\n"
        f"Your task is to translate ONLY the {n_keys} NEW canonical 1-to-1 atomic sacred glossary keys below into one target language.\n\n"
        "STRICT LAWS:\n"
        "1. SINGLE BEST WORD BY DEFAULT (EQUAL-STRENGTH RULE): Provide ONLY ONE best-fitting, dignified, reverent word "
        "that can be used safely and respectfully in EVERY context of a Mahāpurāṇa. Only add a second synonym separated by ' / ' "
        "if BOTH words have EQUAL reverent strength and can be used safely in ANY context (never mix a revered classical term with "
        "a narrower, colloquial, harsh, or less respectful word — e.g., for 'Ascetic / Parivrājaka', use the reverent wandering ascetic "
        "term like 'Parivrājaka / Vairāgī', NEVER homeless vagrant, Catholic monk/priest, or narrower formal 'Sannyāsī').\n"
        "2. EXACT 1-TO-1 ATOMIC MEANING (NO FALSE FRIENDS & NO BUNDLED ADJECTIVES): Match exact part of speech and scope.\n"
        "   - 'Austerity / Tapas': spiritual penance/self-discipline (NEVER economic/financial 'budget austerity').\n"
        "   - 'Pilgrimage / Tīrtha': sacred Hindu pilgrimage place (NEVER Islamic 'Hajj').\n"
        "   - 'Goodness / Sattva', 'Passion / Rajas', 'Ignorance / Tamas': the three Guṇas of material nature (NEVER casual niceness, romantic passion, or stupidity).\n"
        "   - 'Detachment / Vairāgya': spiritual renunciation (NEVER emotional coldness/indifference).\n"
        "   - 'Canto / Skandha': major book/division of a Purāṇa (NEVER 'song/singing' or 'corner' in Romance languages).\n"
        "   - 'Soul / Ātmā': individual eternal soul, distinct from Paramātmā.\n"
        "   - 'Karma': action/karma ONLY (do not bake in 'fruit of karma').\n"
        "3. ZERO parentheses `(...)`, ZERO `[avoid: ...]`, ZERO definitions, ZERO sentences, and ZERO words from `global_hard_bans`.\n"
        f"4. OUTPUT: Return ONLY a single valid JSON object containing the exact {n_keys} requested keys."
    )

    user_prompt = (
        f"TARGET LANGUAGE: {lang_name} (code: '{lang_code}')\n"
        f"SCRIPT GROUP: {sgroup}\n"
        f"SCRIPT RULE: {script_rule}\n"
        f"{hint_block}"
        f"GLOBAL HARD BANS (NEVER USE): {json.dumps(bans, ensure_ascii=False)}\n\n"
        "EXISTING VETTED GLOSSARY (for exact register & script consistency):\n"
        + json.dumps(old_glossary, ensure_ascii=False, separators=(",", ":"))
        + f"\n\nNEW KEYS TO TRANSLATE ({n_keys} keys ONLY):\n"
        + json.dumps(missing_spec, ensure_ascii=False, separators=(",", ":"))
        + f"\n\nReturn ONLY a valid JSON object containing the exact {n_keys} new keys above."
    )

    from google.genai import types
    t0 = time.time()
    for attempt in range(1, 6):
        cur_thinking = thinking_level.upper()
        cur_temp = 0.0 if attempt == 1 else 0.15
        tcfg = types.ThinkingConfig(thinking_level=cur_thinking) if cur_thinking and cur_thinking != "NONE" else None
        cfg = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=cur_temp,
            response_mime_type="application/json",
            max_output_tokens=max_output_tokens,
            **({"thinking_config": tcfg} if tcfg else {}),
        )
        try:
            resp = client.models.generate_content(model=FLASH_LITE_MODEL, contents=user_prompt, config=cfg)
            usage = getattr(resp, "usage_metadata", None)
            in_tok = getattr(usage, "prompt_token_count", 0) or 0
            out_tok = getattr(usage, "candidates_token_count", 0) or 0
            thk_tok = getattr(usage, "thoughts_token_count", 0) or 0
            cost = (in_tok / 1e6) * 0.25 + ((out_tok + thk_tok) / 1e6) * 1.50
            raw = (resp.text or "").strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
            added = json.loads(raw)

            merged = {}
            for k in en_atomic_glossary.keys():
                if k in old_glossary:
                    merged[k] = old_glossary[k]
                else:
                    val = str(added.get(k, "")).strip()
                    val = re.sub(r"\s*\[avoid:[^\]]*\]", "", val).strip()
                    merged[k] = val

            empty = [k for k, v in merged.items() if not v]
            if empty:
                raise ValueError(f"Missing/empty new keys: {empty[:5]}")

            card["core_sacred_glossary"] = merged
            card_path.write_text(json.dumps(card, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            logger.info(
                f"[{lang_code:8s}] Added {n_keys} new keys in {time.time()-t0:4.1f}s | "
                f"in={in_tok} out={out_tok} thk={thk_tok} | total={len(merged)} | ${cost:.4f}"
            )
            return {"lang_code": lang_code, "status": "UPDATED", "cost": cost}
        except Exception as e:
            wait_s = min(30, 4 * attempt)
            logger.warning(f"[{lang_code}] Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"[{lang_code}] Failed to add missing keys after 5 attempts")

def audit_card(card: dict, expected_keys: list, disallow_avoid: bool = False) -> list:
    issues = []
    code = card.get("lang_code", "?")
    if code == "en":
        return issues
    sgroup = card.get("script_group", "")
    rules = card.get("register_and_grammar_rules", [])
    glossary = card.get("core_sacred_glossary", {})
    bans = card.get("global_hard_bans", [])

    if not (4 <= len(rules) <= 7):
        issues.append(f"rules_count={len(rules)}")
    rules_joined = " ".join(rules).lower()
    if "tense" not in rules_joined:
        issues.append("missing_tense_rule")
    if "voice" not in rules_joined:
        issues.append("missing_voice_rule")
    for idx, r in enumerate(rules, 1):
        # Strip quoted native examples before checking that rule prose is English
        stripped = re.sub(r"'[^']*'|\"[^\"]*\"|`[^`]*`", "", r)
        letters = [ch for ch in stripped if ch.isalpha()]
        ascii_letters = [ch for ch in letters if ord(ch) < 128]
        if letters and (len(ascii_letters) / len(letters)) < 0.70:
            issues.append(f"rule_{idx}_not_english")

    missing = [k for k in expected_keys if k not in glossary]
    extra = [k for k in glossary if k not in expected_keys]
    if missing:
        issues.append(f"missing_keys={len(missing)}")
    if extra:
        issues.append(f"extra_keys={len(extra)}")

    paren_hits = []
    latin_hits = []
    script_hits = []
    allowed_scripts = EXPECTED_SCRIPTS.get(code)
    for k, v in glossary.items():
        if not isinstance(v, str) or not v.strip():
            issues.append(f"empty_val:{k[:20]}")
            continue
        # Remove [avoid: ...] and [N] before checking
        if disallow_avoid and "[avoid:" in v:
            issues.append(f"avoid_tag_present:{k[:20]}")
        val_clean = re.sub(r"\[avoid:[^\]]*\]", "", v)
        val_clean = re.sub(r"\[[^\]]*\]", "", val_clean)

        if "(" in val_clean or ")" in val_clean:
            paren_hits.append(k[:22])

        if sgroup in ("indian_pure_native", "non_indian_non_latin_iast"):
            if re.search(r"[A-Za-z]", val_clean):
                latin_hits.append(k[:22])

        if allowed_scripts:
            avoid_inner = " ".join(re.findall(r"\[avoid:([^\]]*)\]", v))
            for txt in (val_clean, avoid_inner):
                for ch in txt:
                    if ch.isalpha():
                        sc = _detect_script(ch)
                        if sc and sc not in allowed_scripts:
                            script_hits.append(f"{k[:14]}:{ch}({sc})")
                            break

    if allowed_scripts:
        for b in bans:
            for ch in b:
                if ch.isalpha():
                    sc = _detect_script(ch)
                    if sc and sc not in allowed_scripts:
                        script_hits.append(f"BAN:{ch}({sc})")
                        break

    if paren_hits:
        issues.append(f"parens({len(paren_hits)}):{','.join(paren_hits[:4])}")
    if latin_hits:
        issues.append(f"latin_leak({len(latin_hits)}):{','.join(latin_hits[:4])}")
    if script_hits:
        issues.append(f"script_leak({len(script_hits)}):{','.join(script_hits[:4])}")

    colophon = glossary.get("Colophon closing formula", "")
    if code != "sa" and ("इति श्रीमद्भागवते" in colophon or "अध्यायः समाप्तः" in colophon):
        issues.append("sanskrit_colophon")

    if not (6 <= len(bans) <= 20):
        issues.append(f"bans_count={len(bans)}")
    if len(set(b.strip().lower() for b in bans)) != len(bans):
        issues.append("duplicate_bans")

    # Self-contradiction check: no global_hard_ban should appear in positive glossary terms
    ban_conflicts = []
    for k, v in glossary.items():
        if not isinstance(v, str):
            continue
        pos_only = re.sub(r"\[avoid:[^\]]*\]", "", v).lower()
        for b in bans:
            bl = b.strip().lower()
            if not bl or len(bl) < 2:
                continue
            if re.search(rf"(?<!\w){re.escape(bl)}(?!\w)", pos_only) or (any(ord(c) > 0x2E80 for c in bl) and bl in pos_only):
                ban_conflicts.append(f"{k[:14]}={b}")
    if ban_conflicts:
        issues.append(f"ban_in_glossary({len(ban_conflicts)}):{','.join(ban_conflicts[:4])}")

    return issues

def run_audit(targets: list, expected_keys: list, disallow_avoid: bool = False) -> int:
    warn_count = 0
    logger.info("=== STAGE 0 CARD SANITY AUDIT ===")
    for code in targets:
        p = CARDS_DIR / f"{code}.json"
        if not p.exists():
            logger.warning(f"  [{code:8s}] MISSING")
            warn_count += 1
            continue
        card = json.loads(p.read_text(encoding="utf-8"))
        issues = audit_card(card, expected_keys, disallow_avoid=disallow_avoid)
        if issues:
            warn_count += 1
            logger.warning(f"  [{code:8s}] WARN  | {' ; '.join(issues)}")
        else:
            logger.info(
                f"  [{code:8s}] CLEAN | rules={len(card.get('register_and_grammar_rules',[]))} "
                f"terms={len(card.get('core_sacred_glossary',{}))} bans={len(card.get('global_hard_bans',[]))}"
            )
    logger.info(f"Audit summary: {len(targets) - warn_count}/{len(targets)} CLEAN, {warn_count} WARN")
    return warn_count

def main():
    parser = argparse.ArgumentParser(description="Stage 0: Build Permanent Master Language Cards & Chapter Deltas.")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Build cards for all 130 languages")
    parser.add_argument("--force", action="store_true", help="Overwrite existing language cards")
    parser.add_argument("--audit-only", action="store_true", help="Run deterministic sanity audit on existing cards without API calls")
    parser.add_argument("--audit-atomic", action="store_true", help="Audit against canonical 1-to-1 atomic keys in en.json (disallows [avoid:])")
    parser.add_argument("--refactor-glossary", action="store_true", help="Refactor ONLY core_sacred_glossary to en.json 1-to-1 atomic keys using flash-lite MEDIUM")
    parser.add_argument("--add-missing-keys", action="store_true", help="Additive delta patch: generate ONLY canonical en.json keys missing from existing cards (preserves existing vetted keys untouched)")
    parser.add_argument("--thinking-level", type=str, default="MEDIUM", help="Thinking level for --refactor-glossary / --add-missing-keys (default: MEDIUM)")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--thinking-budget", type=int, default=6000)
    parser.add_argument("--max-output-tokens", type=int, default=10000)
    parser.add_argument("--extract-delta", action="store_true", help="Extract chapter_glossary_delta.json for a chapter")
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--chapter", type=int, default=1)
    args = parser.parse_args()

    en_card = json.loads((CARDS_DIR / "en.json").read_text(encoding="utf-8"))
    en_atomic_glossary = en_card["core_sacred_glossary"]

    master_spec = json.loads((CONFIG_DIR / "master_glossary_en.json").read_text(encoding="utf-8"))
    expected_keys = list(en_atomic_glossary.keys()) if (args.audit_atomic or args.refactor_glossary or args.add_missing_keys) else list(master_spec["evergreen_core_sacred_terms"].keys())

    lang_map = load_languages_map()
    if args.audit_only or args.audit_atomic:
        if args.all_langs:
            targets = list(lang_map.keys())
        elif args.langs:
            targets = [x.strip() for x in args.langs.split(",") if x.strip()]
        else:
            targets = sorted(p.stem for p in CARDS_DIR.glob("*.json"))
        run_audit(targets, expected_keys, disallow_avoid=args.audit_atomic)
        return

    from google import genai
    if args.refactor_glossary:
        if args.all_langs:
            targets = [c for c in lang_map.keys() if c != "en"]
        elif args.langs:
            targets = [x.strip() for x in args.langs.split(",") if x.strip() and x.strip() != "en"]
        else:
            raise ValueError("Specify --langs or --all-langs with --refactor-glossary")

        client = genai.Client(vertexai=True, project="gcv1-505014", location=FLASH_LITE_LOCATION)
        logger.info(
            f"Refactoring atomic 1-to-1 glossaries for {len(targets)} languages using {FLASH_LITE_MODEL} "
            f"(location={FLASH_LITE_LOCATION}, thinking={args.thinking_level}, workers={args.workers})..."
        )
        total_cost = 0.0
        done = 0
        failed = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(
                    refactor_glossary_for_language,
                    client,
                    code,
                    lang_map.get(code, code),
                    en_atomic_glossary,
                    args.thinking_level,
                    16384,
                ): code
                for code in targets
            }
            for fut in concurrent.futures.as_completed(futs):
                code = futs[fut]
                try:
                    res = fut.result()
                    total_cost += res["cost"]
                    if res["status"] == "REFACTORED":
                        done += 1
                except Exception as e:
                    logger.error(f"[{code}] FAILED: {e}")
                    failed.append(code)
        logger.info(f"Atomic glossary refactor complete: done={done}, failed={len(failed)} {failed}, total_cost=${total_cost:.4f}")
        run_audit(targets, expected_keys, disallow_avoid=True)
        return

    if args.add_missing_keys:
        if args.all_langs:
            targets = [c for c in lang_map.keys() if c != "en"]
        elif args.langs:
            targets = [x.strip() for x in args.langs.split(",") if x.strip() and x.strip() != "en"]
        else:
            raise ValueError("Specify --langs or --all-langs with --add-missing-keys")

        client = genai.Client(vertexai=True, project="gcv1-505014", location=FLASH_LITE_LOCATION)
        logger.info(
            f"Adding missing canonical keys for {len(targets)} languages using {FLASH_LITE_MODEL} "
            f"(location={FLASH_LITE_LOCATION}, thinking={args.thinking_level}, workers={args.workers})..."
        )
        total_cost = 0.0
        updated = 0
        skipped = 0
        failed = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(
                    add_missing_keys_for_language,
                    client,
                    code,
                    lang_map.get(code, code),
                    en_atomic_glossary,
                    args.thinking_level,
                    8192,
                ): code
                for code in targets
            }
            for fut in concurrent.futures.as_completed(futs):
                code = futs[fut]
                try:
                    res = fut.result()
                    total_cost += res["cost"]
                    if res["status"] == "UPDATED":
                        updated += 1
                    else:
                        skipped += 1
                except Exception as e:
                    logger.error(f"[{code}] FAILED: {e}")
                    failed.append(code)
        logger.info(f"Delta key addition complete: updated={updated}, skipped={skipped}, failed={len(failed)} {failed}, total_cost=${total_cost:.4f}")
        run_audit(targets, expected_keys, disallow_avoid=True)
        return

    client = genai.Client(vertexai=True, project="gcv1-505014", location=PRO_LOCATION)

    if args.extract_delta:
        extract_chapter_delta(client, args.skandha, args.chapter, master_spec)
        return

    if args.all_langs:
        targets = list(lang_map.keys())
    elif args.langs:
        targets = [x.strip() for x in args.langs.split(",") if x.strip()]
    else:
        raise ValueError("Specify --langs, --all-langs, --audit-only, or --extract-delta")

    logger.info(
        f"Building Stage 0 Permanent Master Language Cards for {len(targets)} languages using {PRO_MODEL} "
        f"(workers={args.workers}, thinking_budget={args.thinking_budget}, max_output_tokens={args.max_output_tokens})..."
    )
    total_cost = 0.0
    built = 0
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(
                build_card_for_language,
                client,
                code,
                lang_map.get(code, code),
                master_spec,
                args.force,
                args.thinking_budget,
                args.max_output_tokens,
            ): code
            for code in targets
        }
        for fut in concurrent.futures.as_completed(futs):
            code = futs[fut]
            try:
                res = fut.result()
                total_cost += res["cost"]
                if res["status"] == "BUILT":
                    built += 1
            except Exception as e:
                logger.error(f"[{code}] FAILED: {e}")
                failed.append(code)

    logger.info(f"Stage 0 complete: built={built}, failed={len(failed)} {failed}, total_cost=${total_cost:.2f}")
    run_audit(targets, expected_keys)

if __name__ == "__main__":
    main()
