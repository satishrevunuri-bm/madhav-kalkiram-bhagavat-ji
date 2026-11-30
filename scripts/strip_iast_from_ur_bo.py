# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path

langs = ["ur", "bo"]
base_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")
iast_paren_pattern = re.compile(r"\s*\([a-zA-Z\u0100-\u024F\u1E00-\u1EFF\s\-',]+\)")

for code in langs:
    p = base_dir / f"{code}_base.json"
    d = json.load(open(p, encoding="utf-8"))
    tr = d.get("translate", {})
    
    modified = 0
    for key, text in tr.items():
        if not (key.endswith("_translation") or key in ["chapter_title", "chapter_intro", "colophon_translation"]):
            continue
        if iast_paren_pattern.search(text):
            cleaned = iast_paren_pattern.sub("", text)
            cleaned = re.sub(r" +", " ", cleaned)
            tr[key] = cleaned
            modified += 1
            
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
        
    print(f"[{code.upper()}] Cleaned {modified} fields of redundant IAST brackets.")
