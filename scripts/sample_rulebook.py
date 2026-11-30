# -*- coding: utf-8 -*-
import json

rulebook = json.load(open("madhav-kalkiram-bhagavat-ji/config/languages-rule-book.json", encoding="utf-8"))

samples = ["hi", "ta", "kn", "ml", "bn", "or", "mr", "gu", "pa", "ru", "ro", "he", "ur", "sw", "zu", "lb", "doi"]

for c in samples:
    if c in rulebook:
        print(f"==================== {c.upper()} ====================")
        print(rulebook[c].strip())
        print()
