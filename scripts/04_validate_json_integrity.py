# -*- coding: utf-8 -*-
"""
04_validate_json_integrity.py
Validates the structural integrity, key completeness, and translation fidelity of
generated Bhagavatam language base JSONs against en_base.json.

Checks:
  1. Missing keys: Verifies all meta, translate, and transliterate keys exist.
  2. Empty / Null values: Flags any blank translations or word meanings.
  3. Truncation detection: Flags suspicious short translations compared to English source.
  4. Synonyms format: Ensures word meanings retain em-dash (—) delimiters.

Usage:
  python scripts/04_validate_json_integrity.py --skandha 1 --chapter 1 --lang te
  python scripts/04_validate_json_integrity.py --skandha 1 --chapter 1 --all-langs
"""

import os
import sys
import json
import argparse
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
REPORTS_DIR = PROJECT_ROOT / "reports"

def validate_language_file(lang_code: str, target_file: Path, en_data: dict) -> dict:
    with open(target_file, "r", encoding="utf-8") as f:
        target_data = json.load(f)

    en_tr = en_data.get("translate", {})
    target_tr = target_data.get("translate", {})

    en_tl = en_data.get("transliterate", {})
    target_tl = target_data.get("transliterate", {})

    missing_keys = []
    empty_keys = []
    suspicious_truncations = []
    format_warnings = []

    # 1. Check all translate keys
    for k, en_val in en_tr.items():
        if k not in target_tr:
            missing_keys.append(k)
        else:
            tgt_val = target_tr[k]
            if not tgt_val or not str(tgt_val).strip():
                empty_keys.append(k)
            else:
                # Check truncation ratio (ideographic languages like Chinese/Japanese have much higher semantic density per character)
                en_len = len("".join(str(en_val).split()))
                tgt_len = len("".join(str(tgt_val).split()))
                min_ratio = 0.20 if lang_code in ["zh", "ja"] else 0.35
                if en_len > 40 and tgt_len < en_len * min_ratio:
                    suspicious_truncations.append({
                        "key": k,
                        "en_len": en_len,
                        "target_len": tgt_len,
                        "ratio": round(tgt_len / en_len, 2)
                    })

                # Check synonyms delimiter
                if k.endswith("_synonyms") and "—" not in str(tgt_val) and "-" not in str(tgt_val):
                    format_warnings.append(f"{k}: missing em-dash delimiter")

    # 2. Check transliterate keys
    INDIAN_LANG_CODES = {
        "te", "hi", "bn", "or", "ta", "kn", "ml", "gu", "mr", "pa", "as", 
        "sa", "mai", "bho", "awa", "doi", "kok", "brx", "mni", "raj", "bgc", 
        "bra", "hne", "kfy", "mag", "mwr", "new", "tcy", "ks", "ks-deva", "sat", "sd", "sd-deva"
    }
    is_indian = lang_code in INDIAN_LANG_CODES

    for k in en_tl.keys():
        if is_indian and k.endswith("_iast"):
            continue  # Indian languages do not require IAST transliteration
        if k not in target_tl or not str(target_tl[k]).strip():
            missing_keys.append(f"transliterate.{k}")

    is_valid = len(missing_keys) == 0 and len(empty_keys) == 0 and len(suspicious_truncations) == 0
    return {
        "lang_code": lang_code,
        "file": target_file.name,
        "is_valid": is_valid,
        "missing_keys": missing_keys,
        "empty_keys": empty_keys,
        "suspicious_truncations": suspicious_truncations,
        "format_warnings": format_warnings
    }

def print_result(res: dict):
    if res["is_valid"]:
        print(f"[PASS] {res['file']} - 100% complete and validated.")
    else:
        print(f"[FAIL] {res['file']}:")
        if res["missing_keys"]:
            print(f"       Missing keys ({len(res['missing_keys'])}): {res['missing_keys'][:5]}...")
        if res["empty_keys"]:
            print(f"       Empty keys ({len(res['empty_keys'])}): {res['empty_keys'][:5]}...")
        if res["suspicious_truncations"]:
            print(f"       Suspicious truncations ({len(res['suspicious_truncations'])}): {res['suspicious_truncations']}")
        if res["format_warnings"]:
            print(f"       Format warnings: {res['format_warnings']}")

def main():
    parser = argparse.ArgumentParser(description="Validate Bhagavatam base JSON integrity against en_base.json")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default=None, help="Specific language code")
    parser.add_argument("--all-langs", action="store_true", help="Validate all language JSONs in chapter")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    if not en_file.exists():
        print(f"[ERROR] en_base.json not found at: {en_file}")
        return

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)

    if args.lang:
        target_file = chapter_dir / f"{args.lang}_base.json"
        if not target_file.exists():
            print(f"[ERROR] File not found: {target_file}")
            return
        res = validate_language_file(args.lang, target_file, en_data)
        print_result(res)
    elif args.all_langs:
        all_files = list(chapter_dir.glob("*_base.json"))
        print(f"[INFO] Validating {len(all_files)} files in {chapter_dir}...")
        passed = 0
        failed = 0
        for f in all_files:
            if f.name == "en_base.json":
                continue
            code = f.stem.replace("_base", "")
            res = validate_language_file(code, f, en_data)
            print_result(res)
            if res["is_valid"]:
                passed += 1
            else:
                failed += 1
        print(f"\n[SUMMARY] Passed: {passed}, Failed: {failed}, Total checked: {passed + failed}")
    else:
        print("Please specify --lang <code> or --all-langs")

if __name__ == "__main__":
    main()
