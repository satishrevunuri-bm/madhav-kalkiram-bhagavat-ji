# -*- coding: utf-8 -*-
"""
08_scan_semantic_anti_patterns.py
Automated Heuristic & Semantic Glitch Detector across all 130 languages.
Audits generated language base JSONs for subtle linguistic and theological anti-patterns:
  1. Secular/Mundane false friends (e.g. 'व्यक्तिगत' / 'వ్యక్తిగత' for Satyam Param)
  2. Grammatical person mismatches (singular 'I' in collective prayer like dhīmahi)
  3. Consecutive duplicate stutters and compound tautologies
  4. Parenthetical intrusions in flowing translation text (_translation)
  5. Stray English/ASCII words in non-Latin script languages

Usage:
  py scripts/08_scan_semantic_anti_patterns.py --skandha 1 --chapter 1
"""

import os
import sys
import json
import re
import argparse
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
SRC_DIR = PROJECT_ROOT / "src"
JSONS_ROOT = SRC_DIR / "jsons"

# Secular / mundane calques forbidden for divine context
VYAKTIGATA_PATTERNS = [
    r'व्यक्तिगत', r'వ్యక్తిగత', r'ব্যক্তিগত', r'વ્યક્તિગત',
    r'വ്യക്തിഗത', r'ವ್ಯక్తిగತ', r'ବ୍ୟକ୍ତିଗତ', r'ਵਿਅਕਤੀਗਤ'
]

# 1st-person singular markers in Verse 1 for languages that should use collective plural
SINGULAR_V1_PATTERNS = {
    "en": [r'\bI offer\b', r'\bmy humble\b'],
    "hi": [r'\bमैं\b', r'\bमुझे\b', r'\bमेरा\b', r'\bअर्पित करता हूँ\b', r'\bकरता हूँ\b'],
    "te": [r'\bనా వినమ్ర\b', r'\bసమర్పించుచున్నాను\b', r'\bచేస్తున్నాను\b'],
    "bn": [r'\bআমি\b', r'\bআমার\b', r'\bঅর্পণ করছি\b'],
    "as": [r'\bমই\b', r'\bমোৰ\b'],
    "mr": [r'\bमी\b', r'\bमाझे\b', r'\bकरतो\b', r'\bकरते\b'],
    "gu": [r'\bહું\b', r'\bમારા\b', r'\bકરું છું\b'],
    "kn": [r'\bನಾನು\b', r'\bನನ್ನ\b', r'\bಸಲ್ಲಿಸುತ್ತೇನೆ\b'],
    "ml": [r'\bഞാൻ\b', r'\bഎന്റെ\b', r'\bസമർപ്പിക്കുന്നു\b'],
    "or": [r'\bମୁଁ\b', r'\bମୋର\b'],
    "pa": [r'\bਮੈਂ\b', r'\bਮੇਰੀ\b', r'\bਆਪਣੀ\b']
}

NON_LATIN_LANGS = {
    "hi", "te", "ta", "bn", "gu", "kn", "ml", "or", "pa", "as", "sa",
    "mr", "ne", "bho", "awa", "doi", "kok", "brx", "mni", "raj", "bgc",
    "bra", "hne", "kfy", "mag", "mwr", "new", "tcy", "ks", "ks-deva", "sat",
    "sd", "sd-deva", "ar", "fa", "ur", "ps", "ckb", "he", "yi", "ru", "uk",
    "be", "bg", "mk", "sr", "kk", "ky", "tg", "mn", "ka", "hy", "el", "am",
    "ti", "my", "th", "lo", "km", "zh", "ja", "ko"
}

