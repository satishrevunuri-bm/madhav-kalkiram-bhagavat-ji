# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
batch5_langs = [
    "sr", "gd", "ca", "af", "hy", "lt", "gl", "be", "sq", "sk", "mk", "yi",
    "cy", "lv", "sl", "co", "bg", "fy", "bs", "et", "la", "eo", "mt", "hr",
    "ka", "eu", "lb", "is"
]

for c in batch5_langs:
    p = audit_dir / f"proofread_sk1_ch01_{c}.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        print(f"=== {d.get('language')} ({c}) | Score: {d.get('score')} | Issues: {len(d.get('issues', []))} ===")
        issues = d.get("issues", [])
        for i in issues:
            err = i.get('error', '')
            fix = i.get('fix', '')
            if len(err) > 60: err = err[:57] + '...'
            if len(fix) > 60: fix = fix[:57] + '...'
            print(f"  * [{i.get('verse')}] \"{err}\" -> \"{fix}\" ({i.get('short_note')})")
        print()
