# -*- coding: utf-8 -*-
"""
09_run_chapter1_integrity_gates.py
Runs Gate 1, Gate 2, Gate 4, and Numeral Audits across all 130 language JSONs for Chapter 1.
"""

import os
import sys
import json
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons" / "sk1" / "ch01"

INDIC_SCRIPT_RANGES = {
    "hi": (0x0900, 0x097F, "Devanagari"),
    "mr": (0x0900, 0x097F, "Devanagari"),
    "ne": (0x0900, 0x097F, "Devanagari"),
    "sa": (0x0900, 0x097F, "Devanagari"),
    "bho": (0x0900, 0x097F, "Devanagari"),
    "awa": (0x0900, 0x097F, "Devanagari"),
    "bra": (0x0900, 0x097F, "Devanagari"),
    "mai": (0x0900, 0x097F, "Devanagari"),
    "mag": (0x0900, 0x097F, "Devanagari"),
    "hne": (0x0900, 0x097F, "Devanagari"),
    "bgc": (0x0900, 0x097F, "Devanagari"),
    "mwr": (0x0900, 0x097F, "Devanagari"),
    "raj": (0x0900, 0x097F, "Devanagari"),
    "doi": (0x0900, 0x097F, "Devanagari"),
    "kok": (0x0900, 0x097F, "Devanagari"),
    "ks-deva": (0x0900, 0x097F, "Devanagari"),
    "sd-deva": (0x0900, 0x097F, "Devanagari"),
    "new": (0x0900, 0x097F, "Devanagari"),
    "brx": (0x0900, 0x097F, "Devanagari"),
    "bn": (0x0980, 0x09FF, "Bengali"),
    "as": (0x0980, 0x09FF, "Assamese/Bengali"),
    "mni": (0x0980, 0x09FF, "Bengali-Manipuri"),
    "pa": (0x0A00, 0x0A7F, "Gurmukhi"),
    "gu": (0x0A80, 0x0AFF, "Gujarati"),
    "or": (0x0B00, 0x0B7F, "Odia"),
    "ta": (0x0B80, 0x0BFF, "Tamil"),
    "te": (0x0C00, 0x0C7F, "Telugu"),
    "kn": (0x0C80, 0x0CFF, "Kannada"),
    "tcy": (0x0C80, 0x0CFF, "Kannada-Tulu"),
    "ml": (0x0D00, 0x0D7F, "Malayalam"),
    "si": (0x0D80, 0x0DFF, "Sinhala"),
    "bo": (0x0F00, 0x0FFF, "Tibetan"),
    "sat": (0x1C50, 0x1C7F, "Ol Chiki"),
}

# Non-Latin languages (Serbian 'sr' is written in Latin script and excluded)
NON_LATIN_LANGS = {
    "hi", "te", "ta", "bn", "gu", "kn", "ml", "or", "pa", "as", "sa",
    "mr", "ne", "bho", "awa", "doi", "kok", "brx", "mni", "raj", "bgc",
    "bra", "hne", "kfy", "mag", "mwr", "new", "tcy", "ks", "ks-deva", "sat",
    "sd", "sd-deva", "ar", "fa", "ur", "ps", "ckb", "he", "yi", "ru", "uk",
    "be", "bg", "mk", "kk", "ky", "tg", "mn", "ka", "hy", "el", "am",
    "ti", "my", "th", "lo", "km", "zh", "ja", "ko"
}

SCRIPT_NUMERAL_RANGES = [
    (0x0966, 0x096F, "Devanagari"),
    (0x09E6, 0x09EF, "Bengali"),
    (0x0A66, 0x0A6F, "Gurmukhi"),
    (0x0AE6, 0x0AEF, "Gujarati"),
    (0x0B66, 0x0B6F, "Odia"),
    (0x0BE6, 0x0BEF, "Tamil"),
    (0x0C66, 0x0C6F, "Telugu"),
    (0x0CE6, 0x0CEF, "Kannada"),
    (0x0D66, 0x0D6F, "Malayalam"),
    (0x1C40, 0x1C49, "Ol Chiki"),
    (0x0660, 0x0669, "Arabic-Indic"),
    (0x06F0, 0x06F9, "Persian"),
]

