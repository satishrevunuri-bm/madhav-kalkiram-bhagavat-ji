#!/usr/bin/env python3
"""Validate/apply Flagship Pivot fixes (Stages G1-G3, 10 Global + 4 Indian) and prepare compact sibling bundles (Stage G4)."""

import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_DIR = ROOT / "config" / "language_cards"
FAMILIES_PATH = ROOT / "config" / "global_pivot_families.json"


def _is_word_char(ch: str) -> bool:
    return ch.isalnum() or ch == "_" or unicodedata.category(ch) in ("Mn", "Mc")


def _has_whole_word_ban(text: str, ban: str) -> bool:
    if not ban:
        return False
    for m in re.finditer(re.escape(ban), text, re.IGNORECASE):
        s, e = m.start(), m.end()
        if s > 0 and _is_word_char(text[s - 1]):
            continue
        if e < len(text) and _is_word_char(text[e]):
            continue
        return True
    return False


def check_text_bans(text: str, script_group: str, hard_bans: list[str]) -> list[str]:
    errs = []
    if not isinstance(text, str) or not text.strip():
        return ["empty_or_non_string"]
    if "—" in text:
        errs.append("em_dash")
    if " / " in text:
        errs.append("spaced_slash")
    if "*" in text:
        errs.append("asterisk")
    if "..." in text or "…" in text:
        errs.append("ellipsis")
    if script_group != "non_indian_non_latin_iast" and ("(" in text or ")" in text):
        errs.append("unpermitted_parens")
    if script_group == "indian_pure_native" and re.search(r"[A-Za-z]", text):
        errs.append("latin_in_indian")
    for ban in hard_bans:
        if _has_whole_word_ban(text, ban):
            errs.append(f"hard_ban:{ban}")
    return errs


def compact_card(card: dict) -> dict:
    return {
        "lang_code": card.get("lang_code", ""),
        "language": card.get("language", ""),
        "script_group": card.get("script_group", ""),
        "core_sacred_glossary": card.get("core_sacred_glossary", {}),
        "global_hard_bans": card.get("global_hard_bans", []),
    }


