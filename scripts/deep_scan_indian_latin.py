# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

indian_langs = [
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "bo", "kok", "brx", "mni",
    "si", "ne", "sat", "ur", "ks", "sd"
]

base_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")
latin_regex = re.compile(r"[a-zA-Z\u0100-\u024F\u1E00-\u1EFF]+")

report = {}

for code in indian_langs:
    p = base_dir / f"{code}_base.json"
    if not p.exists(): continue
    d = json.load(open(p, encoding="utf-8"))
    tr = d.get("translate", {})
    
    code_items = []
    for key, text in tr.items():
        if not (key.endswith("_translation") or key in ["chapter_title", "chapter_intro", "colophon_translation"]):
            continue
        
        # Find all parenthetical Latin tokens or standalone Latin words
        # E.g. (Sākṣāt Parabrahma), (realm), etc.
        matches = list(re.finditer(r"\(?[a-zA-Z\u0100-\u024F\u1E00-\u1EFF\s\-',]+\)?", text))
        for m in matches:
            tok = m.group(0).strip()
            # Filter out non-alphabetic matches
            if any(c.isalpha() for c in tok):
                # Get snippet
                start = max(0, m.start() - 20)
                end = min(len(text), m.end() + 20)
                snip = text[start:end]
                code_items.append((key, tok, snip))
                
    if code_items:
        report[code] = code_items

print(f"=== SUMMARY: {len(report)} of {len(indian_langs)} Indian languages have Latin characters ===")
for code, items in report.items():
    print(f"\n--- {code.upper()} ({len(items)} occurrences) ---")
    for key, tok, snip in items:
        print(f"  [{key}] '{tok}' in context: ...{snip}...")
