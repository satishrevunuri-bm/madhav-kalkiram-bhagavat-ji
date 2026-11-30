# -*- coding: utf-8 -*-
"""
11_normalize_all_shloka_numerals.py
Normalizes all regional script numerals in transliterated shlokas and translation badges
across all 130 language JSONs to unified Western numerals (0-9).
Matches the clean standard established in Telugu (e.g. ॥ 1 ॥ ... ॥ 23 ॥).
"""

import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons" / "sk1" / "ch01"

DIGIT_MAP = {
    # Devanagari (0x0966-0x096F)
    0x0966: '0', 0x0967: '1', 0x0968: '2', 0x0969: '3', 0x096A: '4',
    0x096B: '5', 0x096C: '6', 0x096D: '7', 0x096E: '8', 0x096F: '9',
    # Bengali (0x09E6-0x09EF)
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
    # Ol Chiki (0x1C40-0x1C49)
    0x1C40: '0', 0x1C41: '1', 0x1C42: '2', 0x1C43: '3', 0x1C44: '4',
    0x1C45: '5', 0x1C46: '6', 0x1C47: '7', 0x1C48: '8', 0x1C49: '9',
    # Arabic-Indic (0x0660-0x0669)
    0x0660: '0', 0x0661: '1', 0x0662: '2', 0x0663: '3', 0x0664: '4',
    0x0665: '5', 0x0666: '6', 0x0667: '7', 0x0668: '8', 0x0669: '9',
    # Eastern Arabic-Indic / Persian (0x06F0-0x06F9)
    0x06F0: '0', 0x06F1: '1', 0x06F2: '2', 0x06F3: '3', 0x06F4: '4',
    0x06F5: '5', 0x06F6: '6', 0x06F7: '7', 0x06F8: '8', 0x06F9: '9',
}

def normalize_text(text: str) -> str:
    return "".join(DIGIT_MAP.get(ord(c), c) for c in text)

def main():
    json_files = sorted(list(JSONS_DIR.glob("*_base.json")))
    print(f"[INFO] Normalizing shloka and badge numerals across {len(json_files)} JSON files...")

    total_modified_files = 0
    total_digits_converted = 0

    for jf in json_files:
        with open(jf, "r", encoding="utf-8") as f:
            data = json.load(f)

        modified = False
        digits_in_file = 0

        # 1. Normalize transliterate section (shlokas)
        tl = data.get("transliterate", {})
        for k, v in tl.items():
            if isinstance(v, str):
                new_v = normalize_text(v)
                if new_v != v:
                    digits_in_file += sum(1 for c in v if ord(c) in DIGIT_MAP)
                    tl[k] = new_v
                    modified = True

        # 2. Normalize translate section (badges, titles, colophons)
        tr = data.get("translate", {})
        for k, v in tr.items():
            if isinstance(v, str):
                new_v = normalize_text(v)
                if new_v != v:
                    digits_in_file += sum(1 for c in v if ord(c) in DIGIT_MAP)
                    tr[k] = new_v
                    modified = True

        if modified:
            with open(jf, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            total_modified_files += 1
            total_digits_converted += digits_in_file
            print(f"[UPDATED] {jf.name} - Converted {digits_in_file} regional numerals to Western digits.")

    print(f"\n[SUCCESS] Numeral normalization complete!")
    print(f"Total files updated: {total_modified_files}")
    print(f"Total regional digits converted: {total_digits_converted}")

if __name__ == "__main__":
    main()
