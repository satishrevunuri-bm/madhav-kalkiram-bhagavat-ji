#!/usr/bin/env python3
"""
22_prepare_stage_s_hardening.py — Zero-token bundler for Stage S2 Targeted Hardening.

Reads metrics/sk<N>_ledger.json, selects non_publishable chapters by group/tier,
and packs 1 language per worker (batching ~150-200 verses per worker) with:
  - Compact Language Card from config/language_cards/<lang>.json
  - Language-level S1 audit summary & chapter-level defect notes
  - 5-6 verse same-language Gold Anchor from that language's OWN highest-scoring chapter
  - Verified en_base.json + Sanskrit IAST transliterate + current <lang>_base.json
    (NO sister-language pivot like hi_base -> zero cross-language contamination;
     NO colophon_translation -> 100% protected)

Usage:
  python scripts/22_prepare_stage_s_hardening.py --skandha 1 --group regional-in --tiers 1 --wave wave1
  python scripts/22_prepare_stage_s_hardening.py --skandha 1 --group regional-in --tiers 2,3 --wave wave2
"""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARD_KEEP_KEYS = (
    "lang_code",
    "language",
    "script_group",
    "core_sacred_glossary",
    "global_hard_bans",
    "honorific_notes",
    "register_notes",
    "script_rules",
    "notes",
)


def load_compact_card(lang: str) -> dict:
    p = ROOT / "config" / "language_cards" / f"{lang}.json"
    card = json.loads(p.read_text(encoding="utf-8"))
    return {k: card[k] for k in CARD_KEEP_KEYS if k in card}


def get_verse_nums(tr: dict) -> list[int]:
    nums = []
    for k in tr:
        m = re.fullmatch(r"v(\d+)_translation", k)
        if m:
            nums.append(int(m.group(1)))
    return sorted(nums)


