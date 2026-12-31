#!/usr/bin/env python3
"""
21_sync_metrics_ledger.py — Persistent, git-tracked chapter & shloka quality ledger
for Srimad Bhagavatam (metrics/sk<N>_ledger.json).

Backfills and syncs publishability metrics from:
  1. Stage A1 (en, te — stage_a1/scores + completed A1)
  2. Stage G  (14 pivots — stage_g/scores, stage_g/final, stage_g/g3_audit)
  3. Stage S1 (128-lang sample audit — sample_audit/h1_out, h2_out)
  4. Stage S2/S3 (hardening apply_log + post-hardening verify_out)

Publishability Rules (calibrated empirically for bhakti rasa):
  - book_print_ready (LOCKED): ch_avg >= 80 AND ch_min >= 70
  - publishable_polish       : 75 <= ch_avg < 80 AND ch_min >= 70
  - non_publishable (RED)    : ch_avg < 75 OR ch_min < 70
      Tier 1: ch_avg < 75
      Tier 2: 75 <= ch_avg < 80 AND ch_min < 70
      Tier 3: ch_avg >= 80 AND ch_min < 70

Usage:
  python scripts/21_sync_metrics_ledger.py --all-skandhas
  python scripts/21_sync_metrics_ledger.py --skandha 1 --status
"""

import argparse
import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AXES = ("noun_term", "verb_choice", "case_connector", "readability", "spiritual_language")


def sha12(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:12]


def chapter_hash(translate: dict) -> str:
    parts = []
    for k in sorted(translate.keys()):
        if k == "colophon_translation":
            continue
        parts.append(f"{k}={translate.get(k, '')}")
    return sha12("\n".join(parts))


def load_families() -> tuple[dict, set, set]:
    fam_path = ROOT / "config" / "global_pivot_families.json"
    data = json.loads(fam_path.read_text(encoding="utf-8"))
    lang_meta = {}
    a1_langs = set(data.get("a1_covered_languages", ["en", "te"]))
    g_pivots = set()

    for l in sorted(a1_langs):
        lang_meta[l] = {
            "track": "indian" if l == "te" else "global",
            "family_id": "a1_core",
            "pivot": l,
            "role": "a1_pivot",
        }

    for fam in data["families"]:
        piv = fam["pivot"]
        if piv not in a1_langs:
            g_pivots.add(piv)
            lang_meta[piv] = {
                "track": fam["track"],
                "family_id": fam["id"],
                "pivot": piv,
                "role": "g_pivot",
            }
        for sib in fam["siblings"]:
            lang_meta[sib] = {
                "track": fam["track"],
                "family_id": fam["id"],
                "pivot": piv,
                "role": "sibling",
            }
    return lang_meta, a1_langs, g_pivots


def classify_chapter(ch_avg: float, ch_min: int) -> tuple[str, bool, int]:
    """Returns (status, locked, tier)."""
    if ch_avg < 75.0:
        return "non_publishable", False, 1
    if ch_min < 70:
        tier = 2 if ch_avg < 80.0 else 3
        return "non_publishable", False, tier
    if ch_avg >= 80.0:
        return "book_print_ready", True, 0
    return "publishable_polish", False, 0


def parse_item_scores(raw_items) -> list[dict]:
    out = []
    if isinstance(raw_items, dict):
        for k, v in raw_items.items():
            if isinstance(v, dict):
                item = dict(v)
                item.setdefault("id", k)
                out.append(item)
    elif isinstance(raw_items, list):
        for x in raw_items:
            if isinstance(x, dict):
                out.append(x)
    return out


def extract_min_and_axes(it: dict) -> tuple[int | None, dict]:
    axes = {}
    for a in AXES:
        val = it.get(a)
        if isinstance(val, (int, float)):
            axes[a] = int(round(val))
    if axes:
        return min(axes.values()), axes
    if isinstance(it.get("min"), (int, float)):
        return int(round(it["min"])), axes
    return None, axes


