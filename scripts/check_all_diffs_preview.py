# -*- coding: utf-8 -*-
import json
import difflib
from pathlib import Path

audit_dir = Path("madhav-kalkiram-bhagavat-ji/dist_audit")
json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def normalize_text_match(err, text):
    if err in text:
        return err
    # Punctuation variations
    err_punct = err.replace("，", "、").replace("、", "，")
    if err_punct in text:
        return err_punct
    # Try stripping leading/trailing punctuation
    err_strip = err.strip("，、, .")
    if err_strip in text:
        return err_strip
    # Specific known typo fixes:
    if "urrarekin" in err and "urarekin" in text:
        alt = err.replace("urrarekin", "urarekin")
        if alt in text:
            return alt
    return None

langs = ["ar", "es", "et", "eu", "ga", "hmn", "lv", "ru", "sat", "te", "yi", "zh", "zu"]

for lang in langs:
    audit_file = audit_dir / f"proofread_sk1_ch01_{lang}.json"
    base_file = json_dir / f"{lang}_base.json"
    if not audit_file.exists() or not base_file.exists():
        continue
    
    audit_data = json.load(open(audit_file, encoding="utf-8"))
    base_data = json.load(open(base_file, encoding="utf-8"))
    tr = base_data.get("translate", {})
    
    print(f"\n=======================================================")
    print(f"LANG: {lang.upper()} (Score: {audit_data.get('score')}) | Total Issues: {len(audit_data.get('issues', []))}")
    print(f"=======================================================")
    
    applied_count = 0
    for iss in audit_data.get("issues", []):
        v = iss.get("verse")
        err = iss.get("error")
        fix = iss.get("fix")
        note = iss.get("short_note", "")
        
        orig_val = tr.get(v, "")
        matched_err = normalize_text_match(err, orig_val)
        
        if matched_err:
            new_val = orig_val.replace(matched_err, fix)
            tr[v] = new_val
            applied_count += 1
            print(f"[{v}] ({note})")
            print(f"  [-] {repr(matched_err)}")
            print(f"  [+] {repr(fix)}")
        else:
            print(f"[UNMATCHED] [{v}] err: {repr(err)} in text: {repr(orig_val[:60])}...")
            
    print(f"Applied: {applied_count}/{len(audit_data.get('issues', []))}")
