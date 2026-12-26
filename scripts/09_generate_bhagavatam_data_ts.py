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
MANIFEST_FILE = BASE_DIR / "dist_html" / "bhagavatam_manifest.json"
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
    "gbm": "श्रीमद्भागवतम्",
    "kfy": "श्रीमद्भागवतम्",
    "tcy": "ಶ್ರೀಮದ್ ಭಾಗವತಂ",
    "si": "ශ්‍රීමද් භාගවතම්",
    "mni": "শ্রীমদ্ ভাগবতম্",
    "sat": "ᱥᱨᱤᱢᱚᱫ ᱵᱷᱟᱜᱚᱵᱚᱛᱚᱢ",
    "bo": "ཤྲཱི་མད་བྷཱ་ག་ཝ་ཏམ",
    "ks": "شریمد بھاگوتم",
    "sd": "شريمَد ڀاڳوتم",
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

    # Fixed top 3 priority: English, Hindi, Russian
    top_priority_codes = ["en", "hi", "ru"]
    other_codes = sorted(
        [c for c in lang_info.keys() if c not in top_priority_codes],
        key=lambda c: (lang_info[c]["englishName"].lower(), c),
    )
    ordered_codes = top_priority_codes + other_codes

    entries = []
    for code in ordered_codes:
        meta = lang_info[code]
        native_title = NATIVE_SCRIPTURE_NAMES.get(code, "Śrīmad Bhāgavatam")
        view_url = f"/bhagavatam/sk1/sb_sk1_{code}.html"

        english_title = "Śrīmad Bhāgavatam"
        if native_title.lower() == english_title.lower() or native_title == "Srimad Bhagavatam":
            english_title = ""

        entry = {
            "code": code,
            "nativeTitle": native_title,
            "englishTitle": english_title,
            "nativeName": meta["nativeName"],
            "englishName": meta["englishName"],
            "viewUrl": view_url
        }
        entries.append(entry)

    content_version = "1"
    if MANIFEST_FILE.exists():
        try:
            manifest_data = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
            if manifest_data.get("version"):
                content_version = str(manifest_data["version"])
        except Exception:
            pass

    ts_code = f"""export const BHAGAVATAM_CONTENT_VERSION = {json.dumps(content_version)};

export interface BhagavatamLanguage {{
  code: string;
  nativeTitle: string;
  englishTitle: string;
  nativeName: string;
  englishName: string;
  viewUrl: string;
}}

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
