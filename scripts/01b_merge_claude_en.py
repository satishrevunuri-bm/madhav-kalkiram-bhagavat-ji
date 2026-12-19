#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
01b_merge_claude_en.py
Validates Claude's meta+translate draft JSONs and merges canonical transliterate
from src/sanskrit_raw/sk<S>/ch<CC>_transliterate.json into src/jsons/sk<S>/ch<CC>/en_base.json.

Usage:
  python scripts/01b_merge_claude_en.py --skandha 7 --chapters 7 8 9 10 11 12 13 14 15 --draft-dir <dir>
"""

import argparse
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
RAW_ROOT = PROJECT_ROOT / "src" / "sanskrit_raw"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"


def validate_and_merge(sk: int, ch: int, draft_path: Path) -> bool:
    if not draft_path.exists():
        print(f"  [MISS] Sk{sk} Ch{ch:02d}: draft not found at {draft_path}")
        return False

    draft = json.loads(draft_path.read_text(encoding="utf-8"))
    raw_path = RAW_ROOT / f"sk{sk}" / f"ch{ch:02d}_transliterate.json"
    raw = json.loads(raw_path.read_text(encoding="utf-8"))

    meta = draft.get("meta", {})
    tr = draft.get("translate", {})
    translit = raw["transliterate"]

    # If draft supplied any extra/missing transliterate keys (e.g. gap verse), merge them
    if "transliterate_patch" in draft and isinstance(draft["transliterate_patch"], dict):
        translit = {**translit, **draft["transliterate_patch"]}

    # Sort transliterate keys in canonical verse order
    v_nums = sorted(
        int(re.match(r"^v(\d+)_sanskrit$", k).group(1))
        for k in translit if re.match(r"^v(\d+)_sanskrit$", k)
    )
    ordered_translit = {}
    for v in v_nums:
        ordered_translit[f"v{v}_sanskrit"] = translit[f"v{v}_sanskrit"]
        ordered_translit[f"v{v}_iast"] = translit[f"v{v}_iast"]

    # Validate translate keys and cleanliness
    errors = []
    for v in v_nums:
        vk = f"v{v}_translation"
        if vk not in tr or not tr[vk].strip():
            errors.append(f"missing {vk}")
    for k, val in tr.items():
        if not isinstance(val, str):
            continue
        if "(" in val or ")" in val:
            errors.append(f"{k} contains parentheses")
        if "—" in val:
            errors.append(f"{k} contains em-dash")
        if " / " in val:
            errors.append(f"{k} contains ' / '")
        if "*" in val:
            errors.append(f"{k} contains asterisk")
        if "..." in val:
            errors.append(f"{k} contains ellipsis")

    if errors:
        print(f"  [FAIL] Sk{sk} Ch{ch:02d}: {len(errors)} error(s): {errors[:5]}")
        return False

    meta["total_verses"] = len(v_nums)
    merged = {
        "meta": meta,
        "translate": tr,
        "transliterate": ordered_translit,
    }
    out_path = JSONS_ROOT / f"sk{sk}" / f"ch{ch:02d}" / "en_base.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(merged, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"  [OK]   Sk{sk} Ch{ch:02d}: {len(v_nums)} verses -> {out_path}")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skandha", type=int, required=True)
    ap.add_argument("--chapters", nargs="+", type=int, required=True)
    ap.add_argument("--draft-dir", type=Path, required=True)
    args = ap.parse_args()

    ok = 0
    for ch in args.chapters:
        draft = args.draft_dir / f"sk{args.skandha}_ch{ch:02d}_en_draft.json"
        if validate_and_merge(args.skandha, ch, draft):
            ok += 1
    print(f"\nMerged {ok}/{len(args.chapters)} chapters cleanly.")
    if ok != len(args.chapters):
        sys.exit(1)


if __name__ == "__main__":
    main()
