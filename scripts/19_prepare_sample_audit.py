#!/usr/bin/env python3
"""
19_prepare_sample_audit.py — Zero-token deterministic bundler for 128-language
top-10%-longest-shloka 5-axis Pravacanakarta diagnostic audit.

Splits a Skandha's sampled items into two balanced chapter halves (H1 and H2)
so all 128 non-EN/TE languages can be audited in two quota-safe waves.

Usage:
  python scripts/19_prepare_sample_audit.py --skandha 1
"""

import argparse
import glob
import json
import math
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_KEEP_KEYS = (
    "lang_code",
    "language",
    "script_group",
    "core_sacred_glossary",
    "global_hard_bans",
    "honorific_notes",
    "register_notes",
    "script_rules",
    "notes",
)


def load_families():
    fam_path = ROOT / "config" / "global_pivot_families.json"
    with open(fam_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    lang_meta = {}
    for fam in data["families"]:
        track = fam["track"]
        fid = fam["id"]
        fname = fam["name"]
        pivot = fam["pivot"]
        if pivot not in data.get("a1_covered_languages", []):
            lang_meta[pivot] = {
                "lang": pivot,
                "track": track,
                "family_id": fid,
                "family_name": fname,
                "pivot": pivot,
                "role": "pivot",
            }
        for sib in fam["siblings"]:
            lang_meta[sib] = {
                "lang": sib,
                "track": track,
                "family_id": fid,
                "family_name": fname,
                "pivot": pivot,
                "role": "sibling",
            }
    return lang_meta


def load_compact_card(lang: str) -> dict:
    card_path = ROOT / "config" / "language_cards" / f"{lang}.json"
    with open(card_path, "r", encoding="utf-8") as f:
        card = json.load(f)
    return {k: card[k] for k in CARD_KEEP_KEYS if k in card}


def get_verse_numbers(translate_dict: dict) -> list[int]:
    nums = []
    for k in translate_dict:
        m = re.fullmatch(r"v(\d+)_translation", k)
        if m:
            nums.append(int(m.group(1)))
    return sorted(nums)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--pct", type=float, default=0.10, help="Top fraction of longest verses per chapter (rounded up)")
    parser.add_argument("--h1-max-ch", type=int, default=None, help="Last chapter included in H1 (defaults to ceil(total_ch/2))")
    args = parser.parse_args()

    sk = args.skandha
    sk_dir = ROOT / "src" / "jsons" / f"sk{sk}"
    ch_dirs = sorted(
        [d for d in sk_dir.iterdir() if d.is_dir() and re.fullmatch(r"ch\d+", d.name)],
        key=lambda p: int(p.name[2:]),
    )
    total_ch = len(ch_dirs)
    if total_ch == 0:
        raise SystemExit(f"No chapters found in {sk_dir}")

    h1_max_ch = args.h1_max_ch if args.h1_max_ch is not None else math.ceil(total_ch / 2)

    lang_meta = load_families()
    all_langs = sorted(lang_meta.keys())
    assert len(all_langs) == 128, f"Expected 128 languages, got {len(all_langs)}"

    # Step 1: Select top-pct longest verses per chapter (+ Ch01 first-impression anchors)
    selected_h1 = []  # list of (ch_str, key, item_id, en_text, iast_text)
    selected_h2 = []
    chapter_stats = []
    total_verses_all = 0

    for ch_dir in ch_dirs:
        ch_str = ch_dir.name  # e.g. "ch01"
        ch_num = int(ch_str[2:])
        en_path = ch_dir / "en_base.json"
        with open(en_path, "r", encoding="utf-8") as f:
            en_data = json.load(f)
        tr = en_data["translate"]
        tl = en_data.get("transliterate", {})
        vnums = get_verse_numbers(tr)
        total_verses_all += len(vnums)

        k_take = max(1, math.ceil(len(vnums) * args.pct))
        # Sort by English translation length descending, tie-break by verse number ascending
        ranked = sorted(vnums, key=lambda n: (-len(tr[f"v{n}_translation"]), n))
        chosen_vnums = set(ranked[:k_take])

        target_list = selected_h1 if ch_num <= h1_max_ch else selected_h2

        if ch_num == 1:
            # First-impression anchors
            target_list.append((ch_str, "chapter_title", f"{ch_str}:chapter_title", tr["chapter_title"], ""))
            target_list.append((ch_str, "chapter_intro", f"{ch_str}:chapter_intro", tr["chapter_intro"], ""))
            for anchor_v in (1, 2, 3):
                if anchor_v in vnums:
                    chosen_vnums.add(anchor_v)

        for v in sorted(chosen_vnums):
            key = f"v{v}_translation"
            iast = tl.get(f"v{v}_iast") or tl.get(f"v{v}_devanagari") or ""
            target_list.append((ch_str, key, f"{ch_str}:v{v}", tr[key], iast))

        chapter_stats.append({
            "chapter": ch_str,
            "half": "h1" if ch_num <= h1_max_ch else "h2",
            "total_verses": len(vnums),
            "sampled_verses": sorted(chosen_vnums),
            "sampled_count": len(chosen_vnums),
        })

    out_root = ROOT / "dist_audit" / f"sk{sk}" / "sample_audit"
    h1_in = out_root / "h1_in"
    h2_in = out_root / "h2_in"
    h1_out = out_root / "h1_out"
    h2_out = out_root / "h2_out"
    for d in (h1_in, h2_in, h1_out, h2_out):
        d.mkdir(parents=True, exist_ok=True)

    # Preload chapter JSONs per chapter to avoid repeated disk opens? Or load per lang cleanly.
    # 19 chapters * 128 langs = 2,432 small JSON reads (~2s on SSD).
    size_stats = {"h1_min": 10**9, "h1_max": 0, "h2_min": 10**9, "h2_max": 0}

    for lang in all_langs:
        meta = lang_meta[lang]
        card = load_compact_card(lang)
        is_indian = meta["track"] == "indian"

        # Cache needed chapters for this lang
        ch_cache = {}
        for half_name, selected, dest_dir in (("h1", selected_h1, h1_in), ("h2", selected_h2, h2_in)):
            items = []
            for ch_str, key, item_id, en_text, iast_text in selected:
                if ch_str not in ch_cache:
                    lp = sk_dir / ch_str / f"{lang}_base.json"
                    with open(lp, "r", encoding="utf-8") as f:
                        ch_cache[ch_str] = json.load(f)["translate"]
                native_text = ch_cache[ch_str].get(key, "")
                entry = {"id": item_id, "text": native_text}
                if iast_text:
                    entry["iast"] = iast_text
                # Include EN for global track AND for title/intro; Indian verses stay pure Sanskrit-to-native
                if (not is_indian) or (key in ("chapter_title", "chapter_intro")):
                    entry["en"] = en_text
                items.append(entry)

            bundle = {
                "meta": {
                    "skandha": sk,
                    "half": half_name,
                    "lang": lang,
                    "language": card.get("language", lang),
                    "track": meta["track"],
                    "family_id": meta["family_id"],
                    "family_name": meta["family_name"],
                    "pivot": meta["pivot"],
                    "role": meta["role"],
                    "script_group": card.get("script_group", ""),
                    "item_count": len(items),
                },
                "language_card": card,
                "items": items,
            }
            out_file = dest_dir / f"{lang}.json"
            raw = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
            out_file.write_text(raw, encoding="utf-8")
            sz = len(raw.encode("utf-8"))
            size_stats[f"{half_name}_min"] = min(size_stats[f"{half_name}_min"], sz)
            size_stats[f"{half_name}_max"] = max(size_stats[f"{half_name}_max"], sz)

    manifest = {
        "skandha": sk,
        "total_chapters": total_ch,
        "total_verses": total_verses_all,
        "h1_chapters": f"ch01..ch{h1_max_ch:02d}",
        "h2_chapters": f"ch{h1_max_ch+1:02d}..ch{total_ch:02d}",
        "h1_item_count": len(selected_h1),
        "h2_item_count": len(selected_h2),
        "total_sampled_items": len(selected_h1) + len(selected_h2),
        "languages_count": len(all_langs),
        "indian_langs": sorted([l for l in all_langs if lang_meta[l]["track"] == "indian"]),
        "global_langs": sorted([l for l in all_langs if lang_meta[l]["track"] == "global"]),
        "size_bytes": size_stats,
        "chapters": chapter_stats,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Sk{sk} Sample Audit Bundles Ready:")
    print(f"  Total chapters: {total_ch} | Total verses: {total_verses_all}")
    print(f"  H1 ({manifest['h1_chapters']}): {len(selected_h1)} items/lang | {size_stats['h1_min']//1024}-{size_stats['h1_max']//1024} KB")
    print(f"  H2 ({manifest['h2_chapters']}): {len(selected_h2)} items/lang | {size_stats['h2_min']//1024}-{size_stats['h2_max']//1024} KB")
    print(f"  Languages: {len(all_langs)} ({len(manifest['indian_langs'])} Indian + {len(manifest['global_langs'])} Global)")
    print(f"  Output: {out_root}")


if __name__ == "__main__":
    main()
