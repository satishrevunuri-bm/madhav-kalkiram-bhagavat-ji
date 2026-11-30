# -*- coding: utf-8 -*-
"""
update_canto_badge_and_v1_invocation.py
1. Strips '(Adhikara-lila)' / parenthetical text from canto_badge across all 130 languages.
2. Adds 'Om Namo Bhagavate Vasudevaya' invocation to Verse 1 Sanskrit/Devanagari shloka.
"""
import os
import re
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
JSONS_DIR = BASE_DIR / "src" / "jsons" / "sk1" / "ch01"

NATIVE_INVOCATIONS = {
    "te": "ఓం నమో భగవతే వాసుదేవాయ ॥\n",
    "ta": "ஓம் நமோ பகவதே வாஸுதேவாய ॥\n",
    "kn": "ಓಂ ನಮೋ ಭಗವತೇ ವಾಸುದೇವಾಯ ॥\n",
    "ml": "ഓം നമോ ഭഗവതേ വാസുദേവായ ॥\n",
    "bn": "ওঁ নমো ভগবতে বাসুদেবায় ॥\n",
    "as": "ওঁ নমো ভগৱতে বাসুদেৱায় ॥\n",
    "or": "ଓଁ ନମୋ ଭଗବତେ ବାସୁଦେବାୟ ॥\n",
    "gu": "ૐ નમો ભગવતે વાસુદેવાય ॥\n",
    "pa": "ੴ ਨਮੋ ਭਗਵਤੇ ਵਾਸੁਦੇਵਾਯ ॥\n",
    "tcy": "ಓಂ ನಮೋ ಭಗವತೇ ವಾಸುದೇವಾಯ ॥\n",
    "sat": "ᱚᱢ ᱱᱚᱢᱳ ᱵᱷᱚᱜᱚᱵᱚᱛᱮ ᱵᱟᱥᱩᱫᱮᱵᱟᱭ ॥\n",
    "sd": "اوم نمو بھگوتے واسودیواے ॥\n",
}
DEVANAGARI_INVOCATION = "ॐ नमो भगवते वासुदेवाय ॥\n"

def main():
    json_files = sorted(JSONS_DIR.glob("*_base.json"))
    print(f"Processing {len(json_files)} language JSON files...")
    
    updated_badges = 0
    updated_v1_sanskrit = 0
    updated_v1_devanagari = 0

    for fpath in json_files:
        lang_code = fpath.stem.replace("_base", "")
        with open(fpath, "r", encoding="utf-8") as f:
            data = json.load(f)

        tr = data.get("translate", {})
        tl = data.get("transliterate", {})

        # 1. Clean canto_badge: Remove parenthetical expression like (Adhikāra-līlā)
        if "canto_badge" in tr:
            old_badge = tr["canto_badge"]
            new_badge = re.sub(r'\s*\([^)]*\)', '', old_badge).strip()
            if new_badge != old_badge:
                tr["canto_badge"] = new_badge
                updated_badges += 1

        # 2. Add invocation to v1_sanskrit
        if "v1_sanskrit" in tl:
            sanskrit_text = tl["v1_sanskrit"].strip()
            expected_invocation = NATIVE_INVOCATIONS.get(lang_code, DEVANAGARI_INVOCATION)
            
            # Check if text already has the invocation
            cleaned_expected = expected_invocation.replace("॥", "").replace("\n", "").strip()
            if cleaned_expected not in sanskrit_text:
                tl["v1_sanskrit"] = expected_invocation + sanskrit_text
                updated_v1_sanskrit += 1
            else:
                # Ensure it has the proper danda and newline separator if it was lacking
                if not sanskrit_text.startswith(expected_invocation):
                    # Replace existing plain line
                    first_line = sanskrit_text.split("\n")[0]
                    rest = "\n".join(sanskrit_text.split("\n")[1:])
                    tl["v1_sanskrit"] = expected_invocation + rest
                    updated_v1_sanskrit += 1

        # 3. Add invocation to v1_devanagari (for Indian languages that maintain a Devanagari block)
        if "v1_devanagari" in tl and tl["v1_devanagari"]:
            deva_text = tl["v1_devanagari"].strip()
            if "ॐ नमो भगवते वासुदेवाय" not in deva_text:
                tl["v1_devanagari"] = DEVANAGARI_INVOCATION + deva_text
                updated_v1_devanagari += 1

        # Save back
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"Done! Updated canto_badges: {updated_badges}, v1_sanskrit: {updated_v1_sanskrit}, v1_devanagari: {updated_v1_devanagari}")

if __name__ == "__main__":
    main()
