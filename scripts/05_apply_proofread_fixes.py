# -*- coding: utf-8 -*-
"""
05_apply_proofread_fixes.py — Stage 3 of Śrīmad Bhāgavata Mahāpurāṇa Pipeline v3
Deterministic Guarded Fix Applier + Post-Fix Quality Gate Verification (Gates 1-10).

Safety Guards enforced on EVERY fix (`error_sentence` -> `fix_sentence`):
  1. Verbatim match guard: `error_sentence` must exist in `translate[key]`.
  2. No-op guard: `fix_sentence` must be non-empty and different from `error_sentence`.
  3. Truncation guard: `len(fix_sentence) >= 0.65 * len(error_sentence)`.
  4. Double punctuation / adjacent duplicate-word guard.
  5. Zero-Latin-in-Indian guard: Rejects any `[A-Za-z]` introduced into the 38 Indian languages.
  6. Global hard ban guard: Rejects any fix introducing a term from `global_hard_bans`.
  7. Chapter badge digits guard: Never alters numeric digits inside `chapter_badge`.

By default, processes ONLY `AUTO_APPLY` languages and quarantines `MANUAL_REVIEW` languages
until reviewed and approved (pass `--include-manual` after human approval).

Usage:
  python scripts/05_apply_proofread_fixes.py --skandha 1 --chapter 1 --langs te,bgc,ckb,ja,es
  python scripts/05_apply_proofread_fixes.py --skandha 1 --chapter 1 --all-langs --dry-run
"""

import re
import sys
import json
import argparse
import subprocess
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CARDS_DIR = PROJECT_ROOT / "config" / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"

INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

UNSPACED_SCRIPTS_LANGS = {"zh", "ja", "th", "lo", "my", "bo"}

def check_safety_guards(lang_code: str, key: str, current_val: str, err: str, fix: str, hard_bans: list) -> str | None:
    if not err or not fix:
        return "empty_error_or_fix"
    if err.strip() == fix.strip():
        return "noop_fix"
    if err not in current_val:
        return "error_sentence_not_found"
    if len(fix.strip()) < 0.65 * len(err.strip()):
        return f"truncation_risk({len(fix)}<{int(0.65*len(err))})"
    if any(p in fix for p in ("..", "।।", ",,")) and not any(p in err for p in ("..", "।।", ",,")):
        return "double_punctuation_introduced"
    if re.search(r"\b(\w+)\s+\1\b", fix, re.I) and not re.search(r"\b(\w+)\s+\1\b", err, re.I):
        return "adjacent_duplicate_word"
    if lang_code in INDIAN_SUBCONTINENTAL_CODES and re.search(r"[A-Za-z]", fix):
        return "latin_leak_in_indian"
    if key == "chapter_badge":
        if re.findall(r"\d+", err) != re.findall(r"\d+", fix):
            return "chapter_badge_digits_changed"

    fix_low = fix.lower()
    is_unspaced = lang_code in UNSPACED_SCRIPTS_LANGS
    for b in hard_bans:
        bl = b.strip().lower()
        if not bl:
            continue
        hit = (bl in fix_low) if (is_unspaced or any(ord(c) > 0x2E80 for c in bl)) else (
            re.search(rf"(?<!\w){re.escape(bl)}(?!\w)", fix_low) is not None
        )
        if hit:
            return f"introduces_hard_ban({b})"
    return None

