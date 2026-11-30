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
            print(f"[NOTE] [{code}][{key}] Did not find: '{old_s}' (might already be fixed or differ slightly)")
            
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[{code}] Saved {count} replacements.\n")

# French
patch_file("fr", [
    ("v1_translation", "nos humbles hommages", "nos humbles prosternations"),
    ("v2_translation", "une auspicieuse absolue", "une félicité absolue"),
    ("v10_translation", "ne sont bénis que d'une courte durée de vie", "n'ont qu'une courte durée de vie"),
    ("v17_translation", "réceptifs", "ouverts"),
    ("v18_translation", "divertissements tout-propices", "lilas tout-propices"),
    ("v19_translation", "divertissements sublimes et merveilleux", "lilas sublimes et merveilleux")
])

# German
patch_file("de", [
    ("v10_translation", "gesegnet", "ausgestattet"),
    ("v8_translation", "Präzeptoren", "Lehrmeister")
])

# Italian
patch_file("it", [
    ("v1_translation", "Verità Suprema Stessa", "Verità Suprema (Sākṣāt Parabrahma)"),
    ("v2_translation", "treplici miserie", "triplici miserie"),
    ("v10_translation", "sono benedetti con una vita breve", "hanno una vita breve")
])

# Portuguese
patch_file("pt", [
    ("v10_translation", "abençoados com uma vida curta", "possuem uma vida curta"),
    ("v16_translation", "cuja santa renome", "cujo santo renome")
])

# Dutch
patch_file("nl", [
    ("v10_translation", "slechts gezegend met een korte levensduur", "slechts een korte levensduur beschoren zijn"),
    ("v14_translation", "chant", "uitspreekt")
])

# Polish
patch_file("pl", [
    ("v10_translation", "obdarzone jedynie krótkim życiem", "mające jedynie krótkie życie")
])

# Ukrainian
patch_file("uk", [
    ("v1_translation", "на ту Верховну Істину ми медитуємо.", "на ту Верховну Істину (Sākṣāt Parabrahma) ми медитуємо."),
    ("v10_translation", "людські істоти благословенні лише коротким життям.", "людські істоти наділені лише коротким життям."),
    ("v16_translation", "нечистот", "скверни")
])

# Romanian
patch_file("ro", [
    ("v1_translation", "auto-efervescent", "auto-strălucitor"),
    ("v3_translation", "Curând", "Curgând"),
    ("v10_translation", "sunt binecuvântate doar cu o durată scurtă de viață", "au doar o durată scurtă de viață"),
    ("v17_translation", "receptive", "primitoare"),
    ("v18_translation", "leela-urile", "jocurile divine"),
    ("v19_translation", "leela-urile", "jocurile divine")
])

# Hungarian
patch_file("hu", [
    ("v10_translation", "megáldva", "adatott")
])

# Norwegian
patch_file("no", [
    ("v10_translation", "velsignet med kun en kort levetid", "har kun en kort levetid")
])

# Indonesian
patch_file("id", [
    ("v10_translation", "diberkahi dengan umur yang pendek", "memiliki umur yang pendek"),
    ("v17_translation", "reseptif", "terbuka")
])

# Malay
patch_file("ms", [
    ("v10_translation", "diberkati dengan jangka hayat yang pendek sahaja", "memiliki jangka hayat yang pendek sahaja")
])

# Vietnamese
patch_file("vi", [
    ("v3_translation", "những linh hồn chu đáo và sùng kính", "những linh hồn sâu sắc và sùng kính"),
    ("v10_translation", "chỉ được ban phước với tuổi thọ ngắn ngủi", "chỉ có tuổi thọ ngắn ngủi"),
    ("v18_translation", "những thú tiêu khiển đầy cát tường", "những hoạt động thiêng liêng đầy cát tường"),
    ("v19_translation", "những thú tiêu khiển siêu phàm, kỳ diệu", "những hoạt động thiêng liêng siêu phàm, kỳ diệu")
])

# Finnish
patch_file("fi", [
    ("v16_translation", "pyhittäviä kunnioita", "pyhittäviä kunniatekoja"),
    ("v21_translation", "jumalallisiin kunnioihin", "jumalalliseen kunniaan")
])

# Swedish
patch_file("sv", [
    ("v10_translation", "välsignade med endast en kort livslängd", "har endast en kort livslängd")
])

# Danish
patch_file("da", [
    ("v10_translation", "velsignede med kun en kort levetid", "har kun en kort levetid")
])

# Czech
patch_file("cs", [
    ("v10_translation", "požehnány pouze krátkým životem", "obdařeny pouze krátkým životem")
])

# Greek
patch_file("el", [
    ("v1_translation", "αυτο-αναβράζον", "αυτοφώτιστο"),
    ("v10_translation", "ευλογημένα με σύντομη ζωή", "έχουν σύντομη ζωή")
])

print("World fixes completed.")
