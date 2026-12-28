#!/usr/bin/env python3
"""Prepare compact single-file surgical propagation bundles for Stage A1C (128 non-EN/TE languages)."""

import argparse
import glob
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "config" / "language_cards"

# Trim pure UI/colophon fields from language card to save tokens while preserving all linguistic rules
DROP_CARD_KEYS = {
    "ui_labels",
    "ui_chrome",
    "colophon_template",
    "colophon_templates",
    "chapter_badge_template",
    "footer_labels",
}


def get_iast(en_data: dict, key: str) -> str:
    m = re.match(r"^v(\d+)_translation$", key)
    if not m:
        return ""
    vnum = m.group(1)
    trans = en_data.get("transliterate", {})
    for k in (f"v{vnum}", f"v{vnum}_iast", f"v{vnum}_transliteration", vnum):
        if k in trans and isinstance(trans[k], str):
            return trans[k]
    return ""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (e.g. 1..12)")
    parser.add_argument("--queue", default="pending_129_propagation.json", help="Queue JSON filename relative to dist_audit/sk<S>/stage_a1")
    parser.add_argument("--out-dir", default="propagation_in", help="Output directory relative to dist_audit/sk<S>/stage_a1")
    parser.add_argument("--include-gate9-bans", action="store_true", help="Also scan all Sk<S> chapters for Gate 9 global_hard_bans hits and bundle them in gate9_ban_fixes")
    args = parser.parse_args()
    sk = f"sk{args.skandha}"
    STAGE_DIR = ROOT / "dist_audit" / sk / "stage_a1"
    QUEUE_PATH = STAGE_DIR / args.queue
    JSONS_DIR = ROOT / "src" / "jsons" / sk
    OUT_DIR = STAGE_DIR / args.out_dir

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    queue = json.loads(QUEUE_PATH.read_text(encoding="utf-8")) if QUEUE_PATH.exists() else []
    mandatory_items = [x for x in queue if x.get("scope") == "all_128_non_en_te"]
    spot_items = [x for x in queue if x.get("scope") == "spot_check_indian"]
    mandatory_id_set = {f"{x['chapter']}:{x['key']}" for x in mandatory_items}

    # Cache EN base JSONs for chapters referenced in queue (or all chapters if scanning Gate 9)
    all_chapters = sorted(p.name for p in JSONS_DIR.iterdir() if p.is_dir() and p.name.startswith("ch"))
    chapters = all_chapters if args.include_gate9_bans else sorted({x["chapter"] for x in queue})
    en_cache = {}
    for ch in chapters:
        en_cache[ch] = json.loads((JSONS_DIR / ch / "en_base.json").read_text(encoding="utf-8"))

    # Discover all 128 target languages (all cards except en and te)
    card_files = sorted(CARDS_DIR.glob("*.json"))
    langs = [p.stem for p in card_files if p.stem not in ("en", "te")]

    indian_langs = []
    non_indian_langs = []
    sizes = []
    gate9_total_verses = 0
    gate9_langs_affected = 0

    for lang in langs:
        card_raw = json.loads((CARDS_DIR / f"{lang}.json").read_text(encoding="utf-8"))
        script_group = card_raw.get("script_group", "")
        lang_name = card_raw.get("language_name") or card_raw.get("name") or lang
        card_trimmed = {k: v for k, v in card_raw.items() if k not in DROP_CARD_KEYS}

        # Load only needed chapters for this lang
        lang_cache = {}
        for ch in chapters:
            p = JSONS_DIR / ch / f"{lang}_base.json"
            if not p.exists():
                raise FileNotFoundError(f"Missing {p}")
            lang_cache[ch] = json.loads(p.read_text(encoding="utf-8"))

        mandatory_bundle = []
        for item in mandatory_items:
            ch = item["chapter"]
            key = item["key"]
            mandatory_bundle.append({
                "id": f"{ch}:{key}",
                "en_old": item.get("en_old", ""),
                "en_new": item.get("en_new", en_cache[ch]["translate"][key]),
                "note": item.get("note", ""),
                "current": lang_cache[ch]["translate"][key],
            })

        bundle = {
            "lang": lang,
            "language": lang_name,
            "script_group": script_group,
            "card": card_trimmed,
            "mandatory_updates": mandatory_bundle,
        }

        if script_group == "indian_pure_native":
            indian_langs.append(lang)
            spot_bundle = []
            for item in spot_items:
                ch = item["chapter"]
                key = item["key"]
                spot_bundle.append({
                    "id": f"{ch}:{key}",
                    "en": en_cache[ch]["translate"][key],
                    "iast": get_iast(en_cache[ch], key),
                    "note": item.get("note", ""),
                    "current": lang_cache[ch]["translate"][key],
                })
            bundle["optional_spot_checks"] = spot_bundle
        else:
            non_indian_langs.append(lang)

        if args.include_gate9_bans:
            bans = [b for b in card_raw.get("global_hard_bans", []) if b]
            gate9_bundle = []
            if bans:
                ban_pats = [(b, re.compile(rf"(?<!\w){re.escape(b)}(?!\w)", re.IGNORECASE)) for b in bans]
                for ch in all_chapters:
                    tr_map = lang_cache[ch].get("translate", {})
                    for key, val in tr_map.items():
                        if not isinstance(val, str):
                            continue
                        if not (key in ("chapter_title", "chapter_intro") or key.endswith("_translation")):
                            continue
                        item_id = f"{ch}:{key}"
                        if item_id in mandatory_id_set:
                            continue
                        matched = [b for b, pat in ban_pats if pat.search(val)]
                        if matched:
                            gate9_bundle.append({
                                "id": item_id,
                                "matched_bans": matched,
                                "en": en_cache[ch]["translate"].get(key, ""),
                                "current": val,
                            })
            if gate9_bundle:
                bundle["gate9_ban_fixes"] = gate9_bundle
                gate9_total_verses += len(gate9_bundle)
                gate9_langs_affected += 1

        out_path = OUT_DIR / f"{lang}.json"
        text = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
        out_path.write_text(text, encoding="utf-8")
        sizes.append((lang, len(text)))

    avg_kb = sum(s for _, s in sizes) / len(sizes) / 1024
    max_lang, max_b = max(sizes, key=lambda x: x[1])
    min_lang, min_b = min(sizes, key=lambda x: x[1])
    print(f"Prepared {len(langs)} bundles in {OUT_DIR}")
    print(f"  Indian ({len(mandatory_items)} mandatory + {len(spot_items)} spot-check): {len(indian_langs)} -> {indian_langs}")
    print(f"  Non-Indian ({len(mandatory_items)} mandatory only):        {len(non_indian_langs)}")
    if args.include_gate9_bans:
        print(f"  Gate 9 hard-ban fixes bundled: {gate9_total_verses} verses across {gate9_langs_affected} languages")
    print(f"  Bundle size: avg={avg_kb:.1f} KB, min={min_b/1024:.1f} KB ({min_lang}), max={max_b/1024:.1f} KB ({max_lang})")


if __name__ == "__main__":
    main()
