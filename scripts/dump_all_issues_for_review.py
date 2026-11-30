# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

for f in sorted(audit_dir.glob("proofread_sk1_ch01_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    code = d.get("lang_code")
    score = d.get("score")
    status = d.get("status")
    issues = d.get("issues", [])
    
    if code in ["ar", "en"]: # ar already reviewed
        continue
        
    print(f"\n================================================================================")
    print(f"LANGUAGE: {d.get('language')} ({code}) | Score: {score} | Status: {status} | Issues: {len(issues)}")
    print(f"Summary: {d.get('summary')}")
    print(f"================================================================================")
    
    base_file = json_dir / f"{code}_base.json"
    tr = {}
    if base_file.exists():
        tr = json.load(open(base_file, encoding="utf-8")).get("translate", {})
        
    for idx, iss in enumerate(issues, 1):
        v = iss.get("verse")
        err = iss.get("error")
        fix = iss.get("fix")
        note = iss.get("short_note", "")
        context = tr.get(v, "")
        print(f"[{idx}] Verse: {v} | Category/Note: {note}")
        print(f"    Current: '{err}'")
        print(f"    Fix:     '{fix}'")
        # print snippet of context
        if err in context:
            start = max(0, context.find(err) - 30)
            end = min(len(context), context.find(err) + len(err) + 30)
            print(f"    Context: ...{context[start:end]}...")
        print()
