# -*- coding: utf-8 -*-
"""
03_run_quality_gates.py
Unified Quality Gates Engine (Gates 1-8) for Srimad Bhagavatam Chapters.

Performs a single-pass execution of all 8 Quality Gates:
  1. Gate 1 (Numerals): Auto-converts 19 regional/fullwidth digit scripts in shlokas,
     badges, and titles to unified Western digits (0-9).
  2. Gate 2 (Untranslated English): Scans non-English translations (including badges,
     titles, intro, and colophon) for stray English words ([A-Za-z]{2,} on all 63
     non-Latin scripts; English prose watchlist on Latin scripts) and catalogs them
     into a targeted feed for the spiritual proofreader.
  3. Gate 3 (Parentheses & Brackets): Cleans empty parens '()' / '（）', audits
     unbalanced brackets, and logs unexpected parenthetical glosses in Indian/Latin text.
  4. Gate 4 (Latin IAST Duplicates): Removes redundant identical Latin parenthetical
     duplicates ('Krishna (Kṛṣṇa)' -> 'Krishna').
  5. Gate 5 (Indian Script Purity): Enforces 100% Native Script Purity for 38 Indian
     languages by stripping Latin IAST parenthetical tags and auditing remaining Latin.
  6. Gate 6 (Non-Latin IAST First-Mention Presence): Keeps (IAST) on first mention
     for 25 non-Indian non-Latin languages, auto-deduplicates subsequent occurrences,
     and audits first-mention presence of core divine anchors.
  7. Gate 7 (Markdown & Script Hygiene): Audits for stray Markdown (**bold**, backticks),
     HTML tags, and Arabic detached 'كـ ' spacing anomalies.
  8. Gate 8 (Target Unicode Script Block Dominance): Verifies that >85% of alphabetic
     characters in translate belong to the expected Unicode script block for each of
     the 130 language codes (catching cross-script bleed such as Devanagari in ks/gu/pa).

Exports:
  - dist_audit/gate_audit_sk{sk}_ch{ch}.json (Consolidated audit scorecard)
  - dist_audit/untranslated_english_sk{sk}_ch{ch}.json (Targeted proofreading feed)

Usage:
  python scripts/03_run_quality_gates.py --skandha 1 --chapter 2 --all-langs
  python scripts/03_run_quality_gates.py --skandha 1 --chapter 2 --lang te
  python scripts/03_run_quality_gates.py --skandha 1 --chapter 2 --all-langs --check-only
"""

import os
import sys
import json
import re
import argparse
import unicodedata
import difflib
from collections import Counter
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CARDS_DIR = PROJECT_ROOT / "config" / "language_cards"
COLOPHON_TEMPLATES_PATH = PROJECT_ROOT / "config" / "colophon_templates.json"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"
DIST_AUDIT_DIR.mkdir(parents=True, exist_ok=True)

COLOPHON_TEMPLATES = (
    json.loads(COLOPHON_TEMPLATES_PATH.read_text(encoding="utf-8"))
    if COLOPHON_TEMPLATES_PATH.exists()
    else {}
)

UNSPACED_SCRIPTS_LANGS = {"zh", "ja", "th", "lo", "my", "bo"}
COMPACT_RATIO_FLOORS = {
    "zh": 0.22,
    "ja": 0.25,
    "ko": 0.35,
    "th": 0.38,
    "lo": 0.38,
    "my": 0.38,
    "bo": 0.38,
    "am": 0.45,
    "he": 0.45,
}

# 1. 38 Indian & Subcontinental Languages (Strict Native Script Purity)
INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

# 2. 25 Non-Indian, Non-Latin World Languages (Native Phonetics + First-Mention Roman IAST)
# Note: 'sr' uses Serbian Latin across ch01/ch02; 'el' (Greek) is included here.
NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am", "el"
}

# 3. Expected Unicode Script Block Mapping for Gate 8 (All 130 Languages)
EXPECTED_SCRIPT_MAP = {
    # Devanagari (21)
    **{c: {"DEVANAGARI"} for c in [
        "hi", "mr", "ne", "sa", "awa", "bho", "brx", "doi", "kok", "mai",
        "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag", "mwr", "new",
        "ks-deva", "sd-deva"
    ]},
    # Bengali / Assamese / Manipuri (Bengali Script) (3)
    **{c: {"BENGALI"} for c in ["bn", "as", "mni"]},
    # Other Indic & Subcontinental Scripts (11)
    "gu": {"GUJARATI"},
    "pa": {"GURMUKHI"},
    "or": {"ORIYA"},
    "ta": {"TAMIL"},
    "te": {"TELUGU"},
    "kn": {"KANNADA"},
    "tcy": {"KANNADA"},
    "ml": {"MALAYALAM"},
    "si": {"SINHALA"},
    "bo": {"TIBETAN"},
    "sat": {"OL CHIKI"},
    # Perso-Arabic Script (7)
    **{c: {"ARABIC"} for c in ["ar", "fa", "ckb", "ps", "ur", "sd", "ks"]},
    # Hebrew Script (2)
    "he": {"HEBREW"},
    "yi": {"HEBREW"},
    # Cyrillic Script (9)
    **{c: {"CYRILLIC"} for c in ["ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn"]},
    # Other Non-Latin World Scripts (10)
    "el": {"GREEK"},
    "hy": {"ARMENIAN"},
    "ka": {"GEORGIAN"},
    "am": {"ETHIOPIC"},
    "th": {"THAI"},
    "lo": {"LAO"},
    "my": {"MYANMAR"},
    "zh": {"CJK"},
    "ja": {"HIRAGANA", "KATAKANA", "CJK"},
    "ko": {"HANGUL"},
}

