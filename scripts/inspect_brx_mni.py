# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
for c in ["brx", "mni"]:
    p = audit_dir / f"proofread_sk1_ch01_{c}.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        print(f"=== {d.get('language')} ({c}) | Score: {d.get('score')} | Status: {d.get('status')} | Issues: {len(d.get('issues', []))} ===")
        print(f"Summary: {d.get('summary')}")
        for i in d.get("issues", [])[:8]:
            err = i.get('error', '')
            fix = i.get('fix', '')
            if len(err) > 60: err = err[:57] + '...'
            if len(fix) > 60: fix = fix[:57] + '...'
            print(f"  [{i.get('verse')}] \"{err}\" -> \"{fix}\" ({i.get('short_note')})")
        if len(d.get("issues", [])) > 8:
            print(f"  ... and {len(d.get('issues', [])) - 8} more issues")
        print()
