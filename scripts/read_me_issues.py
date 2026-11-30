# -*- coding: utf-8 -*-
import json
from pathlib import Path

langs = ["fa", "ur", "he", "tr", "az", "uz", "kk", "ky", "tg", "ps", "ckb", "ku-Latn"]
audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")

for code in langs:
    p = audit_dir / f"proofread_sk1_ch01_{code}.json"
    if p.exists():
        d = json.load(open(p, encoding="utf-8"))
        issues = d.get("issues", [])
        print(f"=== {d.get('language')} ({code}) | Score: {d.get('score')} | Status: {d.get('status')} | Issues: {len(issues)} ===")
        print(f"Summary: {d.get('summary')}")
        for iss in issues:
            print(f"  * [{iss.get('verse')}] \"{iss.get('error')}\" -> \"{iss.get('fix')}\" ({iss.get('short_note')})")
        print()