KNOWN_SCRIPTS = [
    "DEVANAGARI", "BENGALI", "GURMUKHI", "GUJARATI", "ORIYA", "TAMIL",
    "TELUGU", "KANNADA", "MALAYALAM", "SINHALA", "TIBETAN", "OL CHIKI",
    "ARABIC", "HEBREW", "CYRILLIC", "GREEK", "ARMENIAN", "GEORGIAN",
    "ETHIOPIC", "THAI", "LAO", "MYANMAR", "CJK", "HIRAGANA", "KATAKANA",
    "HANGUL", "MEETEI MAYEK", "KHMER", "LATIN"
]

# Regional & fullwidth numeral Unicode ranges for Gate 1 (19 digit blocks)
DIGIT_MAP = {
    # Devanagari (0x0966-0x096F)
    **{0x0966 + i: str(i) for i in range(10)},
    # Bengali / Assamese (0x09E6-0x09EF)
    **{0x09E6 + i: str(i) for i in range(10)},
    # Gurmukhi (0x0A66-0x0A6F)
    **{0x0A66 + i: str(i) for i in range(10)},
    # Gujarati (0x0AE6-0x0AEF)
    **{0x0AE6 + i: str(i) for i in range(10)},
    # Odia (0x0B66-0x0B6F)
    **{0x0B66 + i: str(i) for i in range(10)},
    # Tamil (0x0BE6-0x0BEF)
    **{0x0BE6 + i: str(i) for i in range(10)},
    # Telugu (0x0C66-0x0C6F)
    **{0x0C66 + i: str(i) for i in range(10)},
    # Kannada (0x0CE6-0x0CEF)
    **{0x0CE6 + i: str(i) for i in range(10)},
    # Malayalam (0x0D66-0x0D6F)
    **{0x0D66 + i: str(i) for i in range(10)},
    # Tibetan (0x0F20-0x0F29)
    **{0x0F20 + i: str(i) for i in range(10)},
    # Myanmar / Burmese (0x1040-0x1049)
    **{0x1040 + i: str(i) for i in range(10)},
    # Khmer (0x17E0-0x17E9)
    **{0x17E0 + i: str(i) for i in range(10)},
    # Ol Chiki / Santali (0x1C40-0x1C49)
    **{0x1C40 + i: str(i) for i in range(10)},
    # Arabic-Indic (0x0660-0x0669)
    **{0x0660 + i: str(i) for i in range(10)},
    # Eastern Arabic-Indic / Persian (0x06F0-0x06F9)
    **{0x06F0 + i: str(i) for i in range(10)},
    # Thai (0x0E50-0x0E59)
    **{0x0E50 + i: str(i) for i in range(10)},
    # Lao (0x0ED0-0x0ED9)
    **{0x0ED0 + i: str(i) for i in range(10)},
    # Meetei Mayek (0xABF0-0xABF9)
    **{0xABF0 + i: str(i) for i in range(10)},
    # Fullwidth CJK Digits (0xFF10-0xFF19)
    **{0xFF10 + i: str(i) for i in range(10)},
}

# Latin / IAST regex
LATIN_REGEX = re.compile(r"[a-zA-Z\u0100-\u024F\u1E00-\u1EFF]")

# Common English function and prose words that frequently leak into Latin-script translations
# (Carefully excluding common cognates shared with French/Spanish/German/Italian like 'spiritual', 'service', 'cause')
SUSPICIOUS_ENGLISH_WORDS = {
    "the", "that", "this", "with", "from", "which", "attains", "humanity",
    "loving", "devotional", "causeless", "reward", "uninterrupted", "unobstructed",
    "completely", "satisfied", "filled", "eternal", "bliss", "prescribed",
    "duties", "flawlessly", "diligently", "performed", "useless", "labor", "awaken",
    "genuine", "furthermore", "therefore", "beginning", "all-pervading", "created",
    "goodness", "ignorance", "preservation", "dissolution", "lord", "godhead",
    "hearing", "chanting", "remembrance", "chapter", "sincere", "seekers",
    "conditioned", "souls", "boundless", "compassion", "prostrations", "obeisances"
}

def remove_diacritics(text: str) -> str:
    nfd = unicodedata.normalize('NFD', text)
    return ''.join([c for c in nfd if not unicodedata.combining(c)])

def is_similar(str1: str, str2: str) -> bool:
    if str1.strip().lower() == str2.strip().lower():
        return True
    s1 = remove_diacritics(str1.strip().lower())
    s2 = remove_diacritics(str2.strip().lower())
    if s1 == s2:
        return True
    return difflib.SequenceMatcher(None, s1, s2).ratio() >= 0.72

def normalize_text_numerals(text: str) -> str:
    if not text or not isinstance(text, str):
        return text
    return "".join(DIGIT_MAP.get(ord(c), c) for c in text)

def get_char_script(ch: str) -> str:
    try:
        name = unicodedata.name(ch, "")
    except Exception:
        return "OTHER"
    for s in KNOWN_SCRIPTS:
        if s in name:
            return s
    return "OTHER"

