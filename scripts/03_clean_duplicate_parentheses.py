# -*- coding: utf-8 -*-
"""
03_clean_duplicate_parentheses.py
Post-processor for Srimad Bhagavatam language JSONs.
1. Removes redundant identical parenthetical duplicates in Latin-script languages:
   e.g. 'Shaunaka (Shaunaka)' -> 'Shaunaka'
2. For non-Latin languages with IAST guides (Arabic, Cyrillic, etc.):
   Retains parenthetical phonetic guides e.g. 'Сута (Sūta)' only on the FIRST occurrence
   in the chapter, cleaning subsequent occurrences to pure native text.

Usage:
  python scripts/03_clean_duplicate_parentheses.py --skandha 1 --chapter 1 --lang ru
  python scripts/03_clean_duplicate_parentheses.py --skandha 1 --chapter 1 --all-langs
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

def clean_identical_duplicates(text: str) -> tuple[str, list]:
    """Removes identical parenthetical text e.g. 'Subala (Subala)' -> 'Subala'."""
    if not text:
        return text, []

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

def process_chapter_file(file_path: Path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    translations = data.get("translate", {})
    seen_parentheticals = set()
    total_cleaned = 0

    # Sort keys so v1, v2... process chronologically
    def key_sort_order(k):
        if k.startswith("v") and "_" in k:
            num = k[1:].split("_")[0]
            if num.isdigit():
                return int(num)
        return 0

    sorted_keys = sorted(translations.keys(), key=key_sort_order)

    for key in sorted_keys:
        val = translations[key]
        if not isinstance(val, str):
            continue

        # Step 1: Remove identical Latin duplicates
        val, removed = clean_identical_duplicates(val)
        total_cleaned += len(removed)

        # Step 2: Deduplicate repeated non-Latin parentheticals across chapter
        def repl(match):
            nonlocal total_cleaned
            full_match = match.group(0)
            inner = match.group(1).strip()
            # If this bracket looks like an IAST/English transliteration (contains Latin characters)
            if re.search(r'[A-Za-zāīūṛṝḷḹśṣṭḍṇṅñṁḥ]', inner):
                if inner.lower() in seen_parentheticals:
                    total_cleaned += 1
                    return ""  # Remove repeated occurrence
                else:
                    seen_parentheticals.add(inner.lower())
                    return full_match  # Keep first occurrence
            return full_match

        val = re.sub(r'\s*\(([^)]+)\)', repl, val)
        translations[key] = val

    data["translate"] = translations
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"[{file_path.name}] Cleaned {total_cleaned} duplicate/redundant parentheses.")

def main():
    parser = argparse.ArgumentParser(description="Clean duplicate and redundant parentheses from base JSONs")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default=None, help="Specific language code")
    parser.add_argument("--all-langs", action="store_true", help="Process all language JSONs in chapter")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str

    if not chapter_dir.exists():
        print(f"[ERROR] Chapter directory not found: {chapter_dir}")
        return

    if args.lang:
        target_file = chapter_dir / f"{args.lang}_base.json"
        if target_file.exists():
            process_chapter_file(target_file)
        else:
            print(f"[ERROR] File not found: {target_file}")
    elif args.all_langs:
        for f in chapter_dir.glob("*_base.json"):
            if f.name == "en_base.json":
                continue
            process_chapter_file(f)
    else:
        print("Please specify --lang <code> or --all-langs")

if __name__ == "__main__":
    main()
