# -*- coding: utf-8 -*-
"""
10_repair_chapter1_audit_issues.py
Performs automated surgical repairs on Chapter 1 base JSONs for:
1. Gate 1: Stray English words in Bengali, Tamil, Chhattisgarhi, Magahi, Nepali, Rajasthani.
2. Gate 2: Foreign script characters in Kannada-Tulu, Bengali, and Assamese.
3. Gate 4: Unbalanced parentheses in Amharic, Urdu, Belarusian, Bulgarian, Tajik, Ukrainian, Serbian, Arabic, Kurdish, Greek, Armenian, Georgian, Kazakh, Kyrgyz, Lao, Macedonian, Mongolian, Pashto, Russian.
4. Numeral Normalization: Unifies chapter badges and titles to Western digits (1 and 23).
"""

import json
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons" / "sk1" / "ch01"

def load_json(lang_code):
    path = JSONS_DIR / f"{lang_code}_base.json"
    with open(path, "r", encoding="utf-8") as f:
        return path, json.load(f)

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[REPAIRED] Saved {path.name}")

def main():
    print("[INFO] Starting Chapter 1 automated repairs...")

    # 1. Gate 1 Repairs
    # Tamil v17 receptive -> ஏற்கும் மனமும்
    ta_path, ta_data = load_json("ta")
    v17_ta = ta_data["translate"]["v17_translation"]
    if "receptive" in v17_ta:
        ta_data["translate"]["v17_translation"] = v17_ta.replace(
            "விசுவாசமும் receptive இதயங்களும் கொண்ட எங்களுக்கு",
            "விசுவாசமும் ஏற்கும் மனமும் கொண்ட எங்களுக்கு"
        )
        save_json(ta_path, ta_data)

    # Bengali v19 wondrous -> বিস্ময়কর
    bn_path, bn_data = load_json("bn")
    v19_bn = bn_data["translate"]["v19_translation"]
    if "wondrous" in v19_bn:
        bn_data["translate"]["v19_translation"] = v19_bn.replace(
            "মহৎ ও wondrous লীলাসমূহ",
            "মহৎ ও বিস্ময়কর লীলাসমূহ"
        )
        save_json(bn_path, bn_data)

    # hne, mag, ne v3 exalted -> महान
    for lang in ["hne", "mag", "ne"]:
        p, d = load_json(lang)
        v3 = d["translate"]["v3_translation"]
        if "exalted" in v3:
            d["translate"]["v3_translation"] = v3.replace("exalted ऋषि", "महान ऋषि")
            save_json(p, d)

    # raj v10 sage -> मुनिवर
    raj_path, raj_data = load_json("raj")
    v10_raj = raj_data["translate"]["v10_translation"]
    if "sage" in v10_raj:
        raj_data["translate"]["v10_translation"] = v10_raj.replace("हे पूज्य sage,", "हे पूज्य मुनिवर,")
        save_json(raj_path, raj_data)

    # Chinese v17 receptive -> 受持
    zh_path, zh_data = load_json("zh")
    v17_zh = zh_data["translate"]["v17_translation"]
    if "receptive" in v17_zh:
        zh_data["translate"]["v17_translation"] = v17_zh.replace("以虔誠和 receptive 之心", "以虔誠和受持之心")
        save_json(zh_path, zh_data)

    # Kannada v1_sanskrit Gujarati characters replacement
    kn_path, kn_data = load_json("kn")
    v1_kn = kn_data["transliterate"]["v1_sanskrit"]
    if "\u0abf\u0aae" in v1_kn:
        kn_data["transliterate"]["v1_sanskrit"] = v1_kn.replace("\u0abf\u0aae", "\u0cbf\u0cae")
        save_json(kn_path, kn_data)
    # Tulu v1_sanskrit Gujarati characters replacement
    tcy_path, tcy_data = load_json("tcy")
    v1_tcy = tcy_data["transliterate"]["v1_sanskrit"]
    if "\u0abf\u0aae" in v1_tcy:
        tcy_data["transliterate"]["v1_sanskrit"] = v1_tcy.replace("\u0abf\u0aae", "\u0cbf\u0cae")
        save_json(tcy_path, tcy_data)

    # Bengali v3_sanskrit Devanagari replacement
    bn_path, bn_data = load_json("bn")
    v3_bn = bn_data["transliterate"]["v3_sanskrit"]
    if "मकल्प" in v3_bn:
        bn_data["transliterate"]["v3_sanskrit"] = v3_bn.replace("मकल्प", "মকল্প")
        save_json(bn_path, bn_data)

    # Assamese v3_sanskrit Devanagari replacement
    as_path, as_data = load_json("as")
    v3_as = as_data["transliterate"]["v3_sanskrit"]
    if "मकल्प" in v3_as:
        as_data["transliterate"]["v3_sanskrit"] = v3_as.replace("मकल्प", "মকল্প")
        save_json(as_path, as_data)

    # 3. Gate 4 Repairs (Parentheses balancer)
    paren_fixes = {
        "am": ("በዚያ የበላይ እውነት) ላይ", "በዚያ የበላይ እውነት ላይ"),
        "ur": ("اس پرم سچائی) پر", "اس پرم سچائی پر"),
        "be": ("над гэтай Вышэйшай Ісцінай) мы", "над гэтай Вышэйшай Ісцінай мы"),
        "bg": ("върху тази Върховна Истина), ние", "върху тази Върховна Истина, ние"),
        "tg": ("ба он Ҳақиқати Олӣ), мо", "ба он Ҳақиқати Олӣ, мо"),
        "uk": ("на ту Верховну Істину) ми", "на ту Верховну Істину ми"),
        "sr": ("na tu Vrhovnu Istinu), mi", "na tu Vrhovnu Istinu, mi"),
        "ckb": ("و ڕاستییە باڵایە)،", "و ڕاستییە باڵایە،"),
        "el": ("Ύψιστο Αληθές),", "Ύψιστο Αληθές,"),
        "hy": ("Ճշմարտության) վրա", "Ճշմարտության վրա"),
        "ka": ("ჭეშმარიტებაზე),", "ჭეშმარიტებაზე,"),
        "kk": ("Ақиқатқа),", "Ақиқатқа,"),
        "ky": ("Чындыкка) биз", "Чындыкка биз"),
        "lo": ("ຄວາມຈິງສູງສຸດ) ນັ້ນ", "ຄວາມຈິງສູງສຸດ ນັ້ນ"),
        "mk": ("Врховна Вистина),", "Врховна Вистина,"),
        "ps": ("اعلی حقیقت)،", "اعلی حقیقت،"),
        "ru": ("на эту Высшую Истину) мы", "на эту Высшую Истину мы"),
        "ar": ("العليا)، نحن نتأمل", "العليا، نحن نتأمل"),
        "mn": ("(Саакшат Парабрхама (Sākṣāt Parabrahma)-ыг", "(Саакшат Парабрхама / Sākṣāt Parabrahma)-ыг"),
    }
    for lang, (old_s, new_s) in paren_fixes.items():
        p, d = load_json(lang)
        v1 = d["translate"].get("v1_translation", "")
        if old_s in v1:
            d["translate"]["v1_translation"] = v1.replace(old_s, new_s)
            save_json(p, d)

    # v20_synonyms double parenthesis (Keśava))
    for lang in ["ar", "ur", "hy", "mn"]:
        p, d = load_json(lang)
        v20 = d["translate"].get("v20_synonyms", "")
        if "(Keśava))" in v20:
            d["translate"]["v20_synonyms"] = v20.replace("(Keśava))", "(Keśava)")
            save_json(p, d)

    # 4. Numeral Normalization for Badges and Titles
    digit_replacements = {
        "bn": [("২৩ শ্লোক", "23 শ্লোক")],
        "ckb": [("بەشی ١ · ٢٣ شلۆکا", "بەشی 1 · 23 شلۆکا"), ("بەشی ١:", "بەشی 1:")],
        "fa": [("فصل ۱ · ۲३ شلوکا", "فصل 1 · 23 شلوکا"), ("فصل ۱:", "فصل 1:")],
        "gu": [("અધ્યાય ૧ · ૨૩ શ્લોકો", "અધ્યાય 1 · 23 શ્લોકો"), ("અધ્યાય ૧:", "અધ્યાય 1:")],
        "hi": [("अध्याय १ · २३ श्लोक", "अध्याय 1 · 23 श्लोक"), ("अध्याय १:", "अध्याय 1:")],
        "kn": [("ಅಧ್ಯಾಯ ೧ · ೨೩ ಶ್ಲೋಕಗಳು", "ಅಧ್ಯಾಯ 1 · 23 ಶ್ಲೋಕಗಳು"), ("ಅಧ್ಯಾಯ ೧:", "ಅಧ್ಯಾಯ 1:")],
        "pa": [("ਅਧਿਆਇ ੧ · ੨੩ ਸ਼ਲੋਕ", "ਅਧਿਆਇ 1 · 23 ਸ਼ਲੋਕ"), ("ਅਧਿਆਇ ੧:", "ਅਧਿਆਇ 1:")],
        "ps": [("۲۳ شلوکونه", "23 شلوکونه")],
        "tcy": [("ಅಧ್ಯಾಯ ೧ · ೨೩ ಶ್ಲೋಕಲು", "ಅಧ್ಯಾಯ 1 · 23 ಶ್ಲೋಕಲು"), ("ಅధ్యಾಯ ೧:", "ಅధ్యಾಯ 1:")],
    }
    for lang, repls in digit_replacements.items():
        p, d = load_json(lang)
        modified = False
        for k in ["chapter_badge", "chapter_title"]:
            if k in d["translate"]:
                for old_val, new_val in repls:
                    if old_val in d["translate"][k]:
                        d["translate"][k] = d["translate"][k].replace(old_val, new_val)
                        modified = True
        if modified:
            save_json(p, d)

    print("[SUCCESS] All Chapter 1 surgical repairs completed!")

if __name__ == "__main__":
    main()