def clean_identical_duplicates(text: str) -> tuple[str, list]:
    """Removes identical parenthetical text e.g. 'Subala (Subala)' -> 'Subala'."""
    if not text:
        return text, []

    text = re.sub(r'\s*\(\s*\)', '', text)
    text = re.sub(r'\s*（\s*）', '', text)

    changed = True
    removed_pairs = []
    while changed:
        changed = False
        for match in re.finditer(r'\s*\(([^)]+)\)', text):
            y_text = match.group(1).strip()
            start_idx = match.start()
            before_text = text[:start_idx]

            y_words = [w for w in re.split(r'[\s.,;:!?"\'-]+', y_text) if w]
            if not y_words:
                continue

            words_before = [w for w in re.split(r'[\s.,;:!?"\'-]+', before_text) if w]
            if len(words_before) < len(y_words):
                continue

            x_words_matches = words_before[-len(y_words):]
            x_words_str = " ".join(x_words_matches)
            y_words_str = " ".join(y_words)

            if is_similar(x_words_str, y_words_str):
                removed_pairs.append((x_words_str, f"({y_text})"))
                text = text[:start_idx] + text[match.end():]
                changed = True
                break

    return text, removed_pairs

def clean_indian_text(text: str) -> tuple[str, list]:
    """Strips parenthetical Latin IAST tags from Indian translation text."""
    if not text or not isinstance(text, str):
        return text, []

    cleaned_items = []
    def strip_latin_paren(match):
        full = match.group(0)
        inner = match.group(1).strip()
        if LATIN_REGEX.search(inner):
            cleaned_items.append(full)
            return ""
        return full

    new_text = re.sub(r'\s*\(([^)]+)\)', strip_latin_paren, text)
    new_text = re.sub(r'\s*（([^）]+)）', strip_latin_paren, new_text)
    new_text = re.sub(r'\s*\(\s*\)', '', new_text)
    new_text = re.sub(r'\s*（\s*）', '', new_text)
    new_text = re.sub(r'  +', ' ', new_text).strip()

    return new_text, cleaned_items

def replace_nth_numbers(text: str, new_nums: list[str]) -> str:
    idx = [0]
    def repl(m):
        i = idx[0]
        idx[0] += 1
        if i < len(new_nums):
            return new_nums[i]
        return str(int(m.group(0)))
    return re.sub(r"\d+", repl, text)


def get_expected_chapter_badge(lang_code: str, en_meta: dict | None) -> str | None:
    if not en_meta or lang_code not in COLOPHON_TEMPLATES:
        return None
    btpl = COLOPHON_TEMPLATES[lang_code].get("chapter_badge_template", "")
    ch_num = str(en_meta.get("chapter_num", ""))
    tot_v = str(en_meta.get("total_verses", ""))
    if btpl and ch_num and tot_v and "{ch}" in btpl and "{verses}" in btpl:
        return btpl.format(ch=ch_num, verses=tot_v)
    return None


def get_expected_colophon(lang_code: str, en_meta: dict | None) -> str | None:
    if not en_meta or lang_code not in COLOPHON_TEMPLATES:
        return None
    entry = COLOPHON_TEMPLATES[lang_code]
    sk_ord = entry.get("sk_ordinals", {}).get(str(en_meta.get("skandha_num")))
    ch_ord = entry.get("ch_ordinals", {}).get(str(en_meta.get("chapter_num")))
    tpl = entry.get("template", "")
    if sk_ord and ch_ord and "{sk_ord}" in tpl and "{ch_ord}" in tpl:
        return tpl.format(sk_ord=sk_ord, ch_ord=ch_ord)
    return None


