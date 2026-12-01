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

NATIVE_SCRIPTURE_TITLES = {
    "hi": "श्रीमद्भागवत महापुराण",
    "sa": "श्रीमद्भागवतम्",
    "te": "శ్రీమద్భాగవత మహాపురాణము",
    "en": "Śrīmad Bhāgavata Mahāpurāṇa",
    "ru": "Шримад-Бхагавата Махапурана",
    "bn": "শ্রীমদ্ভাগবত মহাপুরাণ",
    "or": "ଶ୍ରୀମଦ୍ଭାଗବତ ମହାପୁରାଣ",
    "ta": "ஸ்ரீமத் பாகவத மகாபுராணம்",
    "kn": "ಶ್ರೀಮದ್ ಭಾಗವತ ಮಹಾಪುರಾಣ",
    "ml": "ശ്രീമദ് ഭാഗവത മഹാപുരാണം",
    "gu": "શ્રીમદ્ ભાગવત મહાપુરાણ",
    "mr": "श्रीमद्भागवत महापुराण",
    "pa": "ਸ਼੍ਰੀਮਦ ਭਾਗਵਤ ਮਹਾਪੁਰਾਣ",
    "as": "শ্রীমদ্ভাগৱত মহাপুৰাণ",
    "ne": "श्रीमद्भागवत महापुराण",
    "bho": "श्रीमद्भागवत महापुराण",
    "awa": "श्रीमद्भागवत महापुराण",
    "bra": "श्रीमद्भागवत महापुराण",
    "mai": "श्रीमद्भागवत महापुराण",
    "mag": "श्रीमद्भागवत महापुराण",
    "hne": "श्रीमद्भागवत महापुराण",
    "bgc": "श्रीमद्भागवत महापुराण",
    "mwr": "श्रीमद्भागवत महापुराण",
    "raj": "श्रीमद्भागवत महापुराण",
    "doi": "श्रीमद्भागवत महापुराण",
    "kok": "श्रीमद्भागवत महापुराण",
    "ks-deva": "श्रीमद्भागवत महापुराण",
    "sd-deva": "श्रीमद्भागवत महापुराण",
    "new": "श्रीमद्भागवत महापुराण",
    "brx": "श्रीमद्भागवत महापुराण",
    "tcy": "ಶ್ರೀಮದ್ ಭಾಗವತ ಮಹಾಪುರಾಣ",
    "ar": "شريمد بهاغافاتا ماهابورانا",
    "fa": "شریماد باگاواتا ماهاپورانا",
    "ur": "شریمد بھاگوت مہاپُران",
    "uk": "Шрімад-Бгаґавата Магапурана",
    "be": "Шрымад-Бхагавата Махапурана",
    "bg": "Шримад Бхагавата Махапурана",
    "zh": "博伽梵往世书",
    "ja": "シュリーマド・バーガヴァタ・マハープラーナ",
    "ko": "슈리마드 바가바타 마하푸라나",
    "th": "ศรีมัท ภควาต มหาปุราณะ"
}

NATIVE_INVOCATIONS = {
    "te": "॥ ఓం నమో భగవతే వాసుదేవాయ ॥",
    "ta": "॥ ஓம் நமோ பகவதே வாஸுதேவாய ॥",
    "kn": "॥ ಓಂ ನಮೋ ಭಗವತೇ ವಾಸುದೇವಾಯ ॥",
    "ml": "॥ ഓം നമോ ഭഗവതേ వాസുదేവായ ॥",
    "bn": "॥ ওঁ নমো ভগবতে বাসুদেবায় ॥",
    "as": "॥ ওঁ নমো ভগৱতে বাসুদেৱায় ॥",
    "or": "॥ ଓଁ ନମୋ ଭଗବତେ ବାସୁଦେବାୟ ॥",
    "gu": "॥ ૐ નમો ભગవતે વાસુદેવાય ॥",
    "pa": "॥ ੴ ਨਮੋ ਭਗਵਤੇ ਵਾਸੁਦੇਵਾਯ ॥",
    "tcy": "॥ ಓಂ ನಮೋ ಭಗವತೇ ವಾಸುದೇವಾಯ ॥",
    "sat": "॥ ᱚᱢ ᱱᱚᱢᱳ ᱵᱷᱚᱜᱚᱵᱚᱛᱮ ᱵᱟᱥᱩᱫᱮᱵᱟᱭ ॥",
    "sd": "॥ اوم نمو بھگوتے واسودیواے ॥",
}
DEFAULT_INVOCATION = "॥ ॐ नमो भगवते वासुदेवाय ॥"

INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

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

    native_title = NATIVE_SCRIPTURE_TITLES.get(lang_code, "Śrīmad Bhāgavata Mahāpurāṇa")
    native_inv = NATIVE_INVOCATIONS.get(lang_code, DEFAULT_INVOCATION)

    # Extract clean chapter topic (stripping repetitive "Chapter 1:" / "అధ్యాయము 1:" prefix)
    full_title = data.get("translate", {}).get("chapter_title", "")
    if ":" in full_title:
        chapter_topic = full_title.split(":", 1)[1].strip()
    elif "：" in full_title:
        chapter_topic = full_title.split("：", 1)[1].strip()
    else:
        chapter_topic = full_title

    # Check if next chapter actually exists on disk
    next_ch_dir = JSONS_DIR / f"sk{skandha}" / f"ch{chapter+1:02d}"
    has_next_chapter = next_ch_dir.exists()

    rendered_html = template.render(
        meta=data.get("meta", {}),
        translate=data.get("translate", {}),
        transliterate=data.get("transliterate", {}),
        lang_code=lang_code,
        native_scripture_title=native_title,
        native_invocation=native_inv,
        has_next_chapter=has_next_chapter,
        chapter_topic=chapter_topic,
        is_indian_lang=(lang_code in INDIAN_SUBCONTINENTAL_CODES)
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
