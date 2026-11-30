# -*- coding: utf-8 -*-
import json
from pathlib import Path

json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def patch(code, key, old_s, new_s):
    p = json_dir / f"{code}_base.json"
    d = json.load(open(p, encoding="utf-8"))
    d["translate"][key] = d["translate"][key].replace(old_s, new_s)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{code}] Patched {key}")

patch("sv", "v10_translation", "är människan välsignad med endast en kort livslängd", "har människan endast en kort livslängd")
patch("sv", "v10_translation", "O ädle sage,", "O ädle vise,")
patch("da", "v10_translation", "er menneskene velsignet med kun en kort levetid", "har menneskene kun en kort levetid")
patch("el", "v10_translation", "οι άνθρωποι είναι ευλογημένοι με μικρή μόνο διάρκεια ζωής", "οι άνθρωποι έχουν μόνο μικρή διάρκεια ζωής")
