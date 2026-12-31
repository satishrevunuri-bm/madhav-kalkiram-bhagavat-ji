# -*- coding: utf-8 -*-
"""
06_render_chapter_html.py
Renders Canto-bundled Srimad Bhagavata Mahapurana HTML files (1 HTML per Skandha per language)
from base JSONs using Jinja2, plus bhagavatam_manifest.json for offline/Android sync.

Usage:
  python scripts/06_render_chapter_html.py --skandha 1 --lang te
  python scripts/06_render_chapter_html.py --skandha 1 --all-langs
"""

import argparse
import datetime
import hashlib
import json
import shutil
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
TEMPLATES_DIR = SRC_DIR / "templates"
JSONS_DIR = SRC_DIR / "jsons"
DIST_DIR = PROJECT_ROOT / "dist_html"

CANTO_INFO = [
    (1, "Canto 1 · Creation", 19),
    (2, "Canto 2 · The Cosmic Manifestation", 10),
    (3, "Canto 3 · The Status Quo", 33),
    (4, "Canto 4 · Creation of the Fourth Order", 31),
    (5, "Canto 5 · The Creative Impetus", 26),
    (6, "Canto 6 · Prescribed Duties for Mankind", 19),
    (7, "Canto 7 · The Science of God", 15),
    (8, "Canto 8 · Withdrawal of Cosmic Creations", 24),
    (9, "Canto 9 · Liberation", 24),
    (10, "Canto 10 · The Summum Bonum", 90),
    (11, "Canto 11 · General History", 31),
    (12, "Canto 12 · The Age of Deterioration", 13),
]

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
    "th": "ศรีมัท ภควาต มหาปุราณะ",
}

NATIVE_INVOCATIONS = {
    "te": "॥ ఓం నమో భగవతే వాసుదేవాయ ॥",
    "ta": "॥ ஓம் நமோ பகவதே வாஸுதேவாய ॥",
    "kn": "॥ ಓಂ ನಮೋ ಭಗವತೇ ವಾಸುದೇವಾಯ ॥",
    "ml": "॥ ഓം നമോ ഭഗവതേ വാസുദേവായ ॥",
    "bn": "॥ ওঁ নমো ভগবতে বাসুদেবায় ॥",
    "as": "॥ ওঁ নমো ভগৱতে বাসুদেৱায় ॥",
    "or": "॥ ଓଁ ନମୋ ଭଗବତେ ବାସୁଦେବାୟ ॥",
    "gu": "॥ ૐ નમો ભગવતે વાસુદેવાય ॥",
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
    "si", "ne", "sat", "bo", "ks", "sd", "ur",
}

RTL_CODES = {"ar", "fa", "ur", "ps", "ckb", "he", "yi", "ks", "sd"}

HREFLANG_CORE_CODES = [
    ("en", "en"), ("hi", "hi"), ("te", "te"), ("sa", "sa"), ("ru", "ru"),
    ("es", "es"), ("fr", "fr"), ("de", "de"), ("pt", "pt"), ("it", "it"),
    ("ja", "ja"), ("ko", "ko"), ("zh", "zh-Hans"), ("ar", "ar"), ("bn", "bn"),
    ("ta", "ta"), ("kn", "kn"), ("ml", "ml"), ("mr", "mr"), ("gu", "gu"),
    ("or", "or"), ("pa", "pa"), ("uk", "uk"), ("id", "id"), ("tr", "tr"),
]


def extract_topic(full_title: str) -> str:
    if ":" in full_title:
        return full_title.split(":", 1)[1].strip()
    if "：" in full_title:
        return full_title.split("：", 1)[1].strip()
    return full_title


def discover_canto_chapters(skandha: int, lang_code: str) -> list[dict]:
    sk_dir = JSONS_DIR / f"sk{skandha}"
    if not sk_dir.exists():
        return []

    chapters = []
    for ch_dir in sorted(sk_dir.glob("ch*")):
        if not ch_dir.is_dir():
            continue
        jf = ch_dir / f"{lang_code}_base.json"
        if not jf.exists():
            continue
        data = json.loads(jf.read_text(encoding="utf-8"))
        meta = data.get("meta", {})
        translate = data.get("translate", {})
        transliterate = data.get("transliterate", {})
        ch_num = int(meta.get("chapter_num", ch_dir.name.replace("ch", "")))
        chapters.append({
            "num": ch_num,
            "meta": meta,
            "translate": translate,
            "transliterate": transliterate,
            "topic": extract_topic(translate.get("chapter_title", "")) or translate.get("chapter_title", f"Chapter {ch_num}"),
            "total_verses": int(meta.get("total_verses", 0)),
        })

    chapters.sort(key=lambda c: c["num"])
    return chapters


CONFIG_DIR = PROJECT_ROOT / "config"
CANTO_NAMES_FILE = CONFIG_DIR / "canto_names_130.json"
CANTO_NAMES_130 = json.loads(CANTO_NAMES_FILE.read_text(encoding="utf-8")) if CANTO_NAMES_FILE.exists() else {}


