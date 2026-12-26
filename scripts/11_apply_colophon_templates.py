# -*- coding: utf-8 -*-
"""
11_apply_colophon_templates.py
Deterministically applies canonical colophon_translation from
config/colophon_templates.json across all Skandhas, chapters, and languages.

Usage:
  python scripts/11_apply_colophon_templates.py
"""
import json
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons"
TEMPLATES_PATH = PROJECT_ROOT / "config" / "colophon_templates.json"


def main():
    templates = json.loads(TEMPLATES_PATH.read_text(encoding="utf-8"))
    total_scanned = 0
    total_updated = 0
    by_sk = {}

    for sk_dir in sorted(JSONS_DIR.glob("sk*")):
        if not sk_dir.is_dir():
            continue
        sk_upd = 0
        for ch_dir in sorted(sk_dir.glob("ch*")):
            if not ch_dir.is_dir():
                continue
            en_p = ch_dir / "en_base.json"
            if not en_p.exists():
                continue
            en_meta = json.loads(en_p.read_text(encoding="utf-8")).get("meta", {})
            sk_num = str(en_meta.get("skandha_num") or sk_dir.name.lstrip("sk"))
            ch_num = str(en_meta.get("chapter_num") or int(ch_dir.name.lstrip("ch")))

            for fp in sorted(ch_dir.glob("*_base.json")):
                total_scanned += 1
                lang = fp.stem.replace("_base", "")
                entry = templates.get(lang)
                if not entry:
                    continue
                sk_ord = entry["sk_ordinals"].get(sk_num)
                ch_ord = entry["ch_ordinals"].get(ch_num)
                if not sk_ord or not ch_ord:
                    continue
                new_col = entry["template"].format(sk_ord=sk_ord, ch_ord=ch_ord)

                doc = json.loads(fp.read_text(encoding="utf-8"))
                tr = doc.get("translate", {})
                if tr.get("colophon_translation") != new_col:
                    tr["colophon_translation"] = new_col
                    fp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    total_updated += 1
                    sk_upd += 1
        by_sk[sk_dir.name] = sk_upd

    print(f"Scanned {total_scanned} files, updated {total_updated} colophons:")
    for sk, cnt in sorted(by_sk.items()):
        print(f"  {sk}: {cnt} updated")


if __name__ == "__main__":
    main()
