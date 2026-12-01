# -*- coding: utf-8 -*-
"""
13_apply_proofread_fixes.py
Applies verified, surgical proofreading fixes from dist_audit/proofread_sk1_ch01_{lang}.json
directly into src/jsons/sk1/ch{chapter}/{lang}_base.json.

Safety Features:
- Exact and punctuation-tolerant substring matching.
- Automatically cleans double spaces if terms are deleted.
- Preserves all other keys, transliterations, and metadata intact.
- Supports --dry-run for safe previews.

Usage:
  python scripts/13_apply_proofread_fixes.py --skandha 1 --chapter 1 --langs te,ru,es,zh,zu,sat
  python scripts/13_apply_proofread_fixes.py --skandha 1 --chapter 1 --all-audited
"""

import os
import sys
import json
import re
import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
JSONS_ROOT = SRC_DIR / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"

def normalize_text_match(err: str, text: str):
    if not err:
        return None
    if err in text:
        return err
    # Punctuation variations (Chinese / CJK commas)
    err_punct = err.replace("，", "、").replace("、", "，")
    if err_punct in text:
        return err_punct
    # Try stripping outer punctuation
    err_strip = err.strip("，、, .")
    if err_strip and err_strip in text:
        return err_strip
    # Specific known phonetic typos
    if "urrarekin" in err and "urarekin" in text:
        alt = err.replace("urrarekin", "urarekin")
        if alt in text:
            return alt
    return None

def clean_spacing(text: str) -> str:
    # Collapse multiple spaces into single space, but preserve newlines
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        l = re.sub(r"[ \t]+", " ", line).strip()
        # Clean double commas produced by deletions
        l = l.replace("、、", "、").replace("，，", "，").replace(",,", ",")
        l = l.replace("、，", "、").replace("，、", "，")
        cleaned_lines.append(l)
    return "\n".join(cleaned_lines)

NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am", "el"
}

def is_protected_iast_term(lang_code: str, err: str, fix: str) -> bool:
    # Only protect parenthetical Sanskrit/IAST terms on Non-Indian Non-Latin languages
    if lang_code not in NON_INDIAN_NON_LATIN_CODES:
        return False
    if fix.strip() == "":
        s = err.strip()
        if (s.startswith("(") and s.endswith(")")) or (s.startswith("（") and s.endswith("）")):
            inner = s[1:-1].strip()
            iast_chars = set("āīūṛṝḷḹēōṃṁḥñṅṇṭḍśṣ")
            if any(c in iast_chars for c in inner.lower()):
                return True
            known_sanskrit = {
                "naimiṣāraṇya", "naimisaranya", "śaunaka", "saunaka", "sūta", "suta",
                "gosvāmī", "goswami", "vyāsa", "vyasa", "bādarāyaṇa", "badarayana",
                "kṛṣṇa", "krishna", "hari", "vāsudeva", "vasudeva", "dharma", "gaṅgā",
                "ganga", "om", "oṁ", "yajna", "yajña", "bhāgavata", "bhagavata",
                "bhagavān", "bhagavan", "vedas", "veda", "avataras", "avatāra",
                "adhokṣaja", "adhoksaja", "viṣṇu", "vishnu", "brahmā", "brahma", "śiva", "shiva"
            }
            if any(w in inner.lower() for w in known_sanskrit):
                return True
    return False