def build_canto_catalog(lang_code: str, active_skandha: int, active_chapters: list[dict]) -> list[dict]:
    lang_canto_names = CANTO_NAMES_130.get(lang_code, {})
    catalog = []
    for sk_num, default_label, total_expected in CANTO_INFO:
        is_published = (sk_num == active_skandha) or (DIST_DIR / f"sk{sk_num}" / f"sb_sk{sk_num}_{lang_code}.html").exists()
        if sk_num == active_skandha:
            ch_list = active_chapters
        elif is_published:
            ch_list = discover_canto_chapters(sk_num, lang_code)
        else:
            ch_list = []

        label = lang_canto_names.get(str(sk_num)) or default_label
        if ch_list:
            canto_badge = ch_list[0]["translate"].get("canto_badge")
            if canto_badge and ("·" in canto_badge or ":" in canto_badge):
                label = canto_badge

        if "·" in label:
            short_label, subtitle = [p.strip() for p in label.split("·", 1)]
        elif ":" in label:
            short_label, subtitle = [p.strip() for p in label.split(":", 1)]
        else:
            short_label, subtitle = f"Canto {sk_num}", label

        catalog.append({
            "num": sk_num,
            "label": label,
            "short_label": short_label,
            "subtitle": subtitle,
            "total_expected": total_expected,
            "available": is_published and len(ch_list) > 0,
            "chapters": [
                {
                    "num": c["num"],
                    "topic": c["topic"],
                    "total_verses": c["total_verses"],
                }
                for c in ch_list
            ],
        })
    return catalog


def ensure_cover_image(skandha: int):
    if skandha != 1:
        return
    sk_out = DIST_DIR / "sk1"
    sk_out.mkdir(parents=True, exist_ok=True)
    target_img = sk_out / "srimad_bhagavatam_cover_page.jpg"
    if target_img.exists():
        return
    candidates = [
        sk_out / "ch01" / "srimad_bhagavatam_cover_page.jpg",
        PROJECT_ROOT / "srimad_bhagavatam_cover_page.jpg",
        PROJECT_ROOT.parent / "madhav-kalkiram-home" / "bm-qna-ui" / "public" / "bhagavatam" / "sk1" / "ch01" / "srimad_bhagavatam_cover_page.jpg",
    ]
    for cand in candidates:
        if cand.exists():
            shutil.copy2(cand, target_img)
            return


def cleanup_legacy_chapter_dirs(skandha: int):
    sk_out = DIST_DIR / f"sk{skandha}"
    if not sk_out.exists():
        return
    for ch_dir in sk_out.glob("ch*"):
        if ch_dir.is_dir():
            shutil.rmtree(ch_dir, ignore_errors=True)


def render_canto(skandha: int, lang_code: str, env: Environment) -> tuple[bool, Path | None]:
    chapters = discover_canto_chapters(skandha, lang_code)
    if not chapters:
        print(f"[ERROR] No chapter JSONs found for sk{skandha}, lang={lang_code}")
        return False, None

    ensure_cover_image(skandha)

    first_translate = chapters[0]["translate"]
    native_title = NATIVE_SCRIPTURE_TITLES.get(lang_code, "Śrīmad Bhāgavata Mahāpurāṇa")
    native_inv = NATIVE_INVOCATIONS.get(lang_code, DEFAULT_INVOCATION)
    canto_catalog = build_canto_catalog(lang_code, skandha, chapters)

    prev_canto_file = DIST_DIR / f"sk{skandha - 1}" / f"sb_sk{skandha - 1}_{lang_code}.html"
    next_canto_file = DIST_DIR / f"sk{skandha + 1}" / f"sb_sk{skandha + 1}_{lang_code}.html"
    prev_canto_url = f"../sk{skandha - 1}/sb_sk{skandha - 1}_{lang_code}.html" if (skandha > 1 and prev_canto_file.exists()) else ""
    next_canto_url = f"../sk{skandha + 1}/sb_sk{skandha + 1}_{lang_code}.html" if next_canto_file.exists() else ""

    canonical_url = f"https://kalkiram.com/bhagavatam/sk{skandha}/sb_sk{skandha}_{lang_code}.html"
    ch_names = ", ".join(c["topic"] for c in chapters[:6])
    seo_description = (
        f"{native_title} — {first_translate.get('canto_title', f'Canto {skandha}')} "
        f"({len(chapters)} chapters: {ch_names}). Complete Sanskrit shlokas, word meanings, and faithful translation."
    )

    hreflang_links = []
    sk1_ch01 = JSONS_DIR / "sk1" / "ch01"
    for code, bcp47 in HREFLANG_CORE_CODES:
        if (sk1_ch01 / f"{code}_base.json").exists():
            hreflang_links.append({
                "hreflang": bcp47,
                "url": f"https://kalkiram.com/bhagavatam/sk{skandha}/sb_sk{skandha}_{code}.html",
            })

    json_ld = {
        "@context": "https://schema.org",
        "@type": "Book",
        "name": f"{native_title} — {first_translate.get('canto_title', f'Canto {skandha}')}",
        "inLanguage": lang_code,
        "url": canonical_url,
        "isPartOf": {
            "@type": "BookSeries",
            "name": "Śrīmad Bhāgavata Mahāpurāṇa",
        },
        "hasPart": [
            {
                "@type": "Chapter",
                "position": c["num"],
                "name": c["topic"],
                "url": f"{canonical_url}#ch{c['num']:02d}",
            }
            for c in chapters
        ],
    }

    template = env.get_template("canto_template.html.j2")
    rendered_html = template.render(
        skandha_num=skandha,
        lang_code=lang_code,
        html_lang="zh-Hans" if lang_code == "zh" else lang_code,
        is_rtl=(lang_code in RTL_CODES),
        is_indian_lang=(lang_code in INDIAN_SUBCONTINENTAL_CODES),
        native_scripture_title=native_title,
        native_invocation=native_inv,
        translate=first_translate,
        chapters=chapters,
        canto_catalog=canto_catalog,
        prev_canto_url=prev_canto_url,
        next_canto_url=next_canto_url,
        canonical_url=canonical_url,
        seo_description=seo_description,
        hreflang_links=hreflang_links,
        json_ld_str=json.dumps(json_ld, ensure_ascii=False),
    )

    out_dir = DIST_DIR / f"sk{skandha}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"sb_sk{skandha}_{lang_code}.html"
    out_file.write_text(rendered_html, encoding="utf-8")
    return True, out_file


