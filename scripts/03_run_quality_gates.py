# -*- coding: utf-8 -*-
"""
03_run_quality_gates.py
Unified Quality Gates Engine for Srimad Bhagavatam Chapters.

Performs a single-pass execution of all 6 Quality Gates:
  1. Gate 1 (Numerals): Auto-converts regional script numerals in shlokas, badges,
     and titles to unified Western digits (0-9).
  2. Gate 3 & 4 (Parentheses): Cleans empty parens '()', removes redundant identical
     Latin duplicates ('Krishna (Kṛṣṇa)' -> 'Krishna'), and deduplicates repeated IAST.
  3. Gate 5 (Indian Script Purity): Enforces 100% Native Script Purity for 38 Indian
     languages by stripping Latin IAST parenthetical tags from translation fields.
  4. Gate 2 (Untranslated English): Scans non-English translations for stray English
     words and catalogs them into a targeted feed for the spiritual proofreader.
  5. Gate 3 (Unbalanced Brackets): Audits for broken/unbalanced '()', '[]', and '（）'.
  6. Gate 6 (Non-Latin IAST Presence): Audits 25 world non-Latin languages to ensure
     core Sanskrit divine names have Roman IAST guides on first mention.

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
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"
DIST_AUDIT_DIR.mkdir(parents=True, exist_ok=True)

# 1. 38 Indian & Subcontinental Languages (Strict Native Script Purity)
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

# Regional numeral Unicode ranges for Gate 1
DIGIT_MAP = {
    # Devanagari (0x0966-0x096F)
    0x0966: '0', 0x0967: '1', 0x0968: '2', 0x0969: '3', 0x096A: '4',
    0x096B: '5', 0x096C: '6', 0x096D: '7', 0x096E: '8', 0x096F: '9',
    # Bengali / Assamese (0x09E6-0x09EF)
    0x09E6: '0', 0x09E7: '1', 0x09E8: '2', 0x09E9: '3', 0x09EA: '4',
    0x09EB: '5', 0x09EC: '6', 0x09ED: '7', 0x09EE: '8', 0x09EF: '9',
    # Gurmukhi (0x0A66-0x0A6F)
    0x0A66: '0', 0x0A67: '1', 0x0A68: '2', 0x0A69: '3', 0x0A6A: '4',
    0x0A6B: '5', 0x0A6C: '6', 0x0A6D: '7', 0x0A6E: '8', 0x0A6F: '9',
    # Gujarati (0x0AE6-0x0AEF)
    0x0AE6: '0', 0x0AE7: '1', 0x0AE8: '2', 0x0AE9: '3', 0x0AEA: '4',
    0x0AEB: '5', 0x0AEC: '6', 0x0AED: '7', 0x0AEE: '8', 0x0AEF: '9',
    # Odia (0x0B66-0x0B6F)
    0x0B66: '0', 0x0B67: '1', 0x0B68: '2', 0x0B69: '3', 0x0B6A: '4',
    0x0B6B: '5', 0x0B6C: '6', 0x0B6D: '7', 0x0B6E: '8', 0x0B6F: '9',
    # Tamil (0x0BE6-0x0BEF)
    0x0BE6: '0', 0x0BE7: '1', 0x0BE8: '2', 0x0BE9: '3', 0x0BEA: '4',
    0x0BEB: '5', 0x0BEC: '6', 0x0BED: '7', 0x0BEE: '8', 0x0BEF: '9',
    # Telugu (0x0C66-0x0C6F)
    0x0C66: '0', 0x0C67: '1', 0x0C68: '2', 0x0C69: '3', 0x0C6A: '4',
    0x0C6B: '5', 0x0C6C: '6', 0x0C6D: '7', 0x0C6E: '8', 0x0C6F: '9',
    # Kannada (0x0CE6-0x0CEF)
    0x0CE6: '0', 0x0CE7: '1', 0x0CE8: '2', 0x0CE9: '3', 0x0CEA: '4',
    0x0CEB: '5', 0x0CEC: '6', 0x0CED: '7', 0x0CEE: '8', 0x0CEF: '9',
    # Malayalam (0x0D66-0x0D6F)
    0x0D66: '0', 0x0D67: '1', 0x0D68: '2', 0x0D69: '3', 0x0D6A: '4',
    0x0D6B: '5', 0x0D6C: '6', 0x0D6D: '7', 0x0D6E: '8', 0x0D6F: '9',
    # Tibetan (0x0F20-0x0F29)
    0x0F20: '0', 0x0F21: '1', 0x0F22: '2', 0x0F23: '3', 0x0F24: '4',
    0x0F25: '5', 0x0F26: '6', 0x0F27: '7', 0x0F28: '8', 0x0F29: '9',
    # Myanmar / Burmese (0x1040-0x1049)
    0x1040: '0', 0x1041: '1', 0x1042: '2', 0x1043: '3', 0x1044: '4',
    0x1045: '5', 0x1046: '6', 0x1047: '7', 0x1048: '8', 0x1049: '9',
    # Ol Chiki / Santali (0x1C40-0x1C49)
    0x1C40: '0', 0x1C41: '1', 0x1C42: '2', 0x1C43: '3', 0x1C44: '4',
    0x1C45: '5', 0x1C46: '6', 0x1C47: '7', 0x1C48: '8', 0x1C49: '9',
    # Arabic-Indic (0x0660-0x0669)
    0x0660: '0', 0x0661: '1', 0x0662: '2', 0x0663: '3', 0x0664: '4',
    0x0665: '5', 0x0666: '6', 0x0667: '7', 0x0668: '8', 0x0669: '9',
    # Eastern Arabic-Indic / Persian (0x06F0-0x06F9)
    0x06F0: '0', 0x06F1: '1', 0x06F2: '2', 0x06F3: '3', 0x06F4: '4',
    0x06F5: '5', 0x06F6: '6', 0x06F7: '7', 0x06F8: '8', 0x06F9: '9',
    # Thai (0x0E50-0x0E59)
    0x0E50: '0', 0x0E51: '1', 0x0E52: '2', 0x0E53: '3', 0x0E54: '4',
    0x0E55: '5', 0x0E56: '6', 0x0E57: '7', 0x0E58: '8', 0x0E59: '9',
    # Lao (0x0ED0-0x0ED9)
    0x0ED0: '0', 0x0ED1: '1', 0x0ED2: '2', 0x0ED3: '3', 0x0ED4: '4',
    0x0ED5: '5', 0x0ED6: '6', 0x0ED7: '7', 0x0ED8: '8', 0x0ED9: '9',
}

# Latin / IAST regex
LATIN_REGEX = re.compile(r"[a-zA-Z\u0100-\u024F\u1E00-\u1EFF]")

# Common English function and prose words that frequently leak into translations
SUSPICIOUS_ENGLISH_WORDS = {
    "the", "and", "that", "this", "with", "from", "for", "which", "one", "attains",
    "spiritual", "duty", "humanity", "loving", "devotional", "service",
    "transcendent", "causeless", "reward", "uninterrupted",
    "completely", "satisfied", "filled", "eternal", "bliss", "prescribed",
    "duties", "flawlessly", "diligently", "performed", "useless", "labor", "awaken",
    "genuine", "attraction", "messages", "furthermore", "therefore", "beginning",
    "cosmic", "manifestation", "all-pervading", "created", "cause", "effect",
    "energy", "qualities", "goodness", "passion", "ignorance", "preservation", "dissolution",
    "lord", "supreme", "personality", "godhead", "hearing", "chanting", "remembrance"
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

def clean_identical_duplicates(text: str) -> tuple[str, list]:
    """Removes identical parenthetical text e.g. 'Subala (Subala)' -> 'Subala'."""
    if not text:
        return text, []

    # First clean empty parentheses: () or ( )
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

def process_file_auto_fixes(data: dict, lang_code: str) -> dict:
    """
    Applies deterministic auto-repairs to the loaded data dict:
    - Normalizes numerals to 0-9
    - Strips empty parens
    - Cleans Latin duplicates and deduplicates repeated IAST
    - Enforces Indian script purity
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
        "indian_latin": 0
    }

    # 1. Gate 1: Normalize numerals in transliterate
    for k, v in tl.items():
        if isinstance(v, str):
            new_v = normalize_text_numerals(v)
            if new_v != v:
                fix_stats["numerals"] += sum(1 for c in v if ord(c) in DIGIT_MAP)
                tl[k] = new_v

    # 2. Gate 1: Normalize numerals in translate
    for k, v in tr.items():
        if isinstance(v, str):
            new_v = normalize_text_numerals(v)
            if new_v != v:
                fix_stats["numerals"] += sum(1 for c in v if ord(c) in DIGIT_MAP)
                tr[k] = new_v

    # 3. Gate 5: Clean Latin encroachments in Indian languages
    if is_indian:
        for k, v in tr.items():
            if isinstance(v, str) and (k.endswith("_translation") or k in ["chapter_title", "chapter_intro", "colophon_translation"]):
                new_v, stripped = clean_indian_text(v)
                if stripped:
                    fix_stats["indian_latin"] += len(stripped)
                    tr[k] = new_v

    # 4. Gate 3 & 4: Parentheses cleaning & deduplication
    seen_parentheticals = set()
    def key_sort_order(k):
        if k.startswith("v") and "_" in k:
            num = k[1:].split("_")[0]
            if num.isdigit():
                return int(num)
        return 0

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

        # Latin duplicate removal
        if is_latin and (k.endswith("_translation") or k == "chapter_intro"):
            val, removed = clean_identical_duplicates(val)
            fix_stats["duplicates"] += len(removed)

        # Non-Latin IAST deduplication across chapter (keep first mention only)
        if is_non_indian_non_latin and (k.endswith("_translation") or k == "chapter_intro"):
            def repl(match):
                full_match = match.group(0)
                inner = match.group(1).strip()
                if re.search(r'[A-Za-zāīūṛṝḷḹśṣṭḍṇṅñṁḥ]', inner):
                    if "," in inner or "—" in inner or "and " in inner:
                        return full_match
                    if inner.lower() in seen_parentheticals:
                        fix_stats["duplicates"] += 1
                        return ""
                    else:
                        seen_parentheticals.add(inner.lower())
                        return full_match
                return full_match

            val = re.sub(r'\s*\(([^)]+)\)', repl, val)
            val = re.sub(r'\s*（([^）]+)）', repl, val)

        val = re.sub(r'  +', ' ', val).strip()
        tr[k] = val

    data["translate"] = tr
    data["transliterate"] = tl
    return fix_stats