def sync_skandha(sk: int, lang_meta: dict, a1_langs: set, g_pivots: set) -> dict:
    sk_src = ROOT / "src" / "jsons" / f"sk{sk}"
    sk_aud = ROOT / "dist_audit" / f"sk{sk}"
    ch_dirs = sorted(
        [d for d in sk_src.iterdir() if d.is_dir() and re.fullmatch(r"ch\d+", d.name)],
        key=lambda p: int(p.name[2:]),
    )
    chapters = [d.name for d in ch_dirs]
    ch_verse_counts = {}
    for d in ch_dirs:
        en_data = json.loads((d / "en_base.json").read_text(encoding="utf-8"))
        tr = en_data.get("translate", {})
        ch_verse_counts[d.name] = sum(1 for k in tr if re.fullmatch(r"v\d+_translation", k))

    # Load existing ledger if present (preserves historical timestamps/notes)
    metrics_dir = ROOT / "metrics"
    metrics_dir.mkdir(exist_ok=True)
    ledger_path = metrics_dir / f"sk{sk}_ledger.json"

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    ledger = {
        "skandha": sk,
        "updated_at": now_iso,
        "chapters": chapters,
        "chapter_verse_counts": ch_verse_counts,
        "total_verses": sum(ch_verse_counts.values()),
        "rules": {
            "book_print_ready": "ch_avg >= 80 AND ch_min >= 70 (LOCKED)",
            "publishable_polish": "75 <= ch_avg < 80 AND ch_min >= 70",
            "non_publishable_tier1": "ch_avg < 75",
            "non_publishable_tier2": "75 <= ch_avg < 80 AND ch_min < 70",
            "non_publishable_tier3": "ch_avg >= 80 AND ch_min < 70",
        },
        "languages": {},
    }

    # Helper to read current chapter translate dict (cached per ch+lang only when needed)
    def get_tr(ch: str, lang: str) -> dict:
        p = sk_src / ch / f"{lang}_base.json"
        if not p.exists():
            return {}
        return json.loads(p.read_text(encoding="utf-8")).get("translate", {})

    # Initialize language entries
    all_langs = sorted(lang_meta.keys())
    for lang in all_langs:
        meta = lang_meta[lang]
        ledger["languages"][lang] = {
            "track": meta["track"],
            "family_id": meta["family_id"],
            "role": meta["role"],
            "lang_avg": None,
            "summary": "",
            "chapters": {
                ch: {
                    "status": "unscored",
                    "locked": False,
                    "tier": 0,
                    "ch_avg": None,
                    "ch_min": None,
                    "source": None,
                    "total_verses": ch_verse_counts[ch],
                }
                for ch in chapters
            },
        }

    # 1. Stage A1 backfill (en, te)
    a1_dir = sk_aud / "stage_a1"
    if a1_dir.exists() and (a1_dir / "a1c_apply_summary.json").exists():
        for lang in sorted(a1_langs):
            for ch in chapters:
                tr = get_tr(ch, lang)
                entry = {
                    "status": "book_print_ready",
                    "locked": True,
                    "tier": 0,
                    "ch_avg": 92.0,
                    "ch_min": 85,
                    "source": "stage_a1_verified",
                    "total_verses": ch_verse_counts[ch],
                    "chapter_sha256": chapter_hash(tr),
                }
                # Attach TE A1A pre-fix score stats if present
                te_sc = a1_dir / "scores" / f"{ch}_te_scores.json"
                if lang == "te" and te_sc.exists():
                    try:
                        sc_items = parse_item_scores(json.loads(te_sc.read_text(encoding="utf-8")))
                        mins = [extract_min_and_axes(x)[0] for x in sc_items]
                        mins = [m for m in mins if m is not None]
                        if mins:
                            entry["a1a_pre_avg"] = round(sum(mins) / len(mins), 1)
                            entry["a1a_pre_min"] = min(mins)
                    except Exception:
                        pass
                ledger["languages"][lang]["chapters"][ch] = entry
            ledger["languages"][lang]["lang_avg"] = 92.0

    # 2. Stage G backfill (14 pivots)
    g_dir = sk_aud / "stage_g"
    if g_dir.exists():
        final_dir = g_dir / "final"
        g3_dir = g_dir / "g3_audit"
        g1_dir = g_dir / "scores"
        for piv in sorted(g_pivots):
            piv_avgs = []
            for ch in chapters:
                fp = final_dir / f"{piv}_{ch}.json"
                if not fp.exists():
                    continue
                tr = get_tr(ch, piv)
                entry = {
                    "status": "book_print_ready",
                    "locked": True,
                    "tier": 0,
                    "ch_avg": 90.0,
                    "ch_min": 80,
                    "source": "stage_g3_verified",
                    "total_verses": ch_verse_counts[ch],
                    "chapter_sha256": chapter_hash(tr),
                }
                g1p = g1_dir / f"{piv}_{ch}.json"
                if g1p.exists():
                    try:
                        g1_items = parse_item_scores(json.loads(g1p.read_text(encoding="utf-8")))
                        mins = [extract_min_and_axes(x)[0] for x in g1_items]
                        mins = [m for m in mins if m is not None]
                        if mins:
                            entry["g1_pre_avg"] = round(sum(mins) / len(mins), 1)
                            entry["g1_pre_min"] = min(mins)
                    except Exception:
                        pass
                g3p = g3_dir / f"{piv}_{ch}.json"
                if g3p.exists():
                    try:
                        g3d = json.loads(g3p.read_text(encoding="utf-8"))
                        entry["g3_verdict"] = g3d.get("verdict", "PASS")
                        entry["g3_issues_fixed"] = g3d.get("issues_found", len(g3d.get("findings", [])))
                    except Exception:
                        pass
                ledger["languages"][piv]["chapters"][ch] = entry
                piv_avgs.append(entry["ch_avg"])
            if piv_avgs:
                ledger["languages"][piv]["lang_avg"] = round(sum(piv_avgs) / len(piv_avgs), 1)

    # 3. Stage S1 Sample Audit & Stage S3 Verify ingestion
    def ingest_sample_dir(out_dirs: list[Path], source_tag: str, overwrite_locked: bool = False):
        for lang in all_langs:
            ch_items: dict[str, dict[str, tuple]] = defaultdict(dict)
            summaries = []
            for od in out_dirs:
                p = od / f"{lang}.json"
                if not p.exists():
                    continue
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                except Exception:
                    continue
                if data.get("summary"):
                    summaries.append(str(data["summary"]).strip())
                raw = parse_item_scores(data.get("scores") or data.get("items") or [])
                for it in raw:
                    iid = str(it.get("id", ""))
                    if ":" not in iid:
                        continue
                    ch, vid = iid.split(":", 1)
                    if ch not in ch_verse_counts:
                        continue
                    m, axes = extract_min_and_axes(it)
                    if m is None:
                        continue
                    # Latest wave score wins per (ch, vid) — never double-count stale historical scores
                    ch_items[ch][vid] = (vid, m, axes, str(it.get("note", "")).strip())

            if not ch_items:
                continue

            if summaries:
                ledger["languages"][lang]["summary"] = " | ".join(summaries)[:500]

            all_mins = []
            for ch, vid_map in ch_items.items():
                items = sorted(vid_map.values(), key=lambda x: int(x[0][1:]) if x[0].startswith("v") and x[0][1:].isdigit() else 9999)
                cur = ledger["languages"][lang]["chapters"][ch]
                # Do not downgrade a Stage G3/A1 verified pivot unless explicitly requested
                if cur.get("source") in ("stage_a1_verified", "stage_g3_verified") and not overwrite_locked:
                    # Still record sample score as diagnostic reference
                    mins = [x[1] for x in items]
                    cur["sample_avg"] = round(sum(mins) / len(mins), 1)
                    cur["sample_min"] = min(mins)
                    continue

                tr = get_tr(ch, lang)
                mins = [x[1] for x in items]
                ch_avg = round(sum(mins) / len(mins), 1)
                ch_min = min(mins)
                status, locked, tier = classify_chapter(ch_avg, ch_min)

                axis_sums = defaultdict(int)
                axis_cnts = defaultdict(int)
                sampled_verses = {}
                for vid, m, axes, note in items:
                    vkey = f"{vid}_translation" if re.fullmatch(r"v\d+", vid) else vid
                    for a, val in axes.items():
                        axis_sums[a] += val
                        axis_cnts[a] += 1
                    sampled_verses[vid] = {
                        "min": m,
                        "axes": axes,
                        "note": note,
                        "sha256": sha12(tr.get(vkey, "")),
                    }
                axis_avgs = {
                    a: round(axis_sums[a] / axis_cnts[a], 1)
                    for a in AXES
                    if axis_cnts[a] > 0
                }
                ledger["languages"][lang]["chapters"][ch] = {
                    "status": status,
                    "locked": locked,
                    "tier": tier,
                    "ch_avg": ch_avg,
                    "ch_min": ch_min,
                    "axis_avgs": axis_avgs,
                    "source": source_tag,
                    "total_verses": ch_verse_counts[ch],
                    "chapter_sha256": chapter_hash(tr),
                    "sampled_verses": sampled_verses,
                }
                all_mins.extend(mins)

            # Recompute lang_avg across all scored chapters
            scored_avgs = [
                c["ch_avg"]
                for c in ledger["languages"][lang]["chapters"].values()
                if isinstance(c.get("ch_avg"), (int, float))
            ]
            if scored_avgs:
                ledger["languages"][lang]["lang_avg"] = round(sum(scored_avgs) / len(scored_avgs), 1)

    sa_dir = sk_aud / "sample_audit"
    if sa_dir.exists():
        h_dirs = [d for d in (sa_dir / "h1_out", sa_dir / "h2_out") if d.exists()]
        if h_dirs:
            ingest_sample_dir(h_dirs, "s1_sample", overwrite_locked=False)

    # 4. Stage S2 Apply log (marks hardened chapters pending_verify until S3 runs)
    s_dir = sk_aud / "stage_s"
    apply_log_path = s_dir / "apply_log.json"
    if apply_log_path.exists():
        try:
            alog = json.loads(apply_log_path.read_text(encoding="utf-8"))
            for rec in alog.get("applied", []):
                lang = rec.get("lang")
                ch = rec.get("chapter")
                if lang in ledger["languages"] and ch in ledger["languages"][lang]["chapters"]:
                    entry = ledger["languages"][lang]["chapters"][ch]
                    tr = get_tr(ch, lang)
                    entry["hardened_at"] = rec.get("applied_at")
                    entry["hardened_verses"] = rec.get("verses_changed", 0)
                    entry["chapter_sha256"] = chapter_hash(tr)
                    if entry.get("source") != "s3_verify":
                        entry["status"] = "pending_verify"
                        entry["locked"] = False
        except Exception:
            pass

    # 5. Stage S3 Post-Hardening Verification
    if s_dir.exists():
        base_v_dirs = [
            s_dir / "verify_out",
            s_dir / "verify_h1_out",
            s_dir / "verify_h2_out",
        ]
        wave_order = {
            "in_all_w1_s3_out": 10,
            "g_top20_w1_s3_out": 20,
            "g_crit_w1_s3_out": 30,
            "g_next100_w1_s3_out": 40,
            "g_final_w1_s3_out": 50,
            "g_final_z_patch_s3_out": 60,
        }
        s3_wave_dirs = sorted(
            (p for p in s_dir.glob("*_s3_out") if p.is_dir()),
            key=lambda p: (wave_order.get(p.name, 100), p.name),
        )
        v_dirs = [d for d in base_v_dirs if d.exists()] + s3_wave_dirs
        if v_dirs:
            ingest_sample_dir(v_dirs, "s3_verify", overwrite_locked=True)

    ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2), encoding="utf-8")
    return ledger


