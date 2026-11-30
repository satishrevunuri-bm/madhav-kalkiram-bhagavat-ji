# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

for f in sorted(audit_dir.glob("proofread_sk1_ch01_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    code = d.get("lang_code")
    base_file = json_dir / f"{code}_base.json"
    if not base_file.exists():
        print(f"MISSING {base_file}")
        continue
    base = json.load(open(base_file, encoding="utf-8"))
    tr = base.get("translate", {})
    issues = d.get("issues", [])
    print(f"=== Testing {code} ({len(issues)} issues) ===")
    for iss in issues:
        v = iss.get("verse")
        err = iss.get("error")
        fix = iss.get("fix")
        val = tr.get(v, "")
        found = err in val
        print(f"  [{v}] exact match in text? {found}")
        if not found:
            print(f"    ERR:  '{err}'")
            print(f"    TEXT: '{val}'")
print("\nDone check.")