def audit_file_quality_gates(data: dict, lang_code: str) -> tuple[list, list]:
    """
    Audits the data dict across all 6 Quality Gates.
    Returns (findings, untranslated_english_items).
    """
    tr = data.get("translate", {})
    tl = data.get("transliterate", {})

    is_indian = lang_code in INDIAN_SUBCONTINENTAL_CODES
    is_non_indian_non_latin = lang_code in NON_INDIAN_NON_LATIN_CODES
    is_latin = (not is_indian) and (not is_non_indian_non_latin) and (lang_code != "en")

    findings = []
    untranslated_english_items = []

    # --- Gate 1: Check remaining native numerals ---
    numeral_issues = []
    for badge_key in ["chapter_badge", "chapter_title", "canto_badge"]:
        val = tr.get(badge_key, "")
        if isinstance(val, str):
            for c in val:
                if ord(c) in DIGIT_MAP:
                    numeral_issues.append((badge_key, c))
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
        for k, text in tr.items():
            if isinstance(text, str) and (k.endswith("_translation") or k in ["chapter_intro", "chapter_title"]):
                clean_text = re.sub(r'\([^)]*\)', '', text)
                clean_text = re.sub(r'（[^）]*）', '', clean_text)
                clean_text = re.sub(r'<[^>]+>', '', clean_text)

                if is_non_indian_non_latin or is_indian:
                    raw_words = re.findall(r'\b[A-Za-z]{3,}\b', clean_text)
                    if raw_words:
                        untranslated_english_items.append({
                            "key": k,
                            "words": raw_words,
                            "snippet": text[:140]
                        })
                elif is_latin:
                    tokens = [w.lower() for w in re.findall(r'\b[A-Za-z]{3,}\b', clean_text)]
                    leaked = [w for w in tokens if w in SUSPICIOUS_ENGLISH_WORDS]
                    if leaked:
                        untranslated_english_items.append({
                            "key": k,
                            "words": list(set(leaked)),
                            "snippet": text[:140]
                        })

        if untranslated_english_items:
            findings.append({
                "gate": "Gate 2 (Untranslated English)",
                "severity": "MEDIUM",
                "count": len(untranslated_english_items),
                "details": f"Flagged in {len(untranslated_english_items)} verse fields",
                "items": untranslated_english_items
            })

    # --- Gate 3: Loose / Unbalanced Parentheses & Brackets ---
    bracket_issues = []
    for k, text in tr.items():
        if isinstance(text, str) and (k.endswith("_translation") or k in ["chapter_intro", "chapter_title"]):
            op = text.count("(")
            cp = text.count(")")
            if op != cp:
                bracket_issues.append((k, f"Unbalanced '(': {op} vs ')': {cp}"))
            ocjk = text.count("（")
            ccjk = text.count("）")
            if ocjk != ccjk:
                bracket_issues.append((k, f"Unbalanced '（': {ocjk} vs '）': {ccjk}"))
            ob = text.count("[")
            cb = text.count("]")
            if ob != cb:
                bracket_issues.append((k, f"Unbalanced '[': {ob} vs ']': {cb}"))
            if "()" in text or "（）" in text:
                bracket_issues.append((k, "Empty parentheses '()' found"))

    if bracket_issues:
        findings.append({
            "gate": "Gate 3 (Loose Parentheses/Brackets)",
            "severity": "MEDIUM",
            "count": len(bracket_issues),
            "details": f"Found {len(bracket_issues)} bracket anomalies: {bracket_issues[:3]}"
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
        for k, text in tr.items():
            if isinstance(text, str) and (k.endswith("_translation") or k in ["chapter_intro", "chapter_title"]):
                matches = LATIN_REGEX.findall(text)
                if matches:
                    indian_latin.append((k, len(matches)))
        if indian_latin:
            findings.append({
                "gate": "Gate 5 (Indian Latin Encroachments)",
                "severity": "HIGH",
                "count": len(indian_latin),
                "details": f"Found Latin characters in {len(indian_latin)} fields for native Indian script!"
            })

    # --- Gate 6: Non-Latin IAST Presence Audit ---
    if is_non_indian_non_latin:
        combined_text = " ".join([v for k, v in tr.items() if isinstance(v, str) and k.endswith("_translation")])
        missing_anchors = []
        key_divine_anchors = ["Kṛṣṇa", "Adhokṣaja", "Vyāsa", "Sūta"]
        for anchor in key_divine_anchors:
            if anchor.lower() not in combined_text.lower():
                missing_anchors.append(anchor)
        if missing_anchors:
            findings.append({
                "gate": "Gate 6 (Non-Latin IAST Presence)",
                "severity": "LOW",
                "count": len(missing_anchors),
                "details": f"Missing expected parenthetical IAST anchors: {missing_anchors}"
            })

    return findings, untranslated_english_items

def main():
    parser = argparse.ArgumentParser(description="Unified Quality Gates Engine: Auto-repairs and audits all 130 chapter JSONs.")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (default: 1)")
    parser.add_argument("--chapter", type=int, default=2, help="Chapter number (default: 2)")
    parser.add_argument("--lang", type=str, default="", help="Single language code")
    parser.add_argument("--all-langs", action="store_true", help="Process all language JSONs in chapter")
    parser.add_argument("--check-only", action="store_true", help="Perform read-only audit without writing auto-fixes")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    if not en_file.exists():
        print(f"[ERROR] English reference file not found at: {en_file}")
        sys.exit(1)

    if args.lang:
        files = [chapter_dir / f"{args.lang}_base.json"]
    elif args.all_langs:
        files = sorted(list(chapter_dir.glob("*_base.json")))
    else:
        print("Please specify --lang <code> or --all-langs")
        sys.exit(1)

    mode_label = "[CHECK-ONLY AUDIT]" if args.check_only else "[AUTO-REPAIR & AUDIT]"
    print(f"{mode_label} Running Quality Gates Engine across {len(files)} files (Skandha {args.skandha}, Chapter {args.chapter})...\n")

    total_clean = 0
    total_flagged = 0
    total_fixes = {"numerals": 0, "duplicates": 0, "empty_parens": 0, "indian_latin": 0}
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
        if not args.check_only:
            fix_stats = process_file_auto_fixes(data, lang_code)
            has_changes = any(v > 0 for v in fix_stats.values())
            if has_changes:
                for k, v in fix_stats.items():
                    total_fixes[k] += v
                with open(fpath, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                    f.write("\n")

        # 2. Quality Gates Audit
        findings, untranslated_items = audit_file_quality_gates(data, lang_code)

        full_audit_scorecard[lang_code] = {
            "is_clean": len(findings) == 0,
            "findings": findings
        }

        if untranslated_items:
            untranslated_english_catalog[lang_code] = untranslated_items

        if len(findings) == 0:
            total_clean += 1
            fix_summary = ""
            if not args.check_only and any(fix_stats.values()):
                fix_summary = f" (Auto-repaired: {fix_stats['numerals']} nums, {fix_stats['duplicates']} dupes, {fix_stats['indian_latin']} latin)"
            print(f"  [PASS] {fpath.name:18} - 100% Clean across all 6 Quality Gates{fix_summary}")
        else:
            total_flagged += 1
            print(f"  [FLAG] {fpath.name:18} - {len(findings)} gate issues remaining:")
            for item in findings:
                gname = item["gate"]
                gate_findings_count[gname] = gate_findings_count.get(gname, 0) + 1
                print(f"         * [{gname}] {item['details']}")

    # Save Reports
    report_file = DIST_AUDIT_DIR / f"gate_audit_sk{args.skandha}_{ch_str}.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(full_audit_scorecard, f, ensure_ascii=False, indent=2)

    untranslated_file = DIST_AUDIT_DIR / f"untranslated_english_sk{args.skandha}_{ch_str}.json"
    with open(untranslated_file, "w", encoding="utf-8") as f:
        json.dump(untranslated_english_catalog, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 70)
    print(f"QUALITY GATES SUMMARY: Skandha {args.skandha}, Chapter {args.chapter}")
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
    if gate_findings_count:
        print("-" * 70)
        print("REMAINING GATE ISSUES:")
        for gname, count in gate_findings_count.items():
            print(f"  • {gname:36}: {count} files")
    print("=" * 70)
    print("[REPORTS SAVED]:")
    print(f"  - Full Audit Scorecard: {report_file}")
    print(f"  - Untranslated English: {untranslated_file}")

if __name__ == "__main__":
    main()
