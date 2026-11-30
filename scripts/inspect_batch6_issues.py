# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
batch6_langs = [
    "am", "yo", "tl", "ceb", "mi", "hmn", "fil", "su", "ny", "mn",
    "lo", "my", "jv", "ha", "mg", "sm", "xh", "so", "st", "sw",
    "sat", "lus", "ht", "haw", "ig", "sn"
]

for c in batch6_langs:
    p = audit_dir / f"proofread_sk1_ch01_{c}.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        print(f"=== {d.get('language')} ({c}) | Score: {d.get('score')} | Issues: {len(d.get('issues', []))} ===")
        issues = d.get("issues", [])
        for i in issues[:5]:
            err = i.get('error', '')
            fix = i.get('fix', '')
            if len(err) > 60: err = err[:57] + '...'
            if len(fix) > 60: fix = fix[:57] + '...'
            print(f"  * [{i.get('verse')}] \"{err}\" -> \"{fix}\" ({i.get('short_note')})")
        if len(issues) > 5:
            print(f"  ... and {len(issues) - 5} more issues")
        print()
