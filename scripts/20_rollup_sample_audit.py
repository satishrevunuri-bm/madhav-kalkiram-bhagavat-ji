#!/usr/bin/env python3
"""
20_rollup_sample_audit.py — Zero-token rollup of 128-language sample audit JSONs
(supports H1-only or H1+H2 combined) into a ranked diagnostic markdown report.

Usage:
  python scripts/20_rollup_sample_audit.py --skandha 1 --halves h1
  python scripts/20_rollup_sample_audit.py --skandha 1 --halves h1 h2
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AXES = ("noun_term", "verb_choice", "case_connector", "readability", "spiritual_language")


def band_of(score: int) -> str:
    if score >= 90:
        return "publish"
    if score >= 75:
        return "minor"
    if score >= 55:
        return "should_review"
    return "must_change"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--halves", nargs="+", default=["h1", "h2"], choices=["h1", "h2"])
    args = parser.parse_args()

    base = ROOT / "dist_audit" / f"sk{args.skandha}" / "sample_audit"
    manifest = json.loads((base / "manifest.json").read_text(encoding="utf-8"))
    fam_data = json.loads((ROOT / "config" / "global_pivot_families.json").read_text(encoding="utf-8"))

    lang_meta = {}
    family_order = []
    for fam in fam_data["families"]:
        family_order.append(fam)
        if fam["pivot"] not in fam_data.get("a1_covered_languages", []):
            lang_meta[fam["pivot"]] = {
                "track": fam["track"],
                "family_id": fam["id"],
                "family_name": fam["name"],
                "pivot": fam["pivot"],
                "role": "pivot",
            }
        for s in fam["siblings"]:
            lang_meta[s] = {
                "track": fam["track"],
                "family_id": fam["id"],
                "family_name": fam["name"],
                "pivot": fam["pivot"],
                "role": "sibling",
            }

    all_langs = sorted(lang_meta.keys())
    rows = []
    missing = []

    for lang in all_langs:
        items = []
        summaries = []
        language_name = lang
        for h in args.halves:
            p = base / f"{h}_out" / f"{lang}.json"
            if not p.exists():
                missing.append(f"{h}:{lang}")
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception as e:
                missing.append(f"{h}:{lang}(PARSE_ERR:{e})")
                continue
            language_name = data.get("language") or language_name
            if data.get("summary"):
                summaries.append(str(data["summary"]).strip())
            elif data.get("top_issues"):
                ti = data["top_issues"]
                summaries.append("; ".join(ti) if isinstance(ti, list) else str(ti))
            raw_items = data.get("scores") or data.get("items") or []
            if isinstance(raw_items, dict):
                for k, v in raw_items.items():
                    if isinstance(v, dict):
                        v = dict(v)
                        v.setdefault("id", k)
                        items.append(v)
            elif isinstance(raw_items, list):
                items.extend([x for x in raw_items if isinstance(x, dict)])

        if not items:
            continue

        mins = []
        axis_sums = {a: 0 for a in AXES}
        axis_counts = {a: 0 for a in AXES}
        bands = defaultdict(int)
        for it in items:
            ax_vals = []
            for a in AXES:
                if a in it and isinstance(it[a], (int, float)):
                    v = int(round(it[a]))
                    ax_vals.append(v)
                    axis_sums[a] += v
                    axis_counts[a] += 1
            if ax_vals:
                m = min(ax_vals)
            elif isinstance(it.get("min"), (int, float)):
                m = int(round(it["min"]))
            else:
                continue
            mins.append(m)
            bands[band_of(m)] += 1

        if not mins:
            continue

        n = len(mins)
        mean_min = sum(mins) / n
        ax_means = {
            a: (axis_sums[a] / axis_counts[a] if axis_counts[a] else 100.0)
            for a in AXES
        }
        weakest_axis = min(AXES, key=lambda a: ax_means[a])
        meta = lang_meta[lang]
        rows.append({
            "lang": lang,
            "language": language_name,
            "track": meta["track"],
            "family_id": meta["family_id"],
            "family_name": meta["family_name"],
            "pivot": meta["pivot"],
            "role": meta["role"],
            "n": n,
            "mean_min": mean_min,
            "publish_pct": 100.0 * bands["publish"] / n,
            "minor_pct": 100.0 * bands["minor"] / n,
            "review_pct": 100.0 * bands["should_review"] / n,
            "must_pct": 100.0 * bands["must_change"] / n,
            "must_cnt": bands["must_change"],
            "review_cnt": bands["should_review"],
            "weakest_axis": f"{weakest_axis} ({ax_means[weakest_axis]:.1f})",
            "ax_means": ax_means,
            "summary": " | ".join(summaries)[:180],
        })

    rows.sort(key=lambda r: (r["mean_min"], -r["must_pct"]))
    by_lang = {r["lang"]: r for r in rows}

    t1 = [r for r in rows if r["mean_min"] >= 90.0 and r["must_cnt"] == 0]
    t2 = [r for r in rows if r not in t1 and r["mean_min"] >= 80.0]
    t3 = [r for r in rows if r not in t1 and r not in t2 and r["mean_min"] >= 65.0]
    t4 = [r for r in rows if r["mean_min"] < 65.0]

    halves_label = "+".join(h.upper() for h in args.halves)
    lines = [
        f"# Skandha {args.skandha} — 128-Language Top-10% Sample Audit ({halves_label})",
        "",
        f"- **Languages scored:** {len(rows)} / {len(all_langs)}" + (f" (missing: {len(missing)})" if missing else " (100% complete)"),
        f"- **Halves included:** `{halves_label}`",
        "",
        "## Tier Summary",
        "",
        f"| Tier | Criteria | Count | Languages |",
        f"| :--- | :--- | :---: | :--- |",
        f"| **Tier 1: Book-Print Ready** | `mean_min >= 90` & `0 must_change` | **{len(t1)}** | {', '.join(r['lang'] for r in t1) or '—'} |",
        f"| **Tier 2: Surgical Polish (80–89)** | `mean_min >= 80` (or `>=90` with `>=1 must_change`) | **{len(t2)}** | {', '.join(r['lang'] for r in t2) or '—'} |",
        f"| **Tier 3: Targeted Hardening (65–79)** | `65 <= mean_min < 80` | **{len(t3)}** | {', '.join(r['lang'] for r in t3) or '—'} |",
        f"| **Tier 4: Needs Full Revamp (<65)** | `mean_min < 65` | **{len(t4)}** | {', '.join(r['lang'] for r in t4) or '—'} |",
        "",
        "## Family-by-Family: Pivot vs. Siblings",
        "",
        "| Family | Track | Pivot (mean_min) | Siblings Mean | Weakest Siblings (<80) |",
        "| :--- | :---: | :--- | :---: | :--- |",
    ]

    for fam in family_order:
        piv = fam["pivot"]
        piv_r = by_lang.get(piv)
        piv_str = f"`{piv}` ({piv_r['mean_min']:.1f})" if piv_r else f"`{piv}` (Stage A1)"
        sib_rs = [by_lang[s] for s in fam["siblings"] if s in by_lang]
        if sib_rs:
            sib_mean = sum(r["mean_min"] for r in sib_rs) / len(sib_rs)
            weak = [f"`{r['lang']}`({r['mean_min']:.1f})" for r in sorted(sib_rs, key=lambda x: x["mean_min"]) if r["mean_min"] < 80.0]
            lines.append(f"| {fam['name']} | {fam['track']} | {piv_str} | {sib_mean:.1f} | {', '.join(weak) or 'none'} |")
        else:
            lines.append(f"| {fam['name']} | {fam['track']} | {piv_str} | — | — |")

    lines.extend([
        "",
        "## Full Ranked Table (Weakest → Strongest)",
        "",
        "| # | Lang | Language | Track | Family (Pivot) | Role | Items | Mean Min | Publish% | Minor% | Review% | Must% | Weakest Axis | Summary |",
        "| :---: | :--- | :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |",
    ])

    for i, r in enumerate(rows, 1):
        safe_sum = r["summary"].replace("|", "/").replace("\n", " ")
        lines.append(
            f"| {i} | `{r['lang']}` | {r['language']} | {r['track']} | `{r['pivot']}` | {r['role']} | {r['n']} | "
            f"**{r['mean_min']:.1f}** | {r['publish_pct']:.0f}% | {r['minor_pct']:.0f}% | {r['review_pct']:.0f}% | {r['must_pct']:.0f}% | "
            f"{r['weakest_axis']} | {safe_sum} |"
        )

    if missing:
        lines.extend(["", "## Missing / Parse Errors", "", ", ".join(missing)])

    suffix = "_".join(args.halves)
    out_md = base / f"sk{args.skandha}_128lang_diagnostic_{suffix}.md"
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_md}")
    print(f"Scored: {len(rows)}/128 | T1(90+): {len(t1)} | T2(80-89): {len(t2)} | T3(65-79): {len(t3)} | T4(<65): {len(t4)}")
    if missing:
        print(f"Missing ({len(missing)}): {missing[:20]}")


if __name__ == "__main__":
    main()