def audit_file(file_path: Path):
    lang_code = file_path.stem.replace("_base", "")
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    tr = data.get("translate", {})
    tl = data.get("transliterate", {})
    findings = []

    # ----------------------------------------------------
    # GATE 1: Zero-English Stray Word Detector
    # ----------------------------------------------------
    if lang_code in NON_LATIN_LANGS:
        for k, text in tr.items():
            if isinstance(text, str) and (k.endswith("_translation") or k == "chapter_intro"):
                # Remove parenthetical IAST/English annotations e.g. (Oṁ), (Śrīmad-Bhāgavatam)
                clean_text = re.sub(r'\([^)]*\)', '', text)
                clean_text = re.sub(r'（[^）]*）', '', clean_text)
                clean_text = re.sub(r'<[^>]+>', '', clean_text)
                
                # Check for stray ASCII words >= 3 characters
                stray = re.findall(r'\b[A-Za-z]{3,}\b', clean_text)
                if stray:
                    findings.append({
                        "gate": "Gate 1 (Stray English)",
                        "key": k,
                        "details": f"Found untranslated English: {stray}"
                    })

    # ----------------------------------------------------
    # GATE 2: Sanskrit Script Purity Checker
    # ----------------------------------------------------
    # bo (Tibetan), mni (Manipuri), si (Sinhala) legitimately use authentic Devanagari for Sanskrit root shlokas
    if lang_code in INDIC_SCRIPT_RANGES and lang_code not in ["bo", "mni", "si"]:
        start_u, end_u, script_name = INDIC_SCRIPT_RANGES[lang_code]
        for k, text in tl.items():
            if "sanskrit" in k:
                rogue = []
                for c in text:
                    code = ord(c)
                    if 0x0900 <= code <= 0x0D7F:
                        if not (start_u <= code <= end_u or code in [0x0964, 0x0965, 0x093D, 0x200C, 0x200D]):
                            rogue.append((c, hex(code)))
                    elif 0x1C50 <= code <= 0x1C7F and lang_code != "sat":
                        rogue.append((c, hex(code)))
                    elif 0x0F00 <= code <= 0x0FFF and lang_code != "bo":
                        rogue.append((c, hex(code)))
                        
                if rogue:
                    findings.append({
                        "gate": "Gate 2 (Script Contamination)",
                        "key": k,
                        "details": f"Found {len(rogue)} rogue foreign Indic characters in {script_name} text: {rogue[:8]}"
                    })

    # ----------------------------------------------------
    # GATE 4: Punctuation & Parentheses Balancer
    # ----------------------------------------------------
    for k, text in tr.items():
        if isinstance(text, str) and (k.endswith("_translation") or k == "chapter_intro" or k.endswith("_synonyms")):
            open_p = text.count("(")
            close_p = text.count(")")
            if open_p != close_p:
                findings.append({
                    "gate": "Gate 4 (Unbalanced Parentheses)",
                    "key": k,
                    "details": f"Unbalanced '(': {open_p} vs ')': {close_p}"
                })
            open_cjk = text.count("（")
            close_cjk = text.count("）")
            if open_cjk != close_cjk:
                findings.append({
                    "gate": "Gate 4 (Unbalanced CJK Parentheses)",
                    "key": k,
                    "details": f"Unbalanced '（': {open_cjk} vs '）': {close_cjk}"
                })
            open_b = text.count("[")
            close_b = text.count("]")
            if open_b != close_b:
                findings.append({
                    "gate": "Gate 4 (Unbalanced Brackets)",
                    "key": k,
                    "details": f"Unbalanced '[': {open_b} vs ']': {close_b}"
                })

    # ----------------------------------------------------
    # NUMERAL AUDIT (Zero Regional Numerals: All unified to Western 0-9)
    # ----------------------------------------------------
    local_num_details = []
    c_badge = tr.get("chapter_badge", "")
    c_title = tr.get("chapter_title", "")
    
    # Check chapter_badge, chapter_title and transliterated shlokas
    for name, s in [("chapter_badge", c_badge), ("chapter_title", c_title)]:
        found_nums = []
        for c in s:
            code = ord(c)
            for r_start, r_end, script_label in SCRIPT_NUMERAL_RANGES:
                if r_start <= code <= r_end:
                    found_nums.append((c, script_label))
        if found_nums:
            local_num_details.append(f"{name} has non-Western numerals: {found_nums}")

    # Also audit shloka endings in transliterate
    for k, v in tl.items():
        if isinstance(v, str):
            found_nums = []
            for c in v:
                code = ord(c)
                for r_start, r_end, script_label in SCRIPT_NUMERAL_RANGES:
                    if r_start <= code <= r_end:
                        found_nums.append((c, script_label))
            if found_nums:
                local_num_details.append(f"{k} has non-Western numerals: {found_nums[:4]}")
            
    if local_num_details:
        findings.append({
            "gate": "Numeral Audit",
            "key": "shlokas/badges/title",
            "details": "; ".join(local_num_details[:3])
        })

    return {
        "lang_code": lang_code,
        "findings": findings
    }

def main():
    files = sorted(list(JSONS_DIR.glob("*_base.json")))
    print(f"[INFO] Auditing {len(files)} language JSON files for Chapter 1 through Gate 1, Gate 2, Gate 4 & Numeral Gates...\n")

    total_issues = 0
    flagged_files = 0

    for f in files:
        res = audit_file(f)
        if res["findings"]:
            flagged_files += 1
            print(f"=== {res['lang_code'].upper()} ({f.name}) ===")
            for item in res["findings"]:
                total_issues += 1
                print(f"  [{item['gate']}] {item['key']}: {item['details']}")
            print()

    print(f"==================================================")
    print(f"AUDIT SUMMARY: {len(files)} files checked.")
    print(f"Clean files: {len(files) - flagged_files}")
    print(f"Flagged files: {flagged_files}")
    print(f"Total findings: {total_issues}")
    print(f"==================================================")

if __name__ == "__main__":
    main()
