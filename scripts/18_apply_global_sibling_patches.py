#!/usr/bin/env python3
"""Validate and surgically merge Stage G4 global family sibling patches into src/jsons/sk<S>/."""

import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "config" / "language_cards"
FAMILIES_PATH = ROOT / "config" / "global_pivot_families.json"


def _is_word_char(ch: str) -> bool:
    return ch.isalnum() or ch == "_" or unicodedata.category(ch) in ("Mn", "Mc")


def _has_whole_word_ban(text: str, ban: str) -> bool:
    if not ban:
        return False
    for m in re.finditer(re.escape(ban), text, re.IGNORECASE):
        s, e = m.start(), m.end()
        if s > 0 and _is_word_char(text[s - 1]):
            continue
        if e < len(text) and _is_word_char(text[e]):
            continue
        return True
    return False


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
    if script_group != "non_indian_non_latin_iast" and ("(" in text or ")" in text):
        errs.append("unpermitted_parens")
    if script_group == "indian_pure_native" and re.search(r"[A-Za-z]", text):
        errs.append("latin_in_indian")
    for ban in hard_bans:
        if _has_whole_word_ban(text, ban):
            errs.append(f"hard_ban:{ban}")
    return errs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--langs", nargs="*")
    parser.add_argument("--track", choices=["all", "global", "indian"], default="all")
    args = parser.parse_args()

    sk = f"sk{args.skandha}"
    jsons_dir = ROOT / "src" / "jsons" / sk
    stage_g = ROOT / "dist_audit" / sk / "stage_g"
    in_dir = stage_g / "sibling_in"
    out_dir = stage_g / "sibling_out"

    cfg = json.loads(FAMILIES_PATH.read_text(encoding="utf-8"))
    families = [f for f in cfg["families"] if args.track == "all" or f.get("track", "global") == args.track]
    all_sibs = [s for fam in families for s in fam["siblings"]]
    langs = args.langs if args.langs else all_sibs

    missing = []
    invalid = {}
    valid = {}

    for lang in langs:
        pp = out_dir / f"{lang}.json"
        if not pp.exists():
            missing.append(lang)
            continue
        try:
            data = json.loads(pp.read_text(encoding="utf-8"))
        except Exception as e:
            invalid[lang] = [f"json_error: {e}"]
            continue
        if not isinstance(data, dict):
            invalid[lang] = ["root_not_object"]
            continue

        in_bundle = json.loads((in_dir / f"{lang}.json").read_text(encoding="utf-8"))
        allowed_ids = {x["id"] for x in in_bundle.get("spot_checks", [])}
        card = json.loads((CARDS_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        sg = card.get("script_group", "")
        bans = card.get("global_hard_bans", [])

        errs = []
        unknown = sorted(set(data.keys()) - allowed_ids)
        if unknown:
            errs.append(f"unknown_ids({len(unknown)}): {unknown[:5]}")
        for item_id, text in data.items():
            if item_id not in allowed_ids:
                continue
            b_errs = check_text_bans(text, sg, bans)
            if b_errs:
                errs.append(f"{item_id}: {','.join(b_errs)}")

        if errs:
            invalid[lang] = errs
        else:
            valid[lang] = data

    print(f"Checked {len(langs)} sibling langs: valid={len(valid)}, missing={len(missing)}, invalid={len(invalid)}")
    if missing:
        print(f"  Missing ({len(missing)}): {missing}")
    if invalid:
        for lg, es in sorted(invalid.items()):
            print(f"  INVALID {lg}: {es[:5]}")

    if args.apply and valid:
        total_applied = 0
        for lang, data in sorted(valid.items()):
            by_ch = {}
            for item_id, text in data.items():
                ch, key = item_id.split(":", 1)
                by_ch.setdefault(ch, {})[key] = text
            for ch, kv in sorted(by_ch.items()):
                fpath = jsons_dir / ch / f"{lang}_base.json"
                doc = json.loads(fpath.read_text(encoding="utf-8"))
                modified = False
                for key, val in kv.items():
                    if doc["translate"].get(key) != val:
                        doc["translate"][key] = val
                        modified = True
                        total_applied += 1
                if modified:
                    fpath.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"APPLIED {total_applied} sibling fixes across {len(valid)} languages!")


if __name__ == "__main__":
    main()