def generate_manifest():
    cantos = []
    for sk_num, label, total_expected in CANTO_INFO:
        sk_dist = DIST_DIR / f"sk{sk_num}"
        if not sk_dist.exists():
            continue
        html_files = sorted(sk_dist.glob(f"sb_sk{sk_num}_*.html"))
        if not html_files:
            continue
        en_chapters = discover_canto_chapters(sk_num, "en")
        files_meta = {}
        for hf in html_files:
            code = hf.stem.replace(f"sb_sk{sk_num}_", "")
            raw = hf.read_bytes()
            files_meta[code] = {
                "path": f"sk{sk_num}/{hf.name}",
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest()[:16],
            }
        cantos.append({
            "skandha": sk_num,
            "label": label,
            "totalExpected": total_expected,
            "availableChapters": [
                {"num": c["num"], "topic": c["topic"], "totalVerses": c["total_verses"]}
                for c in en_chapters
            ],
            "languageCount": len(files_meta),
            "files": files_meta,
        })

    manifest = {
        "version": datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d.%H%M%S"),
        "generatedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "cantos": cantos,
    }
    manifest_path = DIST_DIR / "bhagavatam_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[SUCCESS] Wrote manifest: {manifest_path} ({len(cantos)} canto(s))")


def render_all_languages(skandha: int, only_langs: list[str] | None = None):
    ch01_dir = JSONS_DIR / f"sk{skandha}" / "ch01"
    if not ch01_dir.exists():
        print(f"[ERROR] Directory not found: {ch01_dir}")
        return

    if only_langs:
        json_files = [ch01_dir / f"{code}_base.json" for code in only_langs if (ch01_dir / f"{code}_base.json").exists()]
    else:
        json_files = sorted(ch01_dir.glob("*_base.json"))
    print(f"[INFO] Rendering Canto {skandha} bundles for {len(json_files)} languages...")
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)

    ensure_cover_image(skandha)
    cleanup_legacy_chapter_dirs(skandha)

    count = 0
    for jf in json_files:
        lang_code = jf.stem.replace("_base", "")
        ok, out_file = render_canto(skandha, lang_code, env)
        if ok and out_file:
            count += 1
            if only_langs or count % 25 == 0 or lang_code in ("en", "te", "hi", "sa", "mni", "zh"):
                print(f"[SUCCESS] Rendered ({count}/{len(json_files)}): {out_file.name} ({out_file.stat().st_size:,} bytes)")

    generate_manifest()
    print(f"[SUCCESS] Rendered {count} Canto HTML files into dist_html/sk{skandha}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render Canto-bundled Bhagavatam HTML from base JSONs")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (1-12)")
    parser.add_argument("--chapter", type=int, default=0, help="Optional chapter hint (renders full Skandha Canto bundle)")
    parser.add_argument("--lang", type=str, default="en", help="Language code (e.g. en, te, hi, es)")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes to render (incremental)")
    parser.add_argument("--all-langs", action="store_true", help="Render all available language JSONs for this Skandha")

    args = parser.parse_args()
    if args.chapter:
        print(f"[INFO] Note: Bundling all available chapters of Skandha {args.skandha} into Canto HTML (--chapter {args.chapter} included).")
    if args.langs:
        lang_list = [x.strip() for x in args.langs.split(",") if x.strip()]
        render_all_languages(args.skandha, only_langs=lang_list)
    elif args.all_langs:
        render_all_languages(args.skandha)
    else:
        env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)), autoescape=False)
        ok, out_file = render_canto(args.skandha, args.lang, env)
        if ok and out_file:
            generate_manifest()
            print(f"[SUCCESS] Rendered: {out_file} ({out_file.stat().st_size:,} bytes)")
