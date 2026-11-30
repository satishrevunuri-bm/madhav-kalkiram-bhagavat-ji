# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
files = sorted(audit_dir.glob("proofread_sk1_ch01_*.json"))
print(f"Found {len(files)} completed proofread files:\n")

for f in files:
    d = json.load(open(f, encoding="utf-8"))
    lang = d.get("language", "?")
    code = d.get("lang_code", "?")
    score = d.get("score", "N/A")
    status = d.get("status", "?")
    issues = d.get("issues", [])
    summary = d.get("summary", "")
    print(f"=== {lang} ({code}) | Score: {score} | Status: {status} | Issues: {len(issues)} ===")
    print(f"Summary: {summary}")
    for iss in issues:
        v = iss.get("verse", "")
        err = iss.get("error", "")
        fix = iss.get("fix", "")
        print(f"  * [{v}] \"{err}\" -> \"{fix}\"")
    print()
