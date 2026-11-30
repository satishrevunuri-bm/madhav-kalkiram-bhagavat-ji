# -*- coding: utf-8 -*-
import json
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
for f in sorted(audit_dir.glob("proofread_sk1_ch01_*.json")):
    d = json.load(open(f, encoding="utf-8"))
    code = d.get("lang_code")
    for iss in d.get("issues", []):
        err = iss.get("error", "").strip()
        fix = iss.get("fix", "").strip()
        if (err.startswith("(") and err.endswith(")")) or fix == "":
            print(f"[{code}] {iss.get('verse')}: '{err}' -> '{fix}' ({iss.get('short_note')})")
print("Check completed.")
