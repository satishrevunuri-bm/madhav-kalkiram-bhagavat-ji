# -*- coding: utf-8 -*-
import json
from pathlib import Path

# Check eu v1
eu = json.load(open("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01/eu_base.json", encoding="utf-8"))
eu_audit = json.load(open("madhav-kalkiram-bhagavat-ji/dist_audit/proofread_sk1_ch01_eu.json", encoding="utf-8"))
v1_text = eu["translate"]["v1_translation"]
for iss in eu_audit["issues"]:
    if iss["verse"] == "v1_translation":
        err = iss["error"]
        print("EU v1 err:", repr(err))
        print("In text?", err in v1_text)

# Check ga v2
ga = json.load(open("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01/ga_base.json", encoding="utf-8"))
ga_audit = json.load(open("madhav-kalkiram-bhagavat-ji/dist_audit/proofread_sk1_ch01_ga.json", encoding="utf-8"))
v2_text = ga["translate"]["v2_translation"]
for iss in ga_audit["issues"]:
    if iss["verse"] == "v2_translation":
        err = iss["error"]
        print("GA v2 err:", repr(err))
        print("In text?", err in v2_text)

# Check zh v23
zh = json.load(open("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01/zh_base.json", encoding="utf-8"))
zh_audit = json.load(open("madhav-kalkiram-bhagavat-ji/dist_audit/proofread_sk1_ch01_zh.json", encoding="utf-8"))
v23_text = zh["translate"]["v23_translation"]
for iss in zh_audit["issues"]:
    if iss["verse"] == "v23_translation":
        err = iss["error"]
        print("ZH v23 err:", repr(err))
        print("In text?", err in v23_text)
