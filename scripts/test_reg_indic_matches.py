# -*- coding: utf-8 -*-
import json
from pathlib import Path

base_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

checks = [
    ("doi", "v16_translation", "कलि युग दे सारे मल्लें गी धोई दिंदी ऐ"),
    ("doi", "v17_translation", "प्लीज असेंगी उंदा वर्णन करो"),
    ("doi", "chapter_intro", "नैमिषारण्य दे जंगलै च"),
    ("doi", "v4_translation", "नैमिषारण्य दे पवित्र जंगल च"),
    ("kfy", "v23_translation", "प्राय टेल अस"),
    ("kok", "v23_translation", "प्राय टेल अस"),
    ("gbm", "v3_translation", "exalted"),
    ("gbm", "v23_translation", "प्राय टेल अस"),
    ("ks", "v4_translation", "बेख़बर"),
    ("ks", "v23_translation", "प्राय टेल अस"),
    ("ks-deva", "v4_translation", "बेख़बर"),
    ("sd-deva", "v4_translation", "बेख़बर भगवान विष्णु"),
    ("sd", "v17_translation", "درويشن"),
    ("bgc", "v2_translation", "इब उस परम वास्तविकता का खुलासा हो सै"),
    ("bgc", "v17_translation", "भगवान् अपनी दिव्य कलाएं किस तरियां प्रकट करैं सैं।"),
    ("bra", "v13_translation", "जीव-जंतुअन"),
    ("ne", "v10_translation", "मानव प्राणीहरूलाई छोटो आयु मात्र प्राप्त छ।"),
    ("tcy", "v1_translation", "ಆ ಪರಮ ಸತ್ಯದ, ಪರಮ ಸತ್ಯದ ವೈಯಕ್ತಿಕ ಮೂರ್ತರೂಪದ ಮಿತ್ತ್ ಯಾನ್ ಧ್ಯಾನ ಮಲ್ಪುವೆ."),
    ("si", "chapter_intro", "(sacred Vedic sacrifice for universal welfare)"),
    ("si", "v10_translation", "මිනිසුන්ට ලැබී ඇත්තේ කෙටි ආයු කාලයකි."),
]

for lang, key, target in checks:
    p = base_dir / f"{lang}_base.json"
    if not p.exists():
        print(f"MISSING FILE: {p}")
        continue
    data = json.load(open(p, encoding="utf-8"))
    tr = data.get("translate", {})
    val = tr.get(key, "")
    found = target in val
    print(f"[{'OK' if found else 'FAIL'}] {lang} {key}: '{target[:30]}...' in text")
    if not found:
        print(f"   ACTUAL: {val[:80]}...")