def apply_fixes_for_lang(lang_code: str, skandha: int, chapter: int, include_manual: bool, dry_run: bool) -> dict:
    ch_str = f"ch{chapter:02d}"
    pr_file = DIST_AUDIT_DIR / f"sk{skandha}" / ch_str / "proofread_v3" / f"{lang_code}.json"
    tgt_file = JSONS_ROOT / f"sk{skandha}" / ch_str / f"{lang_code}_base.json"

    if not pr_file.exists() or not tgt_file.exists():
        return {"lang_code": lang_code, "status": "MISSING", "applied": 0, "rejected": []}

    pr = json.loads(pr_file.read_text(encoding="utf-8"))
    triage = pr.get("triage", "MANUAL_REVIEW")
    if triage == "PASS_CLEAN":
        return {"lang_code": lang_code, "status": "PASS_CLEAN", "applied": 0, "rejected": []}
    if triage == "MANUAL_REVIEW" and not include_manual:
        return {"lang_code": lang_code, "status": "QUARANTINED_MANUAL", "applied": 0, "rejected": []}

    card_path = CARDS_DIR / f"{lang_code}.json"
    hard_bans = json.loads(card_path.read_text(encoding="utf-8")).get("global_hard_bans", []) if card_path.exists() else []

    data = json.loads(tgt_file.read_text(encoding="utf-8"))
    tr = data.get("translate", {})

    all_items = (pr.get("grammar_tense_breaking") or []) + (pr.get("inverted_meaning") or [])
    applied = 0
    rejected = []

    for item in all_items:
        key = item.get("key", "")
        if key not in tr and f"{key}_translation" in tr:
            key = f"{key}_translation"
        err = item.get("error_sentence", "")
        fix = item.get("fix_sentence", "")
        if key not in tr or not isinstance(tr[key], str):
            rejected.append({"key": key, "reason": "missing_key"})
            continue

        # Allow 1-character trailing full-stop mismatch (e.g., CJK '。' vs Devanagari '।')
        matched_err = err
        matched_fix = fix
        if err not in tr[key] and err and err[-1] in ("。", ".", "।"):
            base_err = err[:-1]
            for alt_p in ("।", ".", "。"):
                if (base_err + alt_p) in tr[key]:
                    matched_err = base_err + alt_p
                    if fix and fix[-1] in ("。", ".", "।") and fix[-1] != alt_p:
                        matched_fix = fix[:-1] + alt_p
                    break

        guard_err = check_safety_guards(lang_code, key, tr[key], matched_err, matched_fix, hard_bans)
        if guard_err:
            rejected.append({"key": key, "reason": guard_err, "error_sentence": err[:80]})
            continue

        tr[key] = tr[key].replace(matched_err, matched_fix, 1)
        applied += 1

    if applied > 0 and not dry_run:
        data["translate"] = tr
        tgt_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {"lang_code": lang_code, "status": "APPLIED" if applied > 0 else "NO_CHANGES", "applied": applied, "rejected": rejected}

def main():
    parser = argparse.ArgumentParser(description="Stage 3 (Pipeline v3): Guarded Proofread Fix Applier + Re-Gate.")
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--chapter", type=int, default=1)
    parser.add_argument("--lang", type=str, default="")
    parser.add_argument("--langs", type=str, default="")
    parser.add_argument("--all-langs", action="store_true")
    parser.add_argument("--include-manual", action="store_true", help="Also apply fixes for MANUAL_REVIEW languages")
    parser.add_argument("--dry-run", action="store_true", help="Preview without modifying chapter JSONs")
    parser.add_argument("--skip-regate", action="store_true", help="Skip post-fix Stage 2A Gates 1-10 check")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    pr_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str / "proofread_v3"
    if args.langs:
        targets = [x.strip() for x in args.langs.split(",") if x.strip()]
    elif args.lang:
        targets = [args.lang.strip()]
    elif args.all_langs:
        targets = sorted(p.stem for p in pr_dir.glob("*.json"))
    else:
        raise ValueError("Specify --lang, --langs, or --all-langs")

    print(f"[STAGE 3 {'DRY-RUN' if args.dry_run else 'APPLY'}] Processing {len(targets)} languages (Sk{args.skandha} Ch{args.chapter})...\n")
    total_applied = 0
    total_rejected = 0
    quarantined = []

    for code in targets:
        res = apply_fixes_for_lang(code, args.skandha, args.chapter, args.include_manual, args.dry_run)
        total_applied += res["applied"]
        total_rejected += len(res["rejected"])
        if res["status"] == "QUARANTINED_MANUAL":
            quarantined.append(code)
            print(f"  [QUARANTINE] {code:8s} - MANUAL_REVIEW (skipped; pass --include-manual after review)")
        else:
            print(f"  [{res['status']:10s}] {code:8s} - applied={res['applied']}, rejected={len(res['rejected'])}")
            for rej in res["rejected"]:
                print(f"       ! REJECTED {rej['key']}: {rej['reason']}")

    print("\n" + "=" * 70)
    print(f"STAGE 3 SUMMARY: applied={total_applied} fixes | rejected={total_rejected} | quarantined={len(quarantined)} {quarantined}")
    print("=" * 70)

    if not args.dry_run and not args.skip_regate and targets:
        print("\nRe-running Stage 2A Quality Gates (Gates 1-10) on processed languages...")
        cmd = [
            sys.executable,
            str(SCRIPT_DIR / "03_run_quality_gates.py"),
            "--skandha", str(args.skandha),
            "--chapter", str(args.chapter),
            "--langs", ",".join(targets),
        ]
        subprocess.run(cmd, check=False)

if __name__ == "__main__":
    main()
