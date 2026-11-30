# -*- coding: utf-8 -*-
import json
from pathlib import Path

json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def inspect(code, keys):
    p = json_dir / f"{code}_base.json"
    d = json.load(open(p, encoding="utf-8"))["translate"]
    print(f"=== {code.upper()} ===")
    for k in keys:
        print(f"{k}: {repr(d.get(k))}")
    print()

inspect("ar", ["v1_translation", "v10_translation"])
inspect("es", ["v12_translation"])
inspect("zh", ["v1_translation", "v23_translation"])
inspect("zu", ["v1_translation", "v14_translation", "v18_translation"])
