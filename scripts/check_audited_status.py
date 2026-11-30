# -*- coding: utf-8 -*-
import json
from pathlib import Path

langs_file = Path("madhav-kalkiram-bhagavat-ji/config/languages.json")
audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")

with open(langs_file, "r", encoding="utf-8") as f:
    languages = json.load(f)

audited = []
not_audited = []

if isinstance(languages, dict):
    lang_items = languages.items()
else:
    lang_items = [(x["code"], x.get("name", x["code"])) for x in languages]

for code, name in lang_items:
    p = audit_dir / f"proofread_sk1_ch01_{code}.json"
    if p.exists():
        audited.append(code)
    else:
        not_audited.append(code)

print(f"Total languages: {len(languages)}")
print(f"Audited ({len(audited)}): {', '.join(audited)}")
print(f"\nNot Audited ({len(not_audited)}): {', '.join(not_audited)}")
