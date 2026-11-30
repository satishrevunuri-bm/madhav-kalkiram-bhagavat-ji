# -*- coding: utf-8 -*-
import json
from pathlib import Path

json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def patch_file(code, replacements):
    p = json_dir / f"{code}_base.json"
    data = json.load(open(p, encoding="utf-8"))
    tr = data["translate"]
    
    count = 0
    for key, old_s, new_s in replacements:
        if key in tr and old_s in tr[key]:
            tr[key] = tr[key].replace(old_s, new_s)
            print(f"[{code}][{key}] Replaced: '{old_s}' -> '{new_s}'")
            count += 1
        else:
            print(f"[FAILED] [{code}][{key}] Could not find: '{old_s}'")
            
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{code}] Successfully saved {count} replacements.\n")

# 1. Arabic
patch_file("ar", [
    ("v1_translation", "نقدم تحياتنا الخاشعة", "نقدم سجودنا المتواضع"),
    ("v10_translation", "يُمنح البشر عمرًا قصيرًا فقط", "يمتلك البشر عمرًا قصيرًا فقط")
])

# 2. Spanish
patch_file("es", [
    ("v12_translation", "nació de Vasudeva", "apareció de Vasudeva")
])

# 3. Chinese
patch_file("zh", [
    ("v1_translation", "——我们冥想那至高无上的真理。", "——我们冥想那至高无上的真理 (Sākṣāt Parabrahma)。"),
    ("v23_translation", "這位所有瑜伽的至尊主宰、神聖智慧與虔誠的保護者、達爾瑪 的神聖盾牌", "這位所有瑜伽的至尊主宰、達爾瑪 的神聖盾牌")
])

# 4. Zulu
patch_file("zu", [
    ("v1_translation", "njengokukhohlisa kwamanzi okucwebezelayo esihlabathini sogwadule", "njengesisibuko-manzi esicwebezelayo esihlabathini sogwadule"),
    ("v1_translation", "inkohliso yomhlaba", "inkohliso yendawo yonke"),
    ("v14_translation", "ukwesaba uqobo lwakho", "ukwesaba uqobo lwaso"),
    ("v18_translation", "yezimo ezingaphezu kwezwe", "zokuzalwa Kwakhe okungaphezu kwezwe")
])
print("All curated fixes applied successfully.")
