#!/usr/bin/env python3
"""Validate and surgically merge Stage A1C propagation patches into src/jsons/sk1/."""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "config" / "language_cards"


def check_text_bans(text: str, script_group: str, hard_bans: list[str]) -> list[str]:
    errs = []
    if not isinstance(text, str) or not text.strip():
        return ["empty_or_non_string"]
    if "—" in text:
        errs.append("em_dash")
    if " / " in text:
        errs.append("spaced_slash")
    if "*" in text:
        errs.append("asterisk")
    if "..." in text or "…" in text:
        errs.append("ellipsis")
    if script_group == "indian_pure_native" and re.search(r"[A-Za-z]", text):
        errs.append("latin_in_indian")
    if script_group != "non_indian_non_latin_iast" and ("(" in text or ")" in text):
        errs.append("unpermitted_parens")
    for ban in hard_bans:
        if ban and re.search(rf"(?<!\w){re.escape(ban)}(?!\w)", text):
            errs.append(f"hard_ban:{ban}")
    return errs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (e.g. 1..12)")
    parser.add_argument("--apply", action="store_true", help="Apply validated patches to src/jsons/sk<S>/")
    parser.add_argument("--langs", nargs="*", help="Optional subset of language codes")
    parser.add_argument("--queue", default="pending_129_propagation.json", help="Queue JSON filename relative to dist_audit/sk<S>/stage_a1")
    parser.add_argument("--out-dir", default="propagation_out", help="Patch directory relative to dist_audit/sk<S>/stage_a1")
    parser.add_argument("--summary", default="a1c_apply_summary.json", help="Summary JSON filename relative to dist_audit/sk<S>/stage_a1")
    args = parser.parse_args()
    sk = f"sk{args.skandha}"
    STAGE_DIR = ROOT / "dist_audit" / sk / "stage_a1"
    QUEUE_PATH = STAGE_DIR / args.queue
    JSONS_DIR = ROOT / "src" / "jsons" / sk
    OUT_DIR = STAGE_DIR / args.out_dir
    SUMMARY_PATH = STAGE_DIR / args.summary

    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8"))
    mandatory_ids = {f"{x['chapter']}:{x['key']}" for x in queue if x.get("scope") == "all_128_non_en_te"}
    spot_ids = {f"{x['chapter']}:{x['key']}" for x in queue if x.get("scope") == "spot_check_indian"}

    card_files = sorted(CARDS_DIR.glob("*.json"))
    all_langs = [p.stem for p in card_files if p.stem not in ("en", "te")]
    langs = args.langs if args.langs else all_langs

    missing_files = []
    invalid_langs = {}
    valid_patches = {}
    stats = {"mandatory_applied": 0, "spot_applied": 0, "unchanged_skipped": 0}

    for lang in langs:
        patch_path = OUT_DIR / f"{lang}.json"
        if not patch_path.exists():
            missing_files.append(lang)
            continue

        try:
            data = json.loads(patch_path.read_text(encoding="utf-8"))
        except Exception as e:
            invalid_langs[lang] = [f"json_parse_error: {e}"]
            continue

        if not isinstance(data, dict):
            invalid_langs[lang] = ["root_not_object"]
            continue

        card = json.loads((CARDS_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        script_group = card.get("script_group", "")
        hard_bans = card.get("global_hard_bans", [])
        allowed_ids = mandatory_ids | (spot_ids if script_group == "indian_pure_native" else set())

        errs = []
        missing_mandatory = sorted(mandatory_ids - set(data.keys()))
        if missing_mandatory:
            errs.append(f"missing_mandatory({len(missing_mandatory)}): {missing_mandatory[:5]}")

        unknown_ids = sorted(set(data.keys()) - allowed_ids)
        if unknown_ids:
            errs.append(f"unknown_ids({len(unknown_ids)}): {unknown_ids[:5]}")

        for item_id, text in data.items():
            if item_id not in allowed_ids:
                continue
            b_errs = check_text_bans(text, script_group, hard_bans)
            if b_errs:
                errs.append(f"{item_id}: {','.join(b_errs)}")

        if errs:
            invalid_langs[lang] = errs
        else:
            valid_patches[lang] = data

    print(f"Checked {len(langs)} langs: valid={len(valid_patches)}, missing={len(missing_files)}, invalid={len(invalid_langs)}")
    if missing_files:
        print(f"  Missing ({len(missing_files)}): {missing_files}")
    if invalid_langs:
        for lg, es in sorted(invalid_langs.items()):
            print(f"  INVALID {lg}: {es[:5]}")

    if args.apply and valid_patches:
        # Group updates by (lang, ch)
        applied_per_lang = {}
        for lang, data in sorted(valid_patches.items()):
            by_ch = {}
            for item_id, text in data.items():
                ch, key = item_id.split(":", 1)
                by_ch.setdefault(ch, {})[key] = text

            lang_changed = 0
            lang_spot = 0
            for ch, kv in sorted(by_ch.items()):
                fpath = JSONS_DIR / ch / f"{lang}_base.json"
                doc = json.loads(fpath.read_text(encoding="utf-8"))
                modified = False
                for key, new_val in kv.items():
                    old_val = doc["translate"].get(key)
                    if old_val != new_val:
                        doc["translate"][key] = new_val
                        modified = True
                        lang_changed += 1
                        if f"{ch}:{key}" in mandatory_ids:
                            stats["mandatory_applied"] += 1
                        else:
                            stats["spot_applied"] += 1
                            lang_spot += 1
                    else:
                        stats["unchanged_skipped"] += 1
                if modified:
                    fpath.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            applied_per_lang[lang] = {"total_changed": lang_changed, "spot_changed": lang_spot}

        summary = {
            "langs_applied": len(valid_patches),
            "missing_files": missing_files,
            "invalid_langs": invalid_langs,
            "stats": stats,
            "per_lang": applied_per_lang,
        }
        SUMMARY_PATH.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"APPLIED to {len(valid_patches)} langs! Stats: {stats}")
        print(f"Summary written to {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
