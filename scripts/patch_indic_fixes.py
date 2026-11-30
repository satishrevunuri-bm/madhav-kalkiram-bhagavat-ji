# -*- coding: utf-8 -*-
import json
from pathlib import Path

json_dir = Path("madhav-kalkiram-bhagavat-ji/src/jsons/sk1/ch01")

def patch_file(code, replacements):
    p = json_dir / f"{code}_base.json"
    data = json.load(open(p, encoding="utf-8"))
    tr = data["translate"]
    
    count = 0
    for key, old_s, new_s in replacements:
        if key in tr and old_s in tr[key]:
            tr[key] = tr[key].replace(old_s, new_s)
            print(f"[{code}][{key}] Replaced: '{old_s}' -> '{new_s}'")
            count += 1
        else:
            print(f"[FAILED] [{code}][{key}] Could not find: '{old_s}'")
            print(f"   Current val: {repr(tr.get(key))}")
            
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{code}] Successfully saved {count} replacements.\n")

# 1. Marathi
patch_file("mr", [
    ("v23_translation", 
     "प्राय टेल अस, ओ वाईस वन: नाऊ दॅट श्री कृष्णा, द सुप्रीम मास्टर ऑफ ऑल योगा अँड द डिवाइन शील्ड ऑफ धर्मा, हॅज रिटर्न टू हिज ओन इटर्नल अबोड, अनटो व्हूज शेल्टर हॅव द प्रिन्सिपल्स ऑफ धर्मा नाऊ टेकन रेफ्युज?",
     "कृपया आम्हाला सांगा, हे ज्ञानी: आता जेव्हा श्री कृष्ण, सर्व योगांचे परम स्वामी आणि धर्माचे दिव्य कवच, आपल्या स्वतःच्या शाश्वत धामात परतले आहेत, तेव्हा धर्माच्या तत्त्वांनी कोणाचा आश्रय घेतला आहे?")
])

# 2. Punjabi
patch_file("pa", [
    ("v18_translation", "ਪਾਰਦਰਸ਼ੀ", "ਅਲੌਕਿਕ"),
    ("v22_translation", "ਪ੍ਰੋਵਿਡੈਂਸ", "ਈਸ਼ਵਰੀ ਵਿਧਾਨ")
])

# 3. Maithili
patch_file("mai", [
    ("v19_translation", "आध्यात्मिक रक्षक अभिलाषी", "आध्यात्मिक रसक अभिलाषी")
])

# 4. Gujarati
patch_file("gu", [
    ("v1_translation", "હું ભગવાન શ્રી વાસુદેવને મારા નમ્ર પ્રણામ કરું છું.", "અમે ભગવાન શ્રી વાસુદેવને અમારા નમ્ર પ્રણામ કરીએ છીએ."),
    ("v1_translation", "તે પરમ સત્ય, પરમ સત્યના સાક્ષાત્ સ્વરૂપનું અમે ધ્યાન કરીએ છીએ.", "તે પરમ સત્ય (Sākṣāt Parabrahma)નું અમે ધ્યાન કરીએ છીએ.")
])

# 5. Awadhi
patch_file("awa", [
    ("v10_translation", "मनुष्यन के केवल कम आयु मिलल ह", "मनुष्यन के आयु बहुत कम होत ह")
])

print("All Indic fixes applied successfully.")
