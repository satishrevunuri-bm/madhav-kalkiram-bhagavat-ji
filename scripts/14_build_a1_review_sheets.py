#!/usr/bin/env python3
"""
Stage A1R — Zero-Token Per-Chapter Manual Review Sheet Builder.

Combines Stage A1A (anchored 4-band scores) + Stage A1B (deterministic Python
watchlist) + Telugu/English/IAST shloka text into one clean, editable Markdown
review file per chapter:
  dist_audit/sk<S>/stage_a1/reviews/ch<CC>_review.md

Order inside each chapter file:
  1. MUST CHANGE (0-54)
  2. SHOULD REVIEW (55-74)
  3. MINOR (75-89)
  4. A1B DETERMINISTIC WATCHLIST
(Publish 90-100 verses are omitted to minimize reading time.)
"""

import argparse
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSONS_DIR = ROOT / "src" / "jsons"
AUDIT_DIR = ROOT / "dist_audit"


def render_entry(
    idx: int,
    vlabel: str,
    header_meta: str,
    note: str,
    te_text: str,
    en_text: str,
    iast: str,
    a1b_tags: list[str] | None = None,
) -> list[str]:
    lines = [
        f"### {idx}. `{vlabel}` — {header_meta}",
        f"- **Note:** {note}",
    ]
    if a1b_tags:
        lines.append(f"- **A1B Watchlist:** {'; '.join(a1b_tags)}")
    lines.extend([
        f"- **TE:** {te_text}",
        f"- **EN:** {en_text}",
    ])
    if iast:
        iast_one = " / ".join(ln.strip() for ln in iast.splitlines() if ln.strip())
        lines.append(f"- **IAST:** `{iast_one}`")
    lines.extend([
        "- **Decision:** 3",
        "- **Fix / Comment:** ",
        "",
    ])
    return lines


