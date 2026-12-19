# -*- coding: utf-8 -*-
"""
04a_prep_blind_native_ear.py — Single-File Bundler for Stage 2B Pure Blind Native-Ear Polish.

Bundles ONLY the clean native `translate` fields (`chapter_title`, `chapter_intro`,
`v1_translation..vN_translation`) + the FULL verbatim `config/language_cards/<lang>.json`
(`core_sacred_glossary`, `global_hard_bans`, `script_group`: zero quality drop vs Section 8.5)
into ONE UTF-8 text file per `(chapter, lang)`.

Why:
  - Guarantees 100% blind isolation (no `en_base.json`, no `transliterate`, no colophon formulas).
  - Cuts worker turns from 4-6 down to 2 (1 read_file -> 1 write_file + post_message)
    and strips JSON escaping/punctuation overhead (~30-40% token savings).

Usage:
  python scripts/04a_prep_blind_native_ear.py --skandha 1 --chapters 14 15
  python scripts/04a_prep_blind_native_ear.py --skandha 2 --all-chapters
  python scripts/04a_prep_blind_native_ear.py --skandha 1 --chapters 1 --langs te,hi
"""

import argparse
import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
CARDS_DIR = PROJECT_ROOT / "config" / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT = PROJECT_ROOT / "dist_audit"


def get_non_en_langs(langs_arg: str | None) -> list[str]:
    if langs_arg:
        return [x.strip() for x in langs_arg.split(",") if x.strip() and x.strip() != "en"]
    return sorted(p.stem for p in CARDS_DIR.glob("*.json") if p.stem != "en")


def get_chapters(skandha: int, chapters: list[int] | None, all_chapters: bool) -> list[int]:
    sk_dir = JSONS_ROOT / f"sk{skandha}"
    if all_chapters:
        return sorted(
            int(p.name[2:])
            for p in sk_dir.iterdir()
            if p.is_dir() and re.match(r"^ch\d+$", p.name)
        )
    return sorted(chapters or [])


def main() -> None:
    ap = argparse.ArgumentParser(description="Bundle clean Stage 2B blind native-ear inputs.")
    ap.add_argument("--skandha", type=int, required=True)
    ap.add_argument("--chapters", type=int, nargs="*")
    ap.add_argument("--all-chapters", action="store_true")
    ap.add_argument("--langs", type=str, default=None, help="Comma-separated lang codes (default: all 129 non-EN)")
    ap.add_argument("--out-dir", type=Path, default=None)
    args = ap.parse_args()

    ch_list = get_chapters(args.skandha, args.chapters, args.all_chapters)
    if not ch_list:
        raise SystemExit("Specify --chapters <N...> or --all-chapters")

    langs = get_non_en_langs(args.langs)
    out_root = args.out_dir or (DIST_AUDIT / f"sk{args.skandha}" / "blind_prep")

    written = 0
    for ch in ch_list:
        ch_dir = JSONS_ROOT / f"sk{args.skandha}" / f"ch{ch:02d}"
        out_ch = out_root / f"ch{ch:02d}"
        out_ch.mkdir(parents=True, exist_ok=True)
        for lang in langs:
            src = ch_dir / f"{lang}_base.json"
            card_path = CARDS_DIR / f"{lang}.json"
            if not src.exists() or not card_path.exists():
                continue
            card = json.loads(card_path.read_text(encoding="utf-8"))
            tr = json.loads(src.read_text(encoding="utf-8")).get("translate", {})

            lines = [
                f"LANG: {card.get('language', lang)} ({lang}) | script_group: {card.get('script_group', '')}",
                "LANGUAGE_CARD (full, verbatim from config/language_cards/" + lang + ".json):",
                json.dumps(card, ensure_ascii=False, separators=(",", ":")),
                "---",
                f"chapter_title: {tr.get('chapter_title', '')}",
                f"chapter_intro: {tr.get('chapter_intro', '')}",
            ]
            vkeys = sorted(
                (k for k in tr if re.match(r"^v\d+_translation$", k)),
                key=lambda k: int(k[1:].split("_")[0]),
            )
            for k in vkeys:
                val = tr[k].replace("\r\n", " ").replace("\n", " ").strip()
                lines.append(f"{k}: {val}")

            (out_ch / f"{lang}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            written += 1

    print(f"Prepared {written} blind native-ear bundles in {out_root}")


if __name__ == "__main__":
    main()