def process_file_auto_fixes(data: dict, lang_code: str, en_meta: dict | None = None) -> dict:
    """
    Applies deterministic auto-repairs to the loaded data dict:
    - Gate 1: Normalizes 19 regional/fullwidth numeral scripts to 0-9
    - Gate 3: Strips empty parens '()' / '（）'
    - Gate 4: Cleans Latin identical parenthetical duplicates
    - Gate 5: Enforces Indian script purity (strips parenthetical Latin tags)
    - Gate 6: Deduplicates repeated (IAST) parentheticals on 25 non-Latin world languages (keeps 1st occurrence)
    - Gate 11: Auto-repairs wrong Skandha/Chapter/Verse numbers in badges and titles
    - Gate 12: Enforces canonical colophon_translation from config/colophon_templates.json
    """
    tr = data.get("translate", {})
    tl = data.get("transliterate", {})

    is_indian = lang_code in INDIAN_SUBCONTINENTAL_CODES
    is_non_indian_non_latin = lang_code in NON_INDIAN_NON_LATIN_CODES
    is_latin = (not is_indian) and (not is_non_indian_non_latin) and (lang_code != "en")

    fix_stats = {
        "numerals": 0,
        "duplicates": 0,
        "empty_parens": 0,
        "indian_latin": 0,
        "badge_nums": 0,
        "colophon": 0,
    }

    # 1. Gate 1: Normalize numerals in transliterate & translate
    for block in (tl, tr):
        for k, v in block.items():
            if isinstance(v, str):
                new_v = normalize_text_numerals(v)
                if new_v != v:
                    fix_stats["numerals"] += sum(1 for c in v if ord(c) in DIGIT_MAP)
                    block[k] = new_v

    # 2. Gate 5: Clean Latin parenthetical encroachments in Indian languages
    if is_indian:
        for k, v in tr.items():
            if isinstance(v, str) and (k.endswith("_translation") or k in ["chapter_badge", "chapter_title", "chapter_intro", "colophon_translation"]):
                new_v, stripped = clean_indian_text(v)
                if stripped:
                    fix_stats["indian_latin"] += len(stripped)
                    tr[k] = new_v

    # 3. Gate 3, 4 & 6: Parentheses cleaning & first-mention IAST deduplication
    seen_parentheticals = set()
    def key_sort_order(k):
        if k == "chapter_intro":
            return 0
        if k.startswith("v") and "_" in k:
            num = k[1:].split("_")[0]
            if num.isdigit():
                return int(num)
        return 999

    sorted_keys = sorted(tr.keys(), key=key_sort_order)
    for k in sorted_keys:
        val = tr[k]
        if not isinstance(val, str):
            continue

        # Strip empty parens
        if "()" in val or "（）" in val:
            count_empty = val.count("()") + val.count("（）")
            val = re.sub(r'\s*\(\s*\)', '', val)
            val = re.sub(r'\s*（\s*）', '', val)
            fix_stats["empty_parens"] += count_empty

        # Latin identical duplicate removal
        if is_latin and (k.endswith("_translation") or k == "chapter_intro"):
            val, removed = clean_identical_duplicates(val)
            fix_stats["duplicates"] += len(removed)

        # Non-Latin IAST deduplication across chapter (keep first mention only!)
        if is_non_indian_non_latin and (k.endswith("_translation") or k == "chapter_intro"):
            def repl(match):
                full_match = match.group(0)
                inner = match.group(1).strip()
                if re.search(r'[A-Za-zāīūṛṝḷḹśṣṭḍṇṅñṁḥ]', inner):
                    if "," in inner or "—" in inner or "and " in inner:
                        return full_match
                    norm_key = remove_diacritics(inner).lower()
                    if norm_key in seen_parentheticals:
                        fix_stats["duplicates"] += 1
                        return ""
                    else:
                        seen_parentheticals.add(norm_key)
                        return full_match
                return full_match

            val = re.sub(r'\s*\(([^)]+)\)', repl, val)
            val = re.sub(r'\s*（([^）]+)）', repl, val)

        val = re.sub(r'  +', ' ', val).strip()
        tr[k] = val

    # 4. Gate 11: Auto-repair wrong Skandha/Chapter/Verse numbers in badges & titles
    if en_meta:
        sk_num = str(en_meta.get("skandha_num", ""))
        ch_num = str(en_meta.get("chapter_num", ""))
        tot_v = str(en_meta.get("total_verses", ""))
        if sk_num and ch_num and tot_v:
            chb = tr.get("chapter_badge", "")
            if isinstance(chb, str):
                raw = re.findall(r"[0-9]+", chb)
                if raw != [ch_num, tot_v]:
                    if len(re.findall(r"\d+", chb)) == 2:
                        new_chb = replace_nth_numbers(chb, [ch_num, tot_v])
                    else:
                        new_chb = get_expected_chapter_badge(lang_code, en_meta) or chb
                    if new_chb != chb:
                        tr["chapter_badge"] = new_chb
                        fix_stats["badge_nums"] += 1

            for k, exp in [("canto_badge", [sk_num]), ("canto_title", [sk_num]), ("chapter_title", [ch_num])]:
                val = tr.get(k, "")
                if isinstance(val, str) and re.search(r"\d+", val):
                    new_val = replace_nth_numbers(val, exp)
                    if new_val != val:
                        tr[k] = new_val
                        fix_stats["badge_nums"] += 1

    # 5. Gate 12: Auto-enforce canonical colophon_translation from config/colophon_templates.json
    expected_col = get_expected_colophon(lang_code, en_meta)
    if expected_col and tr.get("colophon_translation") != expected_col:
        tr["colophon_translation"] = expected_col
        fix_stats["colophon"] += 1

    data["translate"] = tr
    data["transliterate"] = tl
    return fix_stats