def verify_config() -> None:
    cfg = json.loads(FAMILIES_PATH.read_text(encoding="utf-8"))
    a1_covered = set(cfg.get("a1_covered_languages", ["en", "te"]))
    stage_g_pivots = []
    stage_a1_pivots = []
    siblings = []
    for fam in cfg["families"]:
        if fam.get("pivot_source") == "stage_a1":
            stage_a1_pivots.append(fam["pivot"])
        else:
            stage_g_pivots.append(fam["pivot"])
        siblings.extend(fam["siblings"])
    all_stage_g = stage_g_pivots + siblings
    dupes = [x for x in set(all_stage_g + stage_a1_pivots) if (all_stage_g + stage_a1_pivots).count(x) > 1]

    expected_cards = {p.stem for p in sorted(CARDS_DIR.glob("*.json")) if p.stem not in a1_covered}
    missing = sorted(expected_cards - set(all_stage_g))
    extra = sorted(set(all_stage_g) - expected_cards)
    overlap_a1 = sorted(set(all_stage_g) & a1_covered)
    missing_a1_pivots = sorted(set(stage_a1_pivots) - a1_covered)
    print(
        f"Config verify: {len(cfg['families'])} families | {len(stage_g_pivots)} Stage-G pivots | "
        f"{len(stage_a1_pivots)} Stage-A1 pivots ({stage_a1_pivots}) | {len(siblings)} siblings | "
        f"total={len(all_stage_g) + len(a1_covered)} (Stage-G={len(all_stage_g)} + Stage-A1={len(a1_covered)})"
    )
    print(f"  dupes={dupes} | missing={missing} | extra={extra} | overlap_a1={overlap_a1} | missing_a1_pivots={missing_a1_pivots}")
    if dupes or missing or extra or overlap_a1 or missing_a1_pivots:
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--verify-config", action="store_true")
    parser.add_argument("--apply-pivots", action="store_true", help="Validate & merge final/fixed pivot JSONs into src/jsons/sk<S>/")
    parser.add_argument("--build-siblings", action="store_true", help="Build compact sibling bundles in dist_audit/sk<S>/stage_g/sibling_in/")
    parser.add_argument("--track", choices=["all", "global", "indian"], default="all", help="Filter families by track (default: all)")
    args = parser.parse_args()

    if args.verify_config:
        verify_config()
        if not args.apply_pivots and not args.build_siblings:
            return

    sk = f"sk{args.skandha}"
    jsons_dir = ROOT / "src" / "jsons" / sk
    stage_g = ROOT / "dist_audit" / sk / "stage_g"
    scores_dir = stage_g / "scores"
    fixed_dir = stage_g / "fixed"
    final_dir = stage_g / "final"
    sibling_in_dir = stage_g / "sibling_in"

    cfg = json.loads(FAMILIES_PATH.read_text(encoding="utf-8"))
    families = [f for f in cfg["families"] if args.track == "all" or f.get("track", "global") == args.track]
    chapters = sorted(p.name for p in jsons_dir.iterdir() if p.is_dir() and p.name.startswith("ch"))

    # Track pivot changes per pivot: list of (ch, key, note)
    pivot_deltas: dict[str, list[dict]] = {}

    for fam in families:
        pivot = fam["pivot"]
        if fam.get("pivot_source") == "stage_a1":
            print(f"Pivot {pivot:5s} ({fam['id']}): pivot_source=stage_a1 (already applied in Stage A1; skipping G1-G3 pivot apply)")
            continue
        card = json.loads((CARDS_DIR / f"{pivot}.json").read_text(encoding="utf-8"))
        sg = card.get("script_group", "")
        bans = card.get("global_hard_bans", [])
        deltas = []
        pivot_errs = []
        applied_count = 0

        for ch in chapters:
            cand_path = final_dir / f"{pivot}_{ch}.json"
            if not cand_path.exists():
                cand_path = fixed_dir / f"{pivot}_{ch}.json"
            if not cand_path.exists():
                continue

            try:
                cand = json.loads(cand_path.read_text(encoding="utf-8"))
            except Exception as e:
                pivot_errs.append(f"{ch}:json_error:{e}")
                continue
            if "translate" in cand and isinstance(cand["translate"], dict):
                cand = cand["translate"]

            score_notes = {}
            sp = scores_dir / f"{pivot}_{ch}.json"
            if sp.exists():
                try:
                    sdata = json.loads(sp.read_text(encoding="utf-8"))
                    if isinstance(sdata, list):
                        for row in sdata:
                            k = row.get("key") or (f"v{row['v']}_translation" if "v" in row else "")
                            if k and row.get("note"):
                                score_notes[k] = row["note"]
                except Exception:
                    pass

            base_path = jsons_dir / ch / f"{pivot}_base.json"
            doc = json.loads(base_path.read_text(encoding="utf-8"))
            en_doc = json.loads((jsons_dir / ch / "en_base.json").read_text(encoding="utf-8"))
            modified = False

            for k, new_val in cand.items():
                if not (k in ("chapter_title", "chapter_intro") or k.endswith("_translation")):
                    continue
                old_val = doc["translate"].get(k)
                if old_val == new_val:
                    continue
                errs = check_text_bans(new_val, sg, bans)
                if errs:
                    pivot_errs.append(f"{ch}:{k}: {','.join(errs)}")
                    continue
                deltas.append({
                    "id": f"{ch}:{k}",
                    "en": en_doc["translate"].get(k, ""),
                    "pivot_note": score_notes.get(k, "register/calque/fluency polish"),
                })
                if args.apply_pivots:
                    doc["translate"][k] = new_val
                    modified = True
                    applied_count += 1

            if args.apply_pivots and modified:
                base_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        pivot_deltas[pivot] = deltas
        print(f"Pivot {pivot:5s} ({fam['id']}): deltas={len(deltas):4d} | applied={applied_count:4d} | errs={len(pivot_errs)}")
        if pivot_errs:
            print(f"  ERRS ({pivot}): {pivot_errs[:5]}")

    if args.build_siblings:
        sibling_in_dir.mkdir(parents=True, exist_ok=True)
        # Collect high-impact (must_change + should_review, min < 75) items from scores/ per pivot
        # so sibling bundles stay compact (~20-70KB) and work even after pivots are applied.
        fam_spot_items: dict[str, list[dict]] = {}
        stage_a1_scores_dir = ROOT / "dist_audit" / sk / "stage_a1" / "scores"
        axes_5 = ("noun_term", "verb_choice", "case_connector", "readability", "spiritual_language")
        for fam in families:
            pivot = fam["pivot"]
            is_a1_pivot = fam.get("pivot_source") == "stage_a1"
            items = []
            for ch in chapters:
                sp = (stage_a1_scores_dir / f"{ch}_{pivot}_scores.json") if is_a1_pivot else (scores_dir / f"{pivot}_{ch}.json")
                if not sp.exists():
                    continue
                try:
                    sdata = json.loads(sp.read_text(encoding="utf-8"))
                except Exception:
                    continue
                if isinstance(sdata, dict):
                    sdata = sdata.get("scores") or sdata.get("verses") or sdata.get("items") or []
                if not isinstance(sdata, list):
                    continue
                en_doc = json.loads((jsons_dir / ch / "en_base.json").read_text(encoding="utf-8"))
                piv_doc = json.loads((jsons_dir / ch / f"{pivot}_base.json").read_text(encoding="utf-8")) if is_a1_pivot else None
                for row in sdata:
                    if not isinstance(row, dict):
                        continue
                    axis_vals = [row[a] for a in axes_5 if isinstance(row.get(a), (int, float))]
                    m = row.get("min", min(axis_vals) if axis_vals else 100)
                    band = row.get("band", "")
                    if m < 75 or band in ("must_change", "should_review"):
                        k = row.get("key") or (f"v{row['v']}_translation" if "v" in row else "")
                        if k:
                            entry = {
                                "id": f"{ch}:{k}",
                                "en": en_doc["translate"].get(k, ""),
                                "pivot_note": row.get("note", "register/calque/grammar check"),
                            }
                            if piv_doc is not None:
                                entry["pivot_text"] = piv_doc["translate"].get(k, "")
                            items.append(entry)
            fam_spot_items[pivot] = items
            print(f"Sibling spot-check queue for {pivot:3s} ({fam['id']}): {len(items)} items (min<75)")

        total_bundles = 0
        sizes = []
        for fam in families:
            pivot = fam["pivot"]
            items = fam_spot_items.get(pivot, [])
            for sib in fam["siblings"]:
                card = json.loads((CARDS_DIR / f"{sib}.json").read_text(encoding="utf-8"))
                by_ch_cache = {}
                spot_checks = []
                for d in items:
                    ch, k = d["id"].split(":", 1)
                    if ch not in by_ch_cache:
                        by_ch_cache[ch] = json.loads((jsons_dir / ch / f"{sib}_base.json").read_text(encoding="utf-8"))["translate"]
                    sc = {
                        "id": d["id"],
                        "en": d["en"],
                        "pivot_note": d["pivot_note"],
                        "current": by_ch_cache[ch].get(k, ""),
                    }
                    if "pivot_text" in d:
                        sc["pivot_text"] = d["pivot_text"]
                    spot_checks.append(sc)
                bundle = {
                    "lang": sib,
                    "family": fam["name"],
                    "pivot": pivot,
                    "script_group": card.get("script_group", ""),
                    "card": compact_card(card),
                    "spot_checks": spot_checks,
                }
                out_path = sibling_in_dir / f"{sib}.json"
                raw = json.dumps(bundle, ensure_ascii=False, separators=(",", ":"))
                out_path.write_text(raw, encoding="utf-8")
                total_bundles += 1
                sizes.append(len(raw.encode("utf-8")) / 1024.0)
        if sizes:
            print(f"Built {total_bundles} sibling bundles in {sibling_in_dir} | min={min(sizes):.1f}KB avg={sum(sizes)/len(sizes):.1f}KB max={max(sizes):.1f}KB")


if __name__ == "__main__":
    main()
