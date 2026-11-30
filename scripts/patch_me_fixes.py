# -*- coding: utf-8 -*-
import json
from pathlib import Path

json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def patch_file(code, replacements):
    p = json_dir / f"{code}_base.json"
    if not p.exists():
        print(f"File not found: {p}")
        return
    data = json.load(open(p, encoding="utf-8"))
    tr = data["translate"]
    
    count = 0
    for key, old_s, new_s in replacements:
        if key in tr and old_s in tr[key]:
            tr[key] = tr[key].replace(old_s, new_s)
            print(f"[{code}][{key}] Replaced: '{old_s}' -> '{new_s}'")
            count += 1
        else:
            print(f"[NOTE] [{code}][{key}] Did not find: '{old_s}'")
            
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{code}] Saved {count} replacements.\n")

# 1. Hebrew
patch_file("he", [
    ("v10_translation", "מבורכים רק בתוחלת חיים קצרה", "ניחנו רק בתוחלת חיים קצרה"),
    ("v18_translation", "הלילות (leelas) המבורכים", "מעשי השעשועים (leelas) המבורכים"),
    ("v19_translation", "לילות הנשגבים והמופלאים", "מעשי השעשועים הנשגבים והמופלאים"),
    ("v23_translation", "פריי טל לנו", "אנא ספר לנו")
])

# 2. Kurdish Sorani
patch_file("ckb", [
    ("chapter_title", "موقەدەسەکان", "حەکیمەکان"),
    ("chapter_intro", "موقەدەسە بەڕێزەکان", "حەکیمە بەڕێزەکان"),
    ("v3_translation", "ئێلێکسیر (elixir)", "شەرابە نەمرییەکەی"),
    ("v4_translation", "موقەدەسە گەورەکان", "حەکیمە گەورەکان"),
    ("v5_translation", "موقەدەسەکان", "حەکیمەکان"),
    ("v6_translation", "موقەدەسەکان وتیان", "حەکیمەکان وتیان"),
    ("v7_translation", "موقەدەسە ڕۆشنبیرەکانی تر", "حەکیمە ڕۆشنبیرەکانی تر"),
    ("v10_translation", "تەنها بە تەمەنێکی کورت بەرەکەتدار کراون.", "تەنها تەمەنێکی کورتیان هەیە."),
    ("v23_translation", "پرای تێڵ ئەس", "تکایە پێمان بڵێ"),
    ("colophon_translation", "موقەدەسەکان", "حەکیمەکان")
])

# 3. Urdu
patch_file("ur", [
    ("v2_translation", "مطلق مبارکباد", "مطلق سعادت"),
    ("v17_translation", "روشن خیال درویشوں", "روشن خیال رشیوں")
])

# 4. Persian
patch_file("fa", [
    ("v10_translation", "برکت یافته‌اند", "برخوردارند"),
    ("v17_translation", "پذیرا", "پذیرنده")
])

# 5. Turkish
patch_file("tr", [
    ("v1_translation", "bilicileri", "görenleri"),
    ("v7_translation", "Vedik bilicilerin", "Vedik görenlerin")
])

# 6. Azerbaijani
patch_file("az", [
    ("v1_translation", "o Ali Həqiqət üzərində biz düşünürük.", "o Ali Həqiqət (Sākṣāt Parabrahma) üzərində biz düşünürük."),
    ("v10_translation", "yalnız qısa bir ömürlə mübarəkdir.", "yalnız qısa bir ömürə sahibdirlər.")
])

# 7. Uzbek
patch_file("uz", [
    ("v2_translation", "mutlaq xayr-ehson ato etuvchi", "mutlaq saodat ato etuvchi")
])

# 8. Kazakh
patch_file("kk", [
    ("v18_translation", "Лорд Шри Харидің", "Ие Шри Харидің"),
    ("v20_translation", "Лорд Кешава, Лорд Баларамамен", "Ие Кешава, Ие Баларамамен"),
    ("v21_translation", "Лорд Вишнудың", "Ие Вишнудың")
])

# 9. Kyrgyz
patch_file("ky", [
    ("v1_translation", "от (жарык)", "жарык"),
    ("v22_translation", "Провидение", "Кудайдын камкордугу")
])

# 10. Tajik
patch_file("tg", [
    ("chapter_intro", "трансценденталии", "фаротарӣ"),
    ("v3_translation", "трансценденталии", "фаротарӣ"),
    ("v10_translation", "инсонҳо танҳо бо умри кӯтоҳ баракат ёфтаанд", "инсонҳо танҳо умри кӯтоҳ доранд"),
    ("v18_translation", "трансценденталии", "фаротарӣ"),
    ("v18_translation", "Лорд Шри Ҳариро", "Парвардигор Шри Ҳариро"),
    ("v20_translation", "Лорд Кешава", "Парвардигор Кешава"),
    ("v20_translation", "Лорд Баларама", "Парвардигор Баларама"),
    ("v21_translation", "Лорд Вишну", "Парвардигор Вишну")
])

# 11. Pashto
patch_file("ps", [
    ("v10_translation", "لنډ عمر برکت لري", "لنډ عمر لري")
])

# 12. Kurdish Kurmanji
patch_file("ku-Latn", [
    ("chapter_intro", "transendental", "der-cîhanî"),
    ("v1_translation", "Transcendent", "Der-cîhanî"),
    ("v1_translation", "transendental", "der-cîhanî"),
    ("v3_translation", "transendental", "der-cîhanî"),
    ("v18_translation", "transendental", "der-cîhanî")
])

print("All Middle Eastern and Central Asian fixes applied successfully.")