def audit_file_quality_gates(data: dict, lang_code: str, en_tr: dict | None = None, en_meta: dict | None = None) -> tuple[list, list]:
    """
    Audits the data dict across all 8 Quality Gates.
    Returns (findings, untranslated_english_items).
    """
    tr = data.get("translate", {})
    tl = data.get("transliterate", {})

    is_indian = lang_code in INDIAN_SUBCONTINENTAL_CODES
    is_non_indian_non_latin = lang_code in NON_INDIAN_NON_LATIN_CODES
    is_latin = (not is_indian) and (not is_non_indian_non_latin) and (lang_code != "en")

    findings = []
    untranslated_english_items = []

    text_audit_keys = [
        k for k in tr.keys()
        if isinstance(tr.get(k), str) and (
            k.endswith("_translation")
            or k in ["chapter_badge", "chapter_title", "chapter_overview_label", "chapter_intro", "colophon_translation"]
        )
    ]

    # --- Gate 1: Check remaining native numerals ---
    numeral_issues = []
    for k in ["chapter_badge", "chapter_title", "canto_badge", "colophon_translation"]:
        val = tr.get(k, "")
        if isinstance(val, str):
            for c in val:
                if ord(c) in DIGIT_MAP:
                    numeral_issues.append((k, c))
    for k, v in tl.items():
        if isinstance(v, str):
            for c in v:
                if ord(c) in DIGIT_MAP:
                    numeral_issues.append((k, c))
    if numeral_issues:
        findings.append({
            "gate": "Gate 1 (Native Numerals)",
            "severity": "HIGH",
            "count": len(numeral_issues),
            "details": f"Remaining non-Western digits ({len(numeral_issues)}): {numeral_issues[:4]}"
        })

    # --- Gate 2: Untranslated English Detector ---
    if lang_code != "en":
        for k in text_audit_keys:
            text = tr[k]
            if is_non_indian_non_latin:
                # Strip valid parenthetical (IAST) before checking stray English prose
                clean_text = re.sub(r'\([^)]*\)', '', text)
                clean_text = re.sub(r'（[^）]*）', '', clean_text)
                clean_text = re.sub(r'<[^>]+>', '', clean_text)
                raw_words = re.findall(r'\b[A-Za-z]{2,}\b', clean_text)
                if raw_words:
                    untranslated_english_items.append({
                        "key": k,
                        "words": list(dict.fromkeys(raw_words)),
                        "snippet": text[:140]
                    })
            elif is_indian:
                # For 38 Indian languages, zero Latin should exist anywhere
                clean_text = re.sub(r'<[^>]+>', '', text)
                raw_words = re.findall(r'\b[A-Za-z]{2,}\b', clean_text)
                if raw_words:
                    untranslated_english_items.append({
                        "key": k,
                        "words": list(dict.fromkeys(raw_words)),
                        "snippet": text[:140]
                    })
            elif is_latin:
                clean_text = re.sub(r'\([^)]*\)', '', text)
                clean_text = re.sub(r'<[^>]+>', '', clean_text)
                tokens = [w.lower() for w in re.findall(r'\b[A-Za-z]{3,}\b', clean_text)]
                lang_cognates = {
                    "fr": {"compassion", "ignorance", "dissolution"},
                    "it": {"sincere"},
                    "co": {"sincere"},
                    "ro": {"sincere"},
                    "lus": {"that"},  # Mizo native verb 'that' = 'to kill'
                    "sq": {"the"},    # Albanian native verb 'the' = 'you said'
                    "es": {"labor"},
                    "gl": {"labor"},
                    "la": {"labor"},
                    "pt": {"labor"},
                    "hmn": {"this"},  # Hmong 'vib nas this' = 'second / moment'
                }.get(lang_code, set())
                leaked = [w for w in tokens if w in SUSPICIOUS_ENGLISH_WORDS and w not in lang_cognates]
                if leaked:
                    untranslated_english_items.append({
                        "key": k,
                        "words": list(dict.fromkeys(leaked)),
                        "snippet": text[:140]
                    })

        if untranslated_english_items:
            findings.append({
                "gate": "Gate 2 (Untranslated English)",
                "severity": "HIGH" if (is_indian or is_non_indian_non_latin) else "MEDIUM",
                "count": len(untranslated_english_items),
                "details": f"Flagged in {len(untranslated_english_items)} fields: {[(x['key'], x['words'][:3]) for x in untranslated_english_items[:3]]}",
                "items": untranslated_english_items
            })

    # --- Gate 3: Loose / Unbalanced Parentheses & Brackets ---
    bracket_issues = []
    unexpected_parens = []
    for k in text_audit_keys:
        text = tr[k]
        op, cp = text.count("("), text.count(")")
        if op != cp:
            bracket_issues.append((k, f"Unbalanced '(': {op} vs ')': {cp}"))
        ocjk, ccjk = text.count("（"), text.count("）")
        if ocjk != ccjk:
            bracket_issues.append((k, f"Unbalanced '（': {ocjk} vs '）': {ccjk}"))
        ob, cb = text.count("["), text.count("]")
        if ob != cb:
            bracket_issues.append((k, f"Unbalanced '[': {ob} vs ']': {cb}"))
        if "()" in text or "（）" in text:
            bracket_issues.append((k, "Empty parentheses '()' found"))

        # Track unexpected parenthetical glosses in Indian/Latin prose (since en_base has zero parens)
        if (is_indian or is_latin) and (k.endswith("_translation") or k == "chapter_intro"):
            found_p = re.findall(r'\([^)]+\)|（[^）]+）', text)
            if found_p:
                unexpected_parens.append((k, found_p[:2]))

    if bracket_issues:
        findings.append({
            "gate": "Gate 3 (Loose Parentheses/Brackets)",
            "severity": "MEDIUM",
            "count": len(bracket_issues),
            "details": f"Found {len(bracket_issues)} bracket anomalies: {bracket_issues[:3]}"
        })
    if unexpected_parens:
        findings.append({
            "gate": "Gate 3b (Extra Parenthetical Glosses)",
            "severity": "LOW",
            "count": len(unexpected_parens),
            "details": f"Model inserted extra parens in {len(unexpected_parens)} fields: {unexpected_parens[:3]}"
        })

    # --- Gate 4: Latin IAST Duplicates ---
    if is_latin:
        latin_dupes = []
        for k, text in tr.items():
            if isinstance(text, str) and k.endswith("_translation"):
                for m in re.finditer(r'([A-Za-zāīūṛṝḷḹśṣṭḍṇṅñṁḥ]+)\s*\(\1\)', text, re.I):
                    latin_dupes.append((k, m.group(0)))
        if latin_dupes:
            findings.append({
                "gate": "Gate 4 (Latin IAST Duplicates)",
                "severity": "LOW",
                "count": len(latin_dupes),
                "details": f"Found {len(latin_dupes)} redundant duplicates: {latin_dupes[:3]}"
            })

    # --- Gate 5: Zero-Latin Script Purity for Indian Languages ---
    if is_indian:
        indian_latin = []
        for k in text_audit_keys:
            text = tr[k]
            matches = LATIN_REGEX.findall(text)
            if matches:
                indian_latin.append((k, len(matches)))
        if indian_latin:
            findings.append({
                "gate": "Gate 5 (Indian Latin Encroachments)",
                "severity": "HIGH",
                "count": len(indian_latin),
                "details": f"Found Latin characters in {len(indian_latin)} fields: {indian_latin[:4]}"
            })

    # --- Gate 6: Non-Latin First-Mention IAST Presence Audit (Option B) ---
    if is_non_indian_non_latin:
        combined_text = " ".join([v for k, v in tr.items() if isinstance(v, str) and (k.endswith("_translation") or k == "chapter_intro")])
        if en_tr:
            en_combined = " ".join([v for k, v in en_tr.items() if isinstance(v, str) and (k.endswith("_translation") or k == "chapter_intro")])
            en_combined_lower = en_combined.lower()
            candidate_anchors = ["Kṛṣṇa", "Vāsudeva", "Bhagavān", "Viṣṇu", "Adhokṣaja", "Vyāsa", "Sūta", "Śukadeva", "Hari", "Nārāyaṇa"]
            key_divine_anchors = [a for a in candidate_anchors if re.search(r'\b' + re.escape(a.lower()) + r'\b', en_combined_lower)]
        else:
            key_divine_anchors = ["Kṛṣṇa", "Vyāsa", "Sūta"]
        missing_anchors = []
        norm_combined = remove_diacritics(combined_text).lower()
        for anchor in key_divine_anchors:
            if remove_diacritics(anchor).lower() not in norm_combined:
                missing_anchors.append(anchor)
        if missing_anchors:
            findings.append({
                "gate": "Gate 6 (Non-Latin First-Mention IAST)",
                "severity": "MEDIUM",
                "count": len(missing_anchors),
                "details": f"Missing first-mention parenthetical IAST anchors: {missing_anchors}"
            })

    # --- Gate 7: Markdown & Script Typography Hygiene ---
    hygiene_issues = []
    for k in text_audit_keys:
        text = tr[k]
        if "**" in text or "__" in text or "`" in text:
            hygiene_issues.append((k, "Markdown syntax artifact"))
        if re.search(r'</?[a-zA-Z]+[^>]*>', text):
            hygiene_issues.append((k, "Raw HTML tag"))
        if lang_code == "ar" and re.search(r'\u0643\u0640\s+', text):
            hygiene_issues.append((k, "Arabic detached 'كـ ' preposition space"))
    if hygiene_issues:
        findings.append({
            "gate": "Gate 7 (Markdown & Script Hygiene)",
            "severity": "MEDIUM",
            "count": len(hygiene_issues),
            "details": f"Found {len(hygiene_issues)} hygiene issues: {hygiene_issues[:4]}"
        })

    # --- Gate 8: Target Unicode Script Block Dominance (>85%) ---
    if lang_code != "en":
        expected_scripts = EXPECTED_SCRIPT_MAP.get(lang_code, {"LATIN"})
        prose_parts = [tr[k] for k in tr.keys() if isinstance(tr.get(k), str) and (k.endswith("_translation") or k == "chapter_intro")]
        combined_prose = " ".join(prose_parts)
        if is_non_indian_non_latin:
            # Exclude valid parenthetical (IAST) / （IAST） glosses when scoring native script dominance
            combined_prose = re.sub(r'\([^)]*\)', '', combined_prose)
            combined_prose = re.sub(r'（[^）]*）', '', combined_prose)

        script_counts = Counter(get_char_script(ch) for ch in combined_prose if ch.isalpha())
        total_alpha = sum(script_counts.values())
        if total_alpha > 0:
            expected_count = sum(script_counts[s] for s in expected_scripts)
            dominance_pct = (expected_count / total_alpha) * 100.0
            if dominance_pct < 85.0:
                top_scripts = [(s, round(cnt * 100.0 / total_alpha, 1)) for s, cnt in script_counts.most_common(3)]
                findings.append({
                    "gate": "Gate 8 (Target Script Dominance)",
                    "severity": "CRITICAL",
                    "count": 1,
                    "details": f"Expected {sorted(expected_scripts)} >=85%, got {dominance_pct:.1f}% (Actual: {top_scripts})"
                })
            stray_non_latin = {
                s: cnt for s, cnt in script_counts.items()
                if s not in expected_scripts and s not in {"LATIN", "OTHER"}
            }
            if stray_non_latin:
                findings.append({
                    "gate": "Gate 8 (Stray Foreign Script Leak)",
                    "severity": "CRITICAL",
                    "count": sum(stray_non_latin.values()),
                    "details": f"Unexpected non-Latin script characters alongside {sorted(expected_scripts)}: {stray_non_latin}"
                })

    # --- Gate 9: Global Hard Bans from Permanent Language Card ---
    card_path = CARDS_DIR / f"{lang_code}.json"
    if lang_code != "en" and card_path.exists():
        try:
            hard_bans = json.loads(card_path.read_text(encoding="utf-8")).get("global_hard_bans", [])
        except Exception:
            hard_bans = []
        ban_hits = []
        ban_audit_keys = [
            k for k in tr.keys()
            if isinstance(tr.get(k), str) and (
                k.endswith("_translation")
                or k in ["chapter_badge", "chapter_title", "chapter_overview_label",
                         "chapter_intro", "colophon_translation", "shloka_prefix", "verses_label"]
            )
        ]
        is_unspaced = lang_code in UNSPACED_SCRIPTS_LANGS
        for k in ban_audit_keys:
            txt = tr[k]
            txt_low = txt.lower()
            for term in hard_bans:
                t = term.strip()
                if not t:
                    continue
                tl_term = t.lower()
                matched = False
                if is_unspaced:
                    matched = tl_term in txt_low
                else:
                    matched = any(
                        (m.start() == 0 or not (txt_low[m.start() - 1].isalnum() or unicodedata.category(txt_low[m.start() - 1]).startswith("M")))
                        and (m.end() == len(txt_low) or not (txt_low[m.end()].isalnum() or unicodedata.category(txt_low[m.end()]).startswith("M")))
                        for m in re.finditer(re.escape(tl_term), txt_low)
                    )
                if matched:
                    ban_hits.append((k, t))
        if ban_hits:
            findings.append({
                "gate": "Gate 9 (Global Hard Bans)",
                "severity": "HIGH",
                "count": len(ban_hits),
                "details": f"Forbidden term(s) detected ({len(ban_hits)}): {ban_hits[:5]}",
                "items": [{"key": k, "term": t} for k, t in ban_hits]
            })

    # --- Gate 10: Zero-Omission Verse Length-Ratio Check ---
    if lang_code != "en" and en_tr:
        min_ratio = COMPACT_RATIO_FLOORS.get(lang_code, 0.55)
        short_verses = []
        for k, en_val in en_tr.items():
            if not (k.endswith("_translation") and k.startswith("v") and isinstance(en_val, str)):
                continue
            en_len = len(en_val.strip())
            if en_len < 80:
                continue
            tgt_val = tr.get(k, "")
            tgt_len = len(tgt_val.strip()) if isinstance(tgt_val, str) else 0
            ratio = tgt_len / en_len if en_len > 0 else 1.0
            if ratio < min_ratio:
                short_verses.append((k, tgt_len, en_len, round(ratio, 2)))
        if short_verses:
            findings.append({
                "gate": "Gate 10 (Zero-Omission Length Ratio)",
                "severity": "HIGH",
                "count": len(short_verses),
                "details": f"Possible omission/compression (<{min_ratio:.2f}x EN) in {len(short_verses)} verses: {short_verses[:4]}",
                "items": [{"key": k, "tgt_len": tl_, "en_len": el_, "ratio": r_} for k, tl_, el_, r_ in short_verses]
            })

    # --- Gate 11: Badge & Title Number Integrity ---
    if en_meta:
        sk_num = str(en_meta.get("skandha_num", ""))
        ch_num = str(en_meta.get("chapter_num", ""))
        tot_v = str(en_meta.get("total_verses", ""))
        badge_issues = []
        if sk_num and ch_num and tot_v:
            chb = tr.get("chapter_badge", "")
            if isinstance(chb, str):
                raw = re.findall(r"[0-9]+", chb)
                if raw != [ch_num, tot_v]:
                    badge_issues.append(("chapter_badge", chb, f"expected 2 ASCII numbers [{ch_num}, {tot_v}]"))
            for k, exp in [("canto_badge", sk_num), ("canto_title", sk_num), ("chapter_title", ch_num)]:
                val = tr.get(k, "")
                if isinstance(val, str):
                    raw = re.findall(r"\d+", val)
                    if raw and raw[0] != exp:
                        badge_issues.append((k, val, f"expected {exp}"))
        if badge_issues:
            findings.append({
                "gate": "Gate 11 (Badge/Title Number Integrity)",
                "severity": "HIGH",
                "count": len(badge_issues),
                "details": f"Mismatched badge/title number(s): {badge_issues[:4]}"
            })

    # --- Gate 12: Canonical Colophon Integrity ---
    expected_col = get_expected_colophon(lang_code, en_meta)
    if expected_col:
        cur_col = tr.get("colophon_translation", "")
        if cur_col != expected_col:
            findings.append({
                "gate": "Gate 12 (Canonical Colophon Integrity)",
                "severity": "HIGH",
                "count": 1,
                "details": f"Colophon drift: got {cur_col[:60]!r}, expected {expected_col[:60]!r}"
            })

    return findings, untranslated_english_items

