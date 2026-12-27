#!/usr/bin/env python3
"""
Zero-Token Telugu Outlier / Rare-Word Glossary Profiler.

Builds a corpus-wide Telugu word & stem frequency table across all finished
Skandhas (src/jsons/sk*/ch*/te_base.json), then extracts rare / outlier Telugu
nouns and compounds (corpus stem frequency <= max_freq) for target chapters
into a compact, scannable Markdown review table.
"""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSONS_DIR = ROOT / "src" / "jsons"
AUDIT_DIR = ROOT / "dist_audit"

TE_WORD_RE = re.compile(r"[\u0C00-\u0C7F]+")

# Common Telugu inflected verb/participle endings to skip so nouns/compounds float to the top
VERB_ENDINGS = (
    "చారు", "చాడు", "చింది", "చేశారు", "చేశాడు", "చేసింది", "చేసి", "చేస్తూ", "చేయ",
    "యారు", "యాడు", "యింది", "య్యారు", "య్యాడు", "య్యింది",
    "తారు", "తాడు", "తుంది", "తున్నారు", "తున్నాడు", "తోంది",
    "గారు", "గాడు", "గింది", "నారు", "నాడు", "నింది", "రారు", "రాడు",
    "డారు", "డాడు", "డింది", "పారు", "పాడు", "పింది", "సారు", "సాడు", "సింది",
    "బడిన", "బడ్డ", "బడింది", "బడ్డారు", "పడ్డారు", "పడ్డాడు", "పడింది",
    "కోవడం", "కోండి", "కున్నారు", "కున్నాడు", "కుంది", "కుని", "కుంటూ",
    "వచ్చారు", "వచ్చాడు", "వచ్చింది", "పోయారు", "పోయాడు", "పోయింది",
    "కలిగిన", "కలిగి", "కలగాలని", "ఉండేవారు", "ఉన్నారు", "ఉన్నాడు", "ఉంది",
    "డానికి", "టానికి", "నప్పుడు", "నట్లు", "నందున", "నప్పటికీ",
)


def stem_te(word: str) -> str:
    """Rough 6-char Telugu stem prefix to cluster case inflections."""
    return word[:6] if len(word) >= 6 else word


def build_corpus_freq(skandha: int) -> tuple[Counter, Counter, Counter]:
    word_freq: Counter = Counter()
    stem_freq: Counter = Counter()
    sk_stem_freq: Counter = Counter()
    sk_name = f"sk{skandha}"
    for p in JSONS_DIR.glob("sk*/ch*/te_base.json"):
        data = json.loads(p.read_text(encoding="utf-8"))
        is_target_sk = p.parent.parent.name == sk_name
        for k, v in data.get("translate", {}).items():
            if not isinstance(v, str) or not (k == "chapter_intro" or k.endswith("_translation")):
                continue
            for w in TE_WORD_RE.findall(v):
                word_freq[w] += 1
                s = stem_te(w)
                stem_freq[s] += 1
                if is_target_sk:
                    sk_stem_freq[s] += 1
    return word_freq, stem_freq, sk_stem_freq


def is_likely_verb(word: str) -> bool:
    return any(word.endswith(suf) for suf in VERB_ENDINGS)


def snippet_around(text: str, word: str, radius: int = 28) -> str:
    idx = text.find(word)
    if idx == -1:
        return text[:60]
    start = max(0, idx - radius)
    end = min(len(text), idx + len(word) + radius)
    s = text[start:end].strip()
    if start > 0:
        s = "…" + s
    if end < len(text):
        s = s + "…"
    return s


def main() -> None:
    parser = argparse.ArgumentParser(description="Zero-token Telugu rare-word glossary profiler")
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--chapters", type=int, nargs="*", help="Chapter numbers (default: all chapters in Skandha)")
    parser.add_argument("--max-word-freq", type=int, default=2, help="Max corpus exact-word frequency (default: 2)")
    parser.add_argument("--max-sk-stem-freq", type=int, default=2, help="Max Skandha stem frequency (default: 2)")
    parser.add_argument("--min-len", type=int, default=7, help="Min Telugu word length (default: 7)")
    parser.add_argument("--out", type=str, default="", help="Optional output markdown path")
    args = parser.parse_args()

    word_freq, stem_freq, sk_stem_freq = build_corpus_freq(args.skandha)

    sk_dir = JSONS_DIR / f"sk{args.skandha}"
    if args.chapters:
        ch_dirs = [sk_dir / f"ch{c:02d}" for c in args.chapters]
    else:
        ch_dirs = sorted(p for p in sk_dir.iterdir() if p.is_dir() and p.name.startswith("ch"))

    rows = []
    for ch_dir in ch_dirs:
        ch_name = ch_dir.name
        p = ch_dir / "te_base.json"
        if not p.exists():
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        seen_in_ch: set[str] = set()
        for k, v in data.get("translate", {}).items():
            if not isinstance(v, str) or not (k == "chapter_intro" or k.endswith("_translation")):
                continue
            vnum = "intro" if k == "chapter_intro" else k.replace("_translation", "")
            for w in TE_WORD_RE.findall(v):
                if len(w) < args.min_len or is_likely_verb(w):
                    continue
                s = stem_te(w)
                wf = word_freq[w]
                sf = stem_freq[s]
                skf = sk_stem_freq[s]
                if wf <= args.max_word_freq and skf <= args.max_sk_stem_freq and w not in seen_in_ch:
                    seen_in_ch.add(w)
                    rows.append((ch_name, vnum, w, wf, skf, sf, snippet_around(v, w)))

    # Sort by chapter, then lowest Skandha stem freq, then longest word (compounds first)
    rows.sort(key=lambda r: (r[0], r[4], -len(r[2])))

    label = f"Ch {', '.join(str(c) for c in args.chapters)}" if args.chapters else "All Chapters"
    suffix = f"ch{'_'.join(f'{c:02d}' for c in args.chapters)}" if args.chapters else "all"
    out_path = Path(args.out) if args.out else (
        AUDIT_DIR / f"sk{args.skandha}" / "stage_a1" / f"te_outliers_sk{args.skandha}_{suffix}.md"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        f"# Sk{args.skandha} Telugu Rare-Word Outlier Glossary ({label})",
        "",
        f"Filter: `min_len >= {args.min_len}`, `corpus_word_freq <= {args.max_word_freq}`, `sk{args.skandha}_stem_freq <= {args.max_sk_stem_freq}`, common verb forms excluded.",
        f"Total rare words: **{len(rows)}**",
        "",
        "| Ch | Verse | Telugu Word | Word Freq | Sk Stem | Corpus Stem | Context |",
        "|---|---|---|---:|---:|---:|---|",
    ]
    for ch_name, vnum, w, wf, skf, sf, snip in rows:
        lines.append(f"| `{ch_name}` | `{vnum}` | **{w}** | {wf} | {skf} | {sf} | {snip} |")

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rows)} rare Telugu words -> {out_path}")

    # Quick check for known benchmark words
    known = ["వేదయజ్ఞ", "ద్విజబంధు", "నిరాహార", "వ్యాపార", "ప్రేమోన్మాద"]
    found = [k for k in known if any(k in r[2] for r in rows)]
    print(f"Known outliers caught ({len(found)}/{len(known)}): {found}")
    per_ch = Counter(r[0] for r in rows)
    for c in sorted(per_ch):
        print(f"  {c}: {per_ch[c]} words")


if __name__ == "__main__":
    main()
