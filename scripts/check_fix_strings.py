# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")

for f in sorted(audit_dir.glob("proofread_sk1_ch01_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    code = d.get("lang_code")
    for iss in d.get("issues", []):
        v = iss.get("verse")
        err = iss.get("error")
        fix = iss.get("fix")
        print(f"[{code}][{v}]")
        print(f"   ERR: '{err}'")
        print(f"   FIX: '{fix}'")