def build_chapter_review(
    skandha: int,
    ch_num: int,
    scores_dir: Path,
    a1b_items: list[dict],
    out_dir: Path,
) -> Path | None:
    ch_name = f"ch{ch_num:02d}"
    te_path = JSONS_DIR / f"sk{skandha}" / ch_name / "te_base.json"
    en_path = JSONS_DIR / f"sk{skandha}" / ch_name / "en_base.json"
    score_path = scores_dir / f"{ch_name}_te_scores.json"

    if not te_path.exists() or not en_path.exists():
        return None
    if not score_path.exists() and not a1b_items:
        return None

    te_data = json.loads(te_path.read_text(encoding="utf-8"))
    en_data = json.loads(en_path.read_text(encoding="utf-8"))
    te_t = te_data.get("translate", {})
    en_t = en_data.get("translate", {})
    tr = en_data.get("transliterate", {})

    scores = json.loads(score_path.read_text(encoding="utf-8")) if score_path.exists() else []
    for s in scores:
        s["min_s"] = min(s["noun_term"], s["verb_choice"], s["case_connector"], s["readability"])

    counts = Counter(s.get("band", "publish") for s in scores)
    by_band = {
        "must_change": sorted([s for s in scores if s.get("band") == "must_change"], key=lambda x: x["min_s"]),
        "should_review": sorted([s for s in scores if s.get("band") == "should_review"], key=lambda x: x["min_s"]),
        "minor": sorted([s for s in scores if s.get("band") == "minor"], key=lambda x: x["min_s"]),
    }

    lines = [
        f"# Sk{skandha} {ch_name.upper()} — Stage A1 Manual Review Sheet",
        "",
        f"**Summary:** Total verses = **{len(scores)}** | "
        f"`must_change`: **{counts['must_change']}** | "
        f"`should_review`: **{counts['should_review']}** | "
        f"`minor`: **{counts['minor']}** | "
        f"`publish` (skipped): **{counts['publish']}** | "
        f"`A1B` hits: **{len(a1b_items)}**",
        "",
        "**Decision key (default `3` = REJECT):** change `3` → **`1`** (`APPROVE EN+129`) or **`2`** (`APPROVE TE/IN only`) where a fix is needed.",
        "",
    ]

    # Group A1B findings by key (deduplicating multiple rules on the same verse)
    a1b_by_key: dict[str, list[dict]] = {}
    for f in a1b_items:
        a1b_by_key.setdefault(f["key"], []).append(f)

    seen_keys: set[str] = set()
    sections = [
        ("must_change", "## 1. MUST CHANGE (`0–54`)"),
        ("should_review", "## 2. SHOULD REVIEW (`55–74`)"),
        ("minor", "## 3. MINOR (`75–89`)"),
    ]
    idx = 1
    for band_key, heading in sections:
        items = by_band[band_key]
        lines.append(heading)
        lines.append("")
        if not items:
            lines.append("_None._")
            lines.append("")
            continue
        for s in items:
            v = s["v"]
            k = f"v{v}_translation"
            seen_keys.add(k)
            meta = f"min={s['min_s']} (`N={s['noun_term']} V={s['verb_choice']} C={s['case_connector']} R={s['readability']}`)"
            tags = [f"`{x['rule']}` ({x['lang'].upper()})" for x in a1b_by_key.get(k, [])]
            lines.extend(render_entry(
                idx,
                f"v{v}",
                meta,
                s.get("note", ""),
                te_t.get(k, ""),
                en_t.get(k, ""),
                tr.get(f"v{v}_iast", ""),
                a1b_tags=tags or None,
            ))
            idx += 1

    lines.append("## 4. A1B DETERMINISTIC WATCHLIST FINDINGS (NOT ALREADY ABOVE)")
    lines.append("")
    remaining_keys = [k for k in a1b_by_key if k not in seen_keys]
    if not remaining_keys:
        lines.append("_None._")
        lines.append("")
    else:
        for k in remaining_keys:
            grp = a1b_by_key[k]
            vlabel = k.replace("_translation", "")
            rules_str = ", ".join(f"`{x['rule']}` ({x['lang'].upper()})" for x in grp)
            reasons_str = " | ".join(dict.fromkeys(x["reason"] for x in grp))
            iast_val = next((x.get("iast", "") for x in grp if x.get("iast")), "")
            lines.extend(render_entry(
                idx,
                vlabel,
                rules_str,
                reasons_str,
                te_t.get(k, ""),
                en_t.get(k, ""),
                iast_val,
            ))
            idx += 1

    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{ch_name}_review.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Stage A1 per-chapter manual review sheets")
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--chapters", type=int, nargs="*", help="Optional chapter numbers (default: all scored)")
    parser.add_argument("--scores-dir", type=str, default="", help="Override scores directory")
    args = parser.parse_args()

    stage_dir = AUDIT_DIR / f"sk{args.skandha}" / "stage_a1"
    scores_dir = Path(args.scores_dir) if args.scores_dir else (stage_dir / "scores")
    out_dir = stage_dir / "reviews"

    a1b_path = stage_dir / "a1b_watchlist.json"
    a1b_all = json.loads(a1b_path.read_text(encoding="utf-8")) if a1b_path.exists() else []
    a1b_by_ch: dict[str, list[dict]] = {}
    for item in a1b_all:
        a1b_by_ch.setdefault(item["chapter"], []).append(item)

    if args.chapters:
        ch_nums = args.chapters
    else:
        ch_nums = sorted(
            int(p.name[2:4]) for p in (JSONS_DIR / f"sk{args.skandha}").iterdir()
            if p.is_dir() and p.name.startswith("ch")
        )

    built = []
    for c in ch_nums:
        ch_name = f"ch{c:02d}"
        p = build_chapter_review(args.skandha, c, scores_dir, a1b_by_ch.get(ch_name, []), out_dir)
        if p:
            built.append(p)
    print(f"Built {len(built)} review sheet(s) -> {out_dir}")
    for p in built:
        print(f"  {p.name}")


if __name__ == "__main__":
    main()