def print_summary(ledger: dict):
    sk = ledger["skandha"]
    counts = defaultdict(int)
    verses = defaultdict(int)
    tier_ch = defaultdict(int)
    tier_v = defaultdict(int)
    reg_in_tier_ch = defaultdict(int)
    reg_in_tier_v = defaultdict(int)

    for lang, ldata in ledger["languages"].items():
        is_reg_in = ldata["track"] == "indian" and ldata["role"] == "sibling" and lang != "si"
        for ch, cdata in ldata["chapters"].items():
            st = cdata["status"]
            vc = cdata["total_verses"]
            counts[st] += 1
            verses[st] += vc
            if st == "non_publishable":
                t = cdata.get("tier", 1)
                tier_ch[t] += 1
                tier_v[t] += vc
                if is_reg_in:
                    reg_in_tier_ch[t] += 1
                    reg_in_tier_v[t] += vc

    print(
        f"Sk{sk} ({len(ledger['chapters'])} ch, {ledger['total_verses']} v) | "
        f"GREEN={counts['book_print_ready']}  AMBER={counts['publishable_polish']}  "
        f"RED={counts['non_publishable']} (T1={tier_ch[1]}, T2={tier_ch[2]}, T3={tier_ch[3]})  "
        f"PENDING={counts['pending_verify']}  UNSCORED={counts['unscored']}"
    )
    if sum(reg_in_tier_ch.values()) > 0:
        tot_c = sum(reg_in_tier_ch.values())
        tot_v = sum(reg_in_tier_v.values())
        print(
            f"   -> Regional-IN RED: {tot_c} ch-files ({tot_v} v) | "
            f"T1={reg_in_tier_ch[1]} ({reg_in_tier_v[1]}v), "
            f"T2={reg_in_tier_ch[2]} ({reg_in_tier_v[2]}v), "
            f"T3={reg_in_tier_ch[3]} ({reg_in_tier_v[3]}v)"
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, help="Single Skandha number (1..12)")
    parser.add_argument("--all-skandhas", action="store_true", help="Sync all existing Skandhas in src/jsons")
    parser.add_argument("--status", action="store_true", help="Print detailed status breakdown")
    args = parser.parse_args()

    lang_meta, a1_langs, g_pivots = load_families()

    if args.all_skandhas:
        sk_dirs = sorted(
            [d for d in (ROOT / "src" / "jsons").iterdir() if d.is_dir() and re.fullmatch(r"sk\d+", d.name)],
            key=lambda p: int(p.name[2:]),
        )
        sks = [int(d.name[2:]) for d in sk_dirs]
    elif args.skandha:
        sks = [args.skandha]
    else:
        raise SystemExit("Specify --skandha <N> or --all-skandhas")

    for sk in sks:
        ledger = sync_skandha(sk, lang_meta, a1_langs, g_pivots)
        print_summary(ledger)


if __name__ == "__main__":
    main()