def run_chapter(args, chapter_num: int) -> tuple[int, int]:
    ch_str = f"ch{chapter_num:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    if not en_file.exists():
        print(f"[ERROR] English reference file not found at: {en_file}")
        sys.exit(1)

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)
        en_tr = en_data.get("translate", {})
        en_meta = en_data.get("meta", {})

    if args.langs:
        codes = [x.strip() for x in args.langs.split(",") if x.strip()]
        files = [chapter_dir / f"{c}_base.json" for c in codes]
    elif args.lang:
        files = [chapter_dir / f"{args.lang}_base.json"]
    elif args.all_langs:
        files = sorted(list(chapter_dir.glob("*_base.json")))
    else:
        print("Please specify --lang <code>, --langs <c1,c2>, or --all-langs")
        sys.exit(1)

    mode_label = "[CHECK-ONLY AUDIT]" if args.check_only else "[AUTO-REPAIR & AUDIT]"
    print(f"{mode_label} Running Quality Gates Engine (Gates 1-12) across {len(files)} files (Skandha {args.skandha}, Chapter {chapter_num})...\n")

    total_clean = 0
    total_flagged = 0
    total_fixes = {"numerals": 0, "duplicates": 0, "empty_parens": 0, "indian_latin": 0, "badge_nums": 0, "colophon": 0}
    gate_findings_count = {}

    full_audit_scorecard = {}
    untranslated_english_catalog = {}

    for fpath in files:
        if not fpath.exists():
            continue
        lang_code = fpath.stem.replace("_base", "")

        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 1. Deterministic Auto-Fixes (unless check-only)
        fix_stats = {"numerals": 0, "duplicates": 0, "empty_parens": 0, "indian_latin": 0, "badge_nums": 0, "colophon": 0}
        if not args.check_only:
            fix_stats = process_file_auto_fixes(data, lang_code, en_meta=en_meta)
            has_changes = any(v > 0 for v in fix_stats.values())
            if has_changes:
                for k, v in fix_stats.items():
                    total_fixes[k] += v
                with open(fpath, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                    f.write("\n")

        # 2. Quality Gates Audit (Gates 1-12)
        findings, untranslated_items = audit_file_quality_gates(data, lang_code, en_tr=en_tr, en_meta=en_meta)

        full_audit_scorecard[lang_code] = {
            "is_clean": len(findings) == 0,
            "findings": findings
        }

        if untranslated_items:
            untranslated_english_catalog[lang_code] = untranslated_items

        if len(findings) == 0:
            total_clean += 1
            if not args.all_chapters:
                fix_summary = ""
                if not args.check_only and any(fix_stats.values()):
                    fix_summary = (
                        f" (Auto-repaired: {fix_stats['numerals']} nums, {fix_stats['duplicates']} dupes, "
                        f"{fix_stats['indian_latin']} latin, {fix_stats['badge_nums']} badges, {fix_stats['colophon']} colophon)"
                    )
                print(f"  [PASS] {fpath.name:18} - 100% Clean across all 12 Quality Gates{fix_summary}")
        else:
            total_flagged += 1
            print(f"  [FLAG] {ch_str}/{fpath.name:18} - {len(findings)} gate issues remaining:")
            for item in findings:
                gname = item["gate"]
                gate_findings_count[gname] = gate_findings_count.get(gname, 0) + 1
                print(f"         * [{gname}] {item['details']}")

    # Save Reports in per-chapter folder: dist_audit/sk{sk}/ch{ch}/
    chapter_audit_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str
    chapter_audit_dir.mkdir(parents=True, exist_ok=True)
    report_file = chapter_audit_dir / f"gate_audit_sk{args.skandha}_{ch_str}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(full_audit_scorecard, f, ensure_ascii=False, indent=2)

    untranslated_file = chapter_audit_dir / f"untranslated_english_sk{args.skandha}_{ch_str}.json"
    with open(untranslated_file, "w", encoding="utf-8") as f:
        json.dump(untranslated_english_catalog, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print(f"QUALITY GATES SUMMARY (Gates 1-12): Skandha {args.skandha}, Chapter {chapter_num}")
    print("=" * 70)
    print(f"Total files audited:     {len(files)}")
    print(f"Clean files (100% PASS): {total_clean}")
    print(f"Flagged files:           {total_flagged}")
    if not args.check_only:
        print("-" * 70)
        print("AUTO-REPAIRS APPLIED:")
        print(f"  • Regional Numerals Normalized:       {total_fixes['numerals']}")
        print(f"  • Redundant Parentheticals Cleaned:   {total_fixes['duplicates']}")
        print(f"  • Empty Parentheses Removed:          {total_fixes['empty_parens']}")
        print(f"  • Indian Latin Encroachments Stripped:{total_fixes['indian_latin']}")
        print(f"  • Badge/Title Numbers Repaired:       {total_fixes['badge_nums']}")
        print(f"  • Canonical Colophons Enforced:       {total_fixes['colophon']}")
    if gate_findings_count:
        print("-" * 70)
        print("REMAINING GATE ISSUES:")
        for gname, count in sorted(gate_findings_count.items()):
            print(f"  • {gname:40}: {count} files")
    print("=" * 70)
    if not args.all_chapters:
        print("[REPORTS SAVED]:")
        print(f"  - Full Audit Scorecard: {report_file}")
        print(f"  - Untranslated English: {untranslated_file}")
    return total_clean, total_flagged


def main():
    parser = argparse.ArgumentParser(description="Unified Quality Gates Engine (Gates 1-12): Auto-repairs and audits chapter JSONs.")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (default: 1)")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number (default: 1)")
    parser.add_argument("--all-chapters", action="store_true", help="Audit all chapters in the Skandha")
    parser.add_argument("--lang", type=str, default="", help="Single language code")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Process all language JSONs in chapter")
    parser.add_argument("--check-only", action="store_true", help="Perform read-only audit without writing auto-fixes")
    args = parser.parse_args()

    if args.all_chapters:
        sk_dir = JSONS_ROOT / f"sk{args.skandha}"
        if not sk_dir.exists():
            print(f"[ERROR] Skandha directory not found: {sk_dir}")
            sys.exit(1)
        ch_nums = sorted(int(p.name[2:]) for p in sk_dir.iterdir() if p.is_dir() and re.match(r"^ch\d+$", p.name))
        grand_clean = 0
        grand_flagged = 0
        failed_chapters = []
        for ch_num in ch_nums:
            c_clean, c_flagged = run_chapter(args, ch_num)
            grand_clean += c_clean
            grand_flagged += c_flagged
            if c_flagged:
                failed_chapters.append(f"ch{ch_num:02d}({c_flagged})")
        print("\n" + "#" * 70)
        print(f"SKANDHA {args.skandha} ALL-CHAPTERS TOTAL ({len(ch_nums)} chapters): "
              f"{grand_clean} PASS / {grand_flagged} FLAGGED")
        if failed_chapters:
            print(f"Failed chapters: {', '.join(failed_chapters)}")
        print("#" * 70)
        if grand_flagged:
            sys.exit(1)
    else:
        run_chapter(args, args.chapter)

if __name__ == "__main__":
    main()
