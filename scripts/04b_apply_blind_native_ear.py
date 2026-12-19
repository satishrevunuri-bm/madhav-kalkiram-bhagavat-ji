# -*- coding: utf-8 -*-
"""
04b_apply_blind_native_ear.py — Validated Applier + Audit Logger for Stage 2B.

Validates exact-substring surgical patches (`count == 1`, zero `—`, zero `" / "`,
zero unpermitted `()`, zero `global_hard_bans`, zero Latin in Indian scripts),
flags verse-level `>=35%` shrink for manual audit review (applied, not omitted),
applies them to `src/jsons/sk<S>/ch<CC>/<lang>_base.json`, and appends every applied
patch to `dist_audit/sk<S>/native_ear_audit_log.json`.

Usage:
  python scripts/04b_apply_blind_native_ear.py --skandha 1 --patch-dir <dir>
  python scripts/04b_apply_blind_native_ear.py --skandha 1 --patch-dir <dir> --dry-run
"""

import argparse
import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
CARDS_DIR = PROJECT_ROOT / "config" / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT = PROJECT_ROOT / "dist_audit"

INDIAN_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur",
}


def validate_patch(lang: str, script_group: str, hard_bans: list[str], cur: str, target: str, repl: str) -> str | None:
    if not target or not repl:
        return "empty_target_or_replacement"
    if target == repl:
        return "noop"
    cnt = cur.count(target)
    if cnt == 0:
        return "target_not_found"
    if cnt > 1:
        return f"target_not_unique({cnt})"
    if "—" in repl or " / " in repl or "..." in repl or "*" in repl:
        return "forbidden_punctuation"
    if script_group != "non_indian_non_latin_iast" and ("(" in repl or ")" in repl):
        return "unpermitted_parens"
    if lang in INDIAN_CODES and re.search(r"[A-Za-z]", repl):
        return "latin_in_indian"
    low = repl.lower()
    for ban in hard_bans:
        if ban and ban.lower() in low and ban.lower() not in target.lower():
            return f"hard_ban({ban})"
    return None


def main() -> None:
    ap = argparse.ArgumentParser(description="Validate & apply Stage 2B blind native-ear patches.")
    ap.add_argument("--skandha", type=int, required=True)
    ap.add_argument("--patch-dir", type=Path, required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    log_path = DIST_AUDIT / f"sk{args.skandha}" / "native_ear_audit_log.json"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    audit_log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []

    applied = skipped = files_touched = 0
    for pf in sorted(args.patch_dir.glob("*.json")):
        raw = json.loads(pf.read_text(encoding="utf-8"))
        # Expect filename `<lang>_ch<CC>.json` or `ch<CC>_<lang>.json`, or `{"chCC": [...]}`
        lang = pf.stem.split("_")[0]
        if lang.startswith("ch"):
            lang = pf.stem.split("_", 1)[1]
        card = json.loads((CARDS_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        sg = card.get("script_group", "")
        bans = card.get("global_hard_bans", [])

        for ch_key, patches in raw.items():
            if not re.match(r"^ch\d+$", ch_key) or not isinstance(patches, list):
                continue
            ch_num = int(ch_key[2:])
            target_file = JSONS_ROOT / f"sk{args.skandha}" / f"ch{ch_num:02d}" / f"{lang}_base.json"
            if not target_file.exists():
                continue
            data = json.loads(target_file.read_text(encoding="utf-8"))
            tr = data.get("translate", {})
            changed = False
            for p in patches:
                key, tgt, rep = p.get("key", ""), p.get("target", ""), p.get("replacement", "")
                if key not in tr or key == "colophon_translation":
                    skipped += 1
                    continue
                err = validate_patch(lang, sg, bans, tr[key], tgt, rep)
                if err:
                    print(f"  [SKIP] {ch_key} {lang} {key}: {err}")
                    skipped += 1
                    continue
                new_val = tr[key].replace(tgt, rep, 1)
                verse_shrink = round((len(tr[key]) - len(new_val)) / max(1, len(tr[key])) * 100, 1)
                needs_review = verse_shrink >= 35.0
                if needs_review:
                    print(f"  [REVIEW] {ch_key} {lang} {key}: verse_shrink={verse_shrink}% (>=35%)")
                tr[key] = new_val
                changed = True
                applied += 1
                entry = {
                    "skandha": args.skandha,
                    "chapter": ch_num,
                    "lang": lang,
                    "key": key,
                    "old_substring": tgt,
                    "new_substring": rep,
                    "reason": p.get("reason", ""),
                }
                if needs_review:
                    entry["needs_shrink_review"] = True
                    entry["verse_shrink_pct"] = verse_shrink
                audit_log.append(entry)
            if changed and not args.dry_run:
                target_file.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                files_touched += 1

    if not args.dry_run:
        log_path.write_text(json.dumps(audit_log, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Applied {applied} patches across {files_touched} files (skipped {skipped}). Log: {log_path}")


if __name__ == "__main__":
    main()
