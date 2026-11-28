# -*- coding: utf-8 -*-
"""
generate_bhagavatam_data_ts.py
Generates src/app/data/bhagavatam-languages.data.ts for bm-qna-ui.
"""
import os
import re
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
JSONS_DIR = BASE_DIR / "src" / "jsons" / "sk1" / "ch01"
UI_APP_DATA = Path("c:/BHAVISHYAMALIKA/QnAProject/madhav-kalkiram-home/bm-qna-ui/src/app/data")
BM_LANG_FILE = UI_APP_DATA / "bm-languages.data.ts"
OUTPUT_FILE = UI_APP_DATA / "bhagavatam-languages.data.ts"

NATIVE_SCRIPTURE_NAMES = {
    "hi": "श्रीमद्भागवत महापुराण",
    "sa": "श्रीमद्भागवतम्",
    "te": "శ్రీమద్భాగవతము",
    "en": "Śrīmad Bhāgavatam",
    "ru": "Шримад-Бхагаватам",
    "bn": "শ্রীমদ্ভাগবতম্",
    "or": "ଶ୍ରୀମଦ୍ଭାଗବତମ୍",
    "ta": "ஸ்ரீமத் பாகவதம்",
    "kn": "ಶ್ರೀಮದ್ ಭಾಗವತಂ",
    "ml": "ശ്രീമദ് ഭാഗവതം",
    "gu": "શ્રીમદ્ ભાગવતમ્",
    "mr": "श्रीमद्भागवतम्",
    "pa": "ਸ਼੍ਰੀਮਦ ਭਾਗਵਤਮ",
    "as": "শ্রীমদ্ভাগৱতম্",
    "ne": "श्रीमद्भागवतम्",
    "bho": "श्रीमद्भागवतम्",
    "awa": "श्रीमद्भागवतम्",
    "bra": "श्रीमद्भागवतम्",
    "mai": "श्रीमद्भागवतम्",
    "mag": "श्रीमद्भागवतम्",
    "hne": "श्रीमद्भागवतम्",
    "bgc": "श्रीमद्भागवतम्",
    "mwr": "श्रीमद्भागवतम्",
    "raj": "श्रीमद्भागवतम्",
    "doi": "श्रीमद्भागवतम्",
    "kok": "श्रीमद्भागवतम्",
    "ks-deva": "श्रीमद्भागवतम्",
    "sd-deva": "श्रीमद्भागवतम्",
    "new": "श्रीमद्भागवतम्",
    "brx": "श्रीमद्भागवतम्",
    "tcy": "ಶ್ರೀಮದ್ ಭಾಗವತಂ",
    "ar": "شريمد بهاغافاتام",
    "fa": "شریماد باگاواتام",
    "ur": "شریمد بھاگوتام",
    "ps": "شریماد بهاګاواتام",
    "ckb": "شریماد بەگاواتام",
    "he": "שרימאד בהאגאוואטם",
    "yi": "שרימאַד בהאַגאַוואַטאַם",
    "uk": "Шрімад-Бгаґаватам",
    "be": "Шрымад-Бхагаватам",
    "bg": "Шримад Бхагаватам",
    "mk": "Шримад Бхагаватам",
    "sr": "Шримад Бхагаватам",
    "kk": "Шримад-Бхагаватам",
    "ky": "Шримад-Бхагаватам",
    "tg": "Шримад-Бҳагаватам",
    "mn": "Шримад Бхагаватам",
    "ka": "შრიმად ბჰაგავატამ",
    "hy": "Շրիմադ Բհագավատամ",
    "el": "Σρίμαντ Μπαγκαβατάμ",
    "am": "ሽሪማድ ብሃጋቫታም",
    "my": "သီရိမဒ် ဘာဂဝတမ်",
    "th": "ศรีมัท ภควาตัม",
    "lo": "ສີມັດ ພາຄວະຕຳ",
    "km": "ស្រីម៉ាដ បាហ្គាវ៉ាតា",
    "zh": "博伽梵往世书",
    "ja": "シュリーマド・バーガヴァタム",
    "ko": "슈리마드 바가바탐"
}

def main():
    content = BM_LANG_FILE.read_text(encoding="utf-8")
    
    pattern = re.compile(r'\{\s*"code"\s*:\s*"([^"]+)",.*?"nativeName"\s*:\s*"([^"]+)",\s*"englishName"\s*:\s*"([^"]+)"', re.DOTALL)
    lang_info = {}
    for match in pattern.finditer(content):
        code, native_name, english_name = match.groups()
        lang_info[code] = {
            "nativeName": native_name,
            "englishName": english_name
        }

    print(f"Loaded metadata for {len(lang_info)} languages")

    # Fixed top 3 priority: Hindi, English, Russian (or Telugu)
    top_priority_codes = ["hi", "en", "ru"]
    all_codes = sorted(list(lang_info.keys()))
    other_codes = [c for c in all_codes if c not in top_priority_codes]
    ordered_codes = top_priority_codes + other_codes

    entries = []
    for code in ordered_codes:
        meta = lang_info[code]
        json_file = JSONS_DIR / f"{code}_base.json"
        
        native_title = NATIVE_SCRIPTURE_NAMES.get(code, "Śrīmad Bhāgavatam")
        chapter_subtitle = "Canto 1, Chapter 1"
        canto_badge = "Canto 1"

        if json_file.exists():
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    tr = data.get("translate", {})
                    ch_title = tr.get("chapter_title", "").strip()
                    c_badge = tr.get("canto_badge", "").strip()
                    if ch_title:
                        chapter_subtitle = ch_title
                    if c_badge:
                        canto_badge = c_badge
            except Exception as e:
                print(f"Error reading {json_file}: {e}")

        view_url = f"/bhagavatam/sk1/ch01/sb_1_1_{code}.html"
        
        english_title = "Śrīmad Bhāgavatam"
        if native_title.lower() == english_title.lower() or native_title == "Srimad Bhagavatam":
            english_title = ""

        entry = {
            "code": code,
            "nativeTitle": native_title,
            "englishTitle": english_title,
            "nativeName": meta["nativeName"],
            "englishName": meta["englishName"],
            "viewUrl": view_url,
            "chapterSubtitle": chapter_subtitle,
            "cantoBadge": canto_badge
        }
        entries.append(entry)

    ts_code = """export interface BhagavatamLanguage {
  code: string;
  nativeTitle: string;
  englishTitle: string;
  nativeName: string;
  englishName: string;
  viewUrl: string;
  chapterSubtitle?: string;
  cantoBadge?: string;
}

export const activeBhagavatamLanguages: BhagavatamLanguage[] = [
  // --- TOP 3 PRIORITY (Fixed Order) ---
"""
    for entry in entries[:3]:
        ts_code += f"  {json.dumps(entry, ensure_ascii=False)},\n"

    ts_code += "\n  // --- ALL LANGUAGES (Alphabetical A-Z) ---\n"
    for entry in entries[3:]:
        ts_code += f"  {json.dumps(entry, ensure_ascii=False)},\n"

    ts_code += "];\n"

    OUTPUT_FILE.write_text(ts_code, encoding="utf-8")
    print(f"Generated {OUTPUT_FILE} with {len(entries)} languages!")

if __name__ == "__main__":
    main()
