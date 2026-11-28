# -*- coding: utf-8 -*-
"""
05_render_chapter_html.py
Renders Srimad Bhagavata Mahapurana Chapter HTML files from base JSONs using Jinja2.

Usage:
  python scripts/05_render_chapter_html.py --skandha 1 --chapter 1 --lang te
  python scripts/05_render_chapter_html.py --skandha 1 --chapter 1 --all-langs
"""

import sys
import argparse
import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
TEMPLATES_DIR = SRC_DIR / "templates"
JSONS_DIR = SRC_DIR / "jsons"
DIST_DIR = PROJECT_ROOT / "dist_html"

def render_chapter(skandha: int, chapter: int, lang_code: str = "en") -> bool:
    ch_str = f"ch{chapter:02d}"
    json_path = JSONS_DIR / f"sk{skandha}" / ch_str / f"{lang_code}_base.json"
    
    if not json_path.exists():
        print(f"[ERROR] JSON not found at: {json_path}")
        return False

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)
    template = env.get_template("chapter_template.html.j2")

    rendered_html = template.render(
        meta=data.get("meta", {}),
        translate=data.get("translate", {}),
        transliterate=data.get("transliterate", {}),
        lang_code=lang_code
    )

    out_dir = DIST_DIR / f"sk{skandha}" / ch_str
    out_dir.mkdir(parents=True, exist_ok=True)
    
    out_file = out_dir / f"sb_{skandha}_{chapter}_{lang_code}.html"
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(rendered_html)

    print(f"[SUCCESS] Rendered: {out_file}")
    return True

def render_all_languages(skandha: int, chapter: int):
    ch_str = f"ch{chapter:02d}"
    chapter_dir = JSONS_DIR / f"sk{skandha}" / ch_str
    
    if not chapter_dir.exists():
        print(f"[ERROR] Directory not found: {chapter_dir}")
        return

    json_files = list(chapter_dir.glob("*_base.json"))
    print(f"[INFO] Found {len(json_files)} base JSONs in {chapter_dir}. Rendering HTMLs...")
    
    count = 0
    for jf in json_files:
        lang_code = jf.stem.replace("_base", "")
        if render_chapter(skandha, chapter, lang_code):
            count += 1
            
    print(f"[SUCCESS] Rendered {count} HTML chapter files into dist_html/sk{skandha}/{ch_str}/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Bhagavatam Chapter HTML from base JSONs")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (1-12)")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--lang", type=str, default="en", help="Language code (e.g. en, te, hi, es)")
    parser.add_argument("--all-langs", action="store_true", help="Render all available language JSONs for this chapter")
    
    args = parser.parse_args()
    if args.all_langs:
        render_all_languages(args.skandha, args.chapter)
    else:
        render_chapter(args.skandha, args.chapter, args.lang)
