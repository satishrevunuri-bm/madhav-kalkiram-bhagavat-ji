# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

langs = ["ne", "gbm", "si"]
base_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

# Pattern to find parenthetical Roman/IAST terms: e.g. (Naimiṣāraṇya), (Śrī Kṛṣṇa), (Dharma)
iast_paren_pattern = re.compile(r"\s*\([a-zA-Z\u0100-\u024F\u1E00-\u1EFF\s\-',]+\)")

for code in langs:
    p = base_dir / f"{code}_base.json"
    d = json.load(open(p, encoding="utf-8"))
    tr = d.get("translate", {})
    
    print(f"\n==================== {code.upper()} ====================")
    for key, text in tr.items():
        if not (key.endswith("_translation") or key in ["chapter_title", "chapter_intro", "colophon_translation"]):
            continue
        matches = iast_paren_pattern.findall(text)
        if matches:
            print(f"[{key}]:")
            for m in matches:
                print(f"   Remove: '{m}'")
            # Show preview
            cleaned = iast_paren_pattern.sub("", text)
            print(f"   PREVIEW: {cleaned[:100]}...")