def apply_fixes_for_language(lang_code: str, skandha: int, chapter: int, dry_run: bool = False) -> dict:
    ch_str = f"ch{chapter:02d}"
    chapter_audit_dir = DIST_AUDIT_DIR / f"sk{skandha}" / ch_str
    audit_file = chapter_audit_dir / f"proofread_sk{skandha}_{ch_str}_{lang_code}.json"
    base_file = JSONS_ROOT / f"sk{skandha}" / ch_str / f"{lang_code}_base.json"

    if not audit_file.exists():
        logger.warning(f"[{lang_code}] No audit scorecard found at: {audit_file}")
        return {"status": "NO_AUDIT"}
    if not base_file.exists():
        logger.warning(f"[{lang_code}] Base file not found at: {base_file}")
        return {"status": "NO_BASE_FILE"}

    with open(audit_file, "r", encoding="utf-8") as f:
        audit_data = json.load(f)
    with open(base_file, "r", encoding="utf-8") as f:
        base_data = json.load(f)

    issues = audit_data.get("issues", [])
    if not issues:
        logger.info(f"[{lang_code}] No issues to fix (Score: {audit_data.get('score')}).")
        return {"status": "NO_ISSUES", "applied": 0, "total": 0}

    tr = base_data.get("translate", {})
    applied_count = 0
    skipped_count = 0

    for iss in issues:
        v = iss.get("verse")
        err = iss.get("error", "")
        fix = iss.get("fix", "")
        note = iss.get("short_note", "")

        orig_val = tr.get(v)
        if orig_val is None:
            # Check other sections just in case
            if v in base_data.get("meta", {}):
                orig_val = base_data["meta"][v]
                target_dict = base_data["meta"]
            else:
                logger.warning(f"[{lang_code}] Key {v} not found in base JSON.")
                skipped_count += 1
                continue
        else:
            target_dict = tr

        if is_protected_iast_term(lang_code, err, fix):
            logger.warning(f"[{lang_code}][{v}] BLOCKED attempt to delete protected Sanskrit/IAST term: '{err}'")
            skipped_count += 1
            continue

        matched_err = normalize_text_match(err, orig_val)
        if matched_err:
            # Skip if fix is already present verbatim (idempotency guard for IAST insertions)
            if fix and fix in orig_val and matched_err in fix:
                logger.info(f"[{lang_code}][{v}] Already applied, skipping: '{fix}'")
                continue
            new_val = orig_val.replace(matched_err, fix, 1)
            new_val = clean_spacing(new_val)
            target_dict[v] = new_val
            applied_count += 1
            logger.info(f"[{lang_code}][{v}] Applied: '{matched_err}' -> '{fix}' ({note})")
        else:
            logger.warning(f"[{lang_code}][{v}] Unmatched error string: '{err}'")
            skipped_count += 1

    if not dry_run and applied_count > 0:
        with open(base_file, "w", encoding="utf-8") as f:
            json.dump(base_data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        logger.info(f"[{lang_code}] Saved {applied_count} fixes to {base_file.name}")

    return {
        "status": "APPLIED" if applied_count > 0 else "NO_CHANGES",
        "applied": applied_count,
        "skipped": skipped_count,
        "total": len(issues)
    }

def main():
    parser = argparse.ArgumentParser(description="Apply spiritual proofreading fixes to base JSONs.")
    parser.add_argument("--skandha", type=int, default=1, help="Canto/Skandha number (default: 1)")
    parser.add_argument("--chapter", type=int, default=2, help="Chapter number (default: 2)")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-audited", action="store_true", help="Apply fixes for all existing audit scorecards")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying files")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_audit_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str
    if args.langs:
        lang_codes = [c.strip() for c in args.langs.split(",") if c.strip()]
    elif args.all_audited:
        audit_files = sorted(chapter_audit_dir.glob(f"proofread_sk{args.skandha}_{ch_str}_*.json"))
        lang_codes = [f.stem.replace(f"proofread_sk{args.skandha}_{ch_str}_", "") for f in audit_files]
    else:
        logger.error("Please specify --langs or --all-audited")
        sys.exit(1)

    mode_str = "[DRY-RUN] " if args.dry_run else ""
    logger.info(f"{mode_str}Applying proofread fixes for {len(lang_codes)} languages...")

    summary = []
    for code in lang_codes:
        res = apply_fixes_for_language(code, args.skandha, args.chapter, args.dry_run)
        summary.append((code, res.get("status"), res.get("applied", 0), res.get("total", 0)))

    print("\n" + "=" * 60)
    print(f"{mode_str}SUMMARY OF APPLIED PROOFREAD FIXES")
    print("=" * 60)
    print(f"{'LANG':<8} | {'STATUS':<12} | {'APPLIED':<8} | {'TOTAL':<8}")
    print("-" * 60)
    for code, status, app, tot in summary:
        print(f"{code:<8} | {status:<12} | {app:<8} | {tot:<8}")
    print("=" * 60)

if __name__ == "__main__":
    main()
