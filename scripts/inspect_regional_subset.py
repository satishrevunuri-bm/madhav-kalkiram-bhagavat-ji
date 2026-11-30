# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
codes = ["si", "ks", "sd", "mag", "sd-deva", "ks-deva", "gbm", "bo", "kok"]

for c in codes:
    p = audit_dir / f"proofread_sk1_ch01_{c}.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        print(f"*** {d.get('language')} ({c}) | Score: {d.get('score')} | Status: {d.get('status')} ***")
        issues = d.get("issues", [])
        for i in issues[:6]: # show up to 6
            err = i.get('error', '')
            fix = i.get('fix', '')
            if len(err) > 60: err = err[:57] + '...'
            if len(fix) > 60: fix = fix[:57] + '...'
            print(f"  [{i.get('verse')}] \"{err}\" -> \"{fix}\" ({i.get('short_note')})")
        if len(issues) > 6:
            print(f"  ... and {len(issues) - 6} more issues")
        print()
