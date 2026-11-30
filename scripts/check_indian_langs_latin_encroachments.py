# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

# All Indian / Subcontinental languages (excluding Mizo which natively uses Latin script)
indian_langs = [
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "bo", "kok", "brx", "mni",
    "si", "ne", "sat", "ur", "ks", "sd"
]

base_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

# Regex to match any Latin letter (ASCII + Extended Latin / IAST diacritics)
latin_regex = re.compile(r"[a-zA-Z\u0100-\u024F\u1E00-\u1EFF]+")

findings = []

for code in indian_langs:
    p = base_dir / f"{code}_base.json"
    if not p.exists():
        print(f"Missing file: {p}")
        continue
    
    data = json.load(open(p, encoding="utf-8"))
    tr = data.get("translate", {})
    
    for key, text in tr.items():
        if not isinstance(text, str):
            continue
        # Only check translations, intro, title, colophon (skip synonyms/devanagari if any)
        if not (key.endswith("_translation") or key in ["chapter_title", "chapter_intro", "colophon_translation"]):
            continue
            
        matches = latin_regex.findall(text)
        if matches:
            findings.append({
                "lang": code,
                "key": key,
                "matches": matches,
                "text_snippet": text[:150]
            })

print(f"Total Indian languages scanned: {len(indian_langs)}")
print(f"Total findings with Latin/IAST/English intrusions: {len(findings)}\n")

for f in findings:
    print(f"[{f['lang'].upper()}] in '{f['key']}':")
    print(f"  Found Latin tokens: {set(f['matches'])}")
    # Find exact contexts in text
    for m in set(f['matches']):
        idx = f['text_snippet'].find(m)
        if idx != -1:
            start = max(0, idx - 25)
            end = min(len(f['text_snippet']), idx + len(m) + 25)
            print(f"  Context: ...{f['text_snippet'][start:end]}...")
    print("-" * 60)