def pick_gold_anchor(sk: int, lang: str, ldata: dict, max_verses: int = 6) -> dict:
    """Pick 5-6 exemplary verses from THIS language's own highest-scoring chapter."""
    best_ch = None
    best_score = -1.0
    for ch, cdata in ldata["chapters"].items():
        avg = cdata.get("ch_avg")
        if isinstance(avg, (int, float)) and avg > best_score:
            best_score = avg
            best_ch = ch
    if not best_ch:
        return {}

    p = ROOT / "src" / "jsons" / f"sk{sk}" / best_ch / f"{lang}_base.json"
    if not p.exists():
        return {}
    tr = json.loads(p.read_text(encoding="utf-8")).get("translate", {})
    cdata = ldata["chapters"][best_ch]
    sampled = cdata.get("sampled_verses", {})

    # Prefer highest-scoring sampled verses first, then fill with representative verses
    ranked = sorted(
        [(vdata.get("min", 0), vid) for vid, vdata in sampled.items() if re.fullmatch(r"v\d+", vid)],
        reverse=True,
    )
    chosen_ids = [vid for _, vid in ranked[:max_verses]]
    if len(chosen_ids) < max_verses:
        for vn in get_verse_nums(tr):
            vid = f"v{vn}"
            if vid not in chosen_ids:
                chosen_ids.append(vid)
            if len(chosen_ids) >= max_verses:
                break

    verses = []
    for vid in chosen_ids:
        k = f"{vid}_translation"
        if k in tr and tr[k]:
            verses.append({"id": f"{best_ch}:{vid}", "text": tr[k]})

    return {
        "source_chapter": best_ch,
        "source_ch_avg": round(best_score, 1),
        "note": "Use ONLY for authentic native orthography, verb auxiliaries, case endings, and honorific style.",
        "verses": verses,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument(
        "--group",
        default="regional-in",
        choices=["regional-in", "indian", "global", "all"],
        help="Language group filter",
    )
    parser.add_argument("--langs", default="", help="Optional comma-separated explicit language list")
    parser.add_argument("--max-lang-avg", type=float, default=80.0, help="Only include languages with lang_avg < threshold (0 = no cap)")
    parser.add_argument("--tiers", default="1", help="Comma-separated red tiers to include: 1 (avg<75), 2 (75-79 & min<70), 3 (80+ & min<70)")
    parser.add_argument("--max-verses-per-worker", type=int, default=180, help="Target max verses batched per single-language worker")
    parser.add_argument("--wave", default="wave1", help="Wave name for output dirs (wave1_in / wave1_out)")
    args = parser.parse_args()

    sk = args.skandha
    ledger_path = ROOT / "metrics" / f"sk{sk}_ledger.json"
    if not ledger_path.exists():
        raise SystemExit(f"Missing {ledger_path}. Run scripts/21_sync_metrics_ledger.py first.")
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))

    tiers = {int(t.strip()) for t in args.tiers.split(",") if t.strip()}
    explicit_langs = {l.strip() for l in args.langs.split(",") if l.strip()}

    out_base = ROOT / "dist_audit" / f"sk{sk}" / "stage_s"
    in_dir = out_base / f"{args.wave}_in"
    out_dir = out_base / f"{args.wave}_out"
    in_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Clear stale bundle JSONs in in_dir
    for old in in_dir.glob("*.json"):
        old.unlink()

    manifest_workers = []
    total_chapters = 0
    total_verses = 0

    for lang in sorted(ledger["languages"].keys()):
        ldata = ledger["languages"][lang]
        if explicit_langs:
            if lang not in explicit_langs:
                continue
        else:
            if args.group == "regional-in":
                is_reg_in = (ldata["track"] == "indian" and ldata["role"] == "sibling" and lang != "si") or lang == "lus"
                if not is_reg_in:
                    continue
            elif args.group == "indian":
                if ldata["track"] != "indian":
                    continue
            elif args.group == "global":
                if ldata["track"] != "global":
                    continue
            if args.max_lang_avg > 0:
                lavg = ldata.get("lang_avg")
                if lavg is None or lavg >= args.max_lang_avg:
                    continue

        # Select non_publishable chapters matching requested tiers
        target_chs = []
        for ch in ledger["chapters"]:
            cdata = ldata["chapters"][ch]
            if cdata.get("status") == "non_publishable" and cdata.get("tier") in tiers:
                target_chs.append((ch, cdata))

        if not target_chs:
            continue

        # Pack into single-language batches respecting max_verses_per_worker
        batches = []
        cur_batch = []
        cur_v = 0
        for ch, cdata in target_chs:
            vc = cdata["total_verses"]
            if cur_batch and (cur_v + vc > args.max_verses_per_worker):
                batches.append(cur_batch)
                cur_batch = []
                cur_v = 0
            cur_batch.append((ch, cdata))
            cur_v += vc
        if cur_batch:
            batches.append(cur_batch)

        card = load_compact_card(lang)
        anchor = pick_gold_anchor(sk, lang, ldata, max_verses=6)

        for idx, batch in enumerate(batches, 1):
            wid = f"{lang}_w{idx}" if len(batches) > 1 else lang
            ch_payloads = []
            batch_v = 0
            for ch, cdata in batch:
                en_data = json.loads((ROOT / "src" / "jsons" / f"sk{sk}" / ch / "en_base.json").read_text(encoding="utf-8"))
                lg_data = json.loads((ROOT / "src" / "jsons" / f"sk{sk}" / ch / f"{lang}_base.json").read_text(encoding="utf-8"))
                en_tr = en_data.get("translate", {})
                en_tl = en_data.get("transliterate", {})
                lg_tr = lg_data.get("translate", {})

                vnums = get_verse_nums(en_tr)
                batch_v += len(vnums)
                verses = []
                for vn in vnums:
                    tk = f"v{vn}_translation"
                    tlk = f"v{vn}_transliteration"
                    verses.append({
                        "v": vn,
                        "key": tk,
                        "iast": en_tl.get(tlk, ""),
                        "en": en_tr.get(tk, ""),
                        "current": lg_tr.get(tk, ""),
                    })

                s1_findings = []
                for vid, vinfo in sorted(cdata.get("sampled_verses", {}).items()):
                    if vinfo.get("min", 100) < 85 or vinfo.get("note"):
                        s1_findings.append({
                            "id": f"{ch}:{vid}",
                            "min": vinfo.get("min"),
                            "note": vinfo.get("note", ""),
                        })

                ch_payloads.append({
                    "chapter": ch,
                    "tier": cdata.get("tier"),
                    "ch_avg": cdata.get("ch_avg"),
                    "ch_min": cdata.get("ch_min"),
                    "s1_findings": s1_findings,
                    "chapter_title": {
                        "en": en_tr.get("chapter_title", ""),
                        "current": lg_tr.get("chapter_title", ""),
                    },
                    "chapter_intro": {
                        "en": en_tr.get("chapter_intro", ""),
                        "current": lg_tr.get("chapter_intro", ""),
                    },
                    "verses": verses,
                })

            bundle = {
                "worker_id": wid,
                "skandha": sk,
                "wave": args.wave,
                "lang": lang,
                "language": card.get("language", lang),
                "script_group": card.get("script_group", ""),
                "total_verses": batch_v,
                "chapters_list": [c["chapter"] for c in ch_payloads],
                "language_card": card,
                "lang_audit_summary": ldata.get("summary", ""),
                "gold_anchor": anchor,
                "targets": ch_payloads,
            }
            bundle_path = in_dir / f"{wid}.json"
            bundle_path.write_text(json.dumps(bundle, ensure_ascii=False, indent=2), encoding="utf-8")

            manifest_workers.append({
                "worker_id": wid,
                "lang": lang,
                "chapters": [c["chapter"] for c in ch_payloads],
                "verses": batch_v,
                "in_file": str(bundle_path.relative_to(ROOT)).replace("\\", "/"),
                "out_file": str((out_dir / f"{wid}.json").relative_to(ROOT)).replace("\\", "/"),
            })
            total_chapters += len(ch_payloads)
            total_verses += batch_v

    manifest = {
        "skandha": sk,
        "wave": args.wave,
        "group": args.group,
        "tiers": sorted(tiers),
        "max_lang_avg": args.max_lang_avg,
        "worker_count": len(manifest_workers),
        "total_chapters": total_chapters,
        "total_verses": total_verses,
        "workers": manifest_workers,
    }
    (in_dir / "_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"Prepared Stage S2 [{args.wave}] for Sk{sk}: "
        f"{len(manifest_workers)} workers | {total_chapters} chapters | {total_verses} verses"
    )
    print(f"Manifest: {in_dir / '_manifest.json'}")


if __name__ == "__main__":
    main()