def scan_language_file(lang_code: str, file_path: Path) -> dict:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    tr = data.get("translate", {})
    issues = []

    # Check 1: Vyaktigata calques in Verse 1
    v1_tr = tr.get("v1_translation", "")
    v1_syn = tr.get("v1_synonyms", "")
    v1_full = v1_tr + " " + v1_syn
    for pat in VYAKTIGATA_PATTERNS:
        if re.search(pat, v1_full):
            issues.append(f"Rule 1 [Mundane Calque]: Found '{pat}' in Verse 1 (should be Sākṣāt Parabrahma / साकार स्वरूप).")

    # Check 2: Telugu Svargiya false friend for Ganga
    if lang_code == "te" and "స్వర్గీయ" in json.dumps(tr, ensure_ascii=False):
        issues.append("Rule 1 [Telugu False Friend]: Found 'స్వర్గీయ' (used for deceased persons).")

    # Check 3: Grammatical person clash in Verse 1
    if lang_code in SINGULAR_V1_PATTERNS:
        for pat in SINGULAR_V1_PATTERNS[lang_code]:
            if re.search(pat, v1_tr):
                issues.append(f"Rule 2 [Person Mismatch]: Verse 1 uses 1st-person singular ('{pat}'), clashing with collective plural 'dhīmahi'.")

    # Check 4: Consecutive duplicate word stutters across all translation keys
    for k, val in tr.items():
        if isinstance(val, str) and k.endswith("_translation"):
            # Check for immediate word duplication e.g. "शब्द, शब्द" or "word word"
            dup_match = re.search(r'(\b[\w\u0900-\u0D7F]{3,}\b)[,\s]+\1\b', val)
            if dup_match:
                word = dup_match.group(1)
                # Ignore legitimate doubled emphasis words like 'स्वादु स्वादु' in Sanskrit / Indic or 'sweet, sweet'
                if word not in ["स्वादु", "పదే", "पदे", "মুহুঃ", "ముహుః", "क्षण", "क्षणे"]:
                    issues.append(f"Rule 3 [Duplicate Stutter]: {k} has consecutive duplicate '{word}'.")

            # Check for tautologies
            if "अपने स्वयं के स्वयंप्रकाशित" in val:
                issues.append(f"Rule 3 [Tautology]: {k} has redundant 'अपने स्वयं के स्वयंप्रकाशित'.")

    # Check 5: Stray English words in non-Latin script languages
    if lang_code in NON_LATIN_LANGS:
        for k, val in tr.items():
            if isinstance(val, str) and k.endswith("_translation"):
                # Find ASCII words of 3+ letters not in tags
                clean_val = re.sub(r'<[^>]+>', '', val)
                # Allow standard scriptural abbreviations or transliteration in non-Latin if deliberate
                eng_words = re.findall(r'\b[A-Za-z]{3,}\b', clean_val)
                # Filter out permissible terms or IAST on first occurrence
                stray_words = [w for w in eng_words if w.lower() in ["noble", "good", "great", "godhead", "lord"]]
                if stray_words:
                    issues.append(f"Rule 5 [Stray English Word]: {k} contains untranslated English: {stray_words}")

    return {
        "lang_code": lang_code,
        "file": file_path.name,
        "clean": len(issues) == 0,
        "issues": issues
    }

def main():
    parser = argparse.ArgumentParser(description="Scan Bhagavatam translations for subtle semantic anti-patterns")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str

    files = list(chapter_dir.glob("*_base.json"))
    print(f"[INFO] Scanning {len(files)} language JSON files for subtle semantic glitches...")

    clean_count = 0
    flagged_count = 0

    for f in sorted(files):
        code = f.stem.replace("_base", "")
        res = scan_language_file(code, f)
        if res["clean"]:
            clean_count += 1
        else:
            flagged_count += 1
            print(f"\n[FLAGGED] {res['file']} ({len(res['issues'])} issues):")
            for iss in res["issues"]:
                print(f"  * {iss}")

    print(f"\n[SCAN SUMMARY] Clean: {clean_count}, Flagged with Anti-Patterns: {flagged_count}, Total: {len(files)}")

if __name__ == "__main__":
    main()
