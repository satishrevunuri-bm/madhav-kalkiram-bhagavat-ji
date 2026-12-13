# -*- coding: utf-8 -*-
"""
01e_prepare_review_sheet.py
Stage-1E deterministic post-processor for Stage-1D fact_check_sheet.md files.

Features:
  1. Computes word-level EN Diff & TE Diff (one change per indented bullet line)
     with smart guards for "(No change needed)" notes and full rewrites (<25% overlap).
  2. Pre-fills blank `Your Decision` fields with `Y` (EN+TE) or `Y+EN` (TE-only)
     for Exception-Only Fast Review (preserves any existing user decisions).
  3. Runs a deterministic Watchlist (`⚠️ 1E Check:`) on Proposed EN/TE for
     parentheses, known Telugu traps, stray Latin in TE, repeated words, and
     confusable proper nouns.
  4. 100% idempotent — safe to re-run at any time.

Usage:
  python scripts/01e_prepare_review_sheet.py --skandha 3 --all
  python scripts/01e_prepare_review_sheet.py --skandha 3 --chapter 1
"""

import argparse
import difflib
import re
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
JSONS_DIR = PROJECT_ROOT / "src" / "jsons"

TE_WATCHLIST = [
    ("స్వకీయ", "banned/unfamiliar 'స్వకీయ'"),
    ("తన స్వంత", "redundant 'తన స్వంత'"),
    ("బహిరంగ శక్తి", "calque 'బహిరంగ శక్తి'"),
    ("వీర్యము", "sensitive 'వీర్యము' (check if prowess/potency)"),
    ("ఆభ్యంతరము", "confusable 'ఆభ్యంతరము' (objection vs interior)"),
    ("భూతస్రష్ట", "confusable 'భూతస్రష్ట' (ghosts vs beings)"),
    ("ఉత్కంఠతో", "confusable 'ఉత్కంఠతో' (suspense vs devotion)"),
    ("విశేషణములు", "confusable 'విశేషణములు' (adjectives vs features)"),
    ("వైకృత", "confusable 'వైకృత' (deformed vs secondary)"),
    ("పాద్మ", "check 'పాద్మ' vs 'పద్మ'"),
    ("పరీక్షిత్తు మహారాజు", "use 'పరీక్షిన్మహారాజు'"),
    ("పౌరవ", "rare/confusable proper noun 'పౌరవ' (descendant of Puru)"),
]

EN_WATCHLIST = [
    ("Paurava", "rare/confusable proper noun 'Paurava' (descendant of Puru)"),
    ("Pādma", "check 'Pādma' vs 'Padma'"),
]

NO_CHANGE_RE = re.compile(r"^\*?\(?\s*no\s+change\b", re.I)
REPEATED_WORD_RE = re.compile(r"\b(\w+)\s+\1\b", re.I | re.U)
LATIN_RE = re.compile(r"[A-Za-z]{2,}")


def is_no_change_note(text: str) -> bool:
    return bool(NO_CHANGE_RE.match(text.strip()))


def build_diff_bullets(label: str, old: str, new: str) -> list[str]:
    if is_no_change_note(new):
        return [f"- **{label} Diff:** *(no change)*"]

    old_words = old.split()
    new_words = new.split()
    sm = difflib.SequenceMatcher(None, old_words, new_words)

    if sm.ratio() < 0.25:
        return [f"- **{label} Diff:** *(Full rewrite — see Proposed {label} above)*"]

    bullets = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        o = " ".join(old_words[i1:i2])
        n = " ".join(new_words[j1:j2])
        if tag == "replace":
            bullets.append(f"  - ~~{o}~~ → **{n}**")
        elif tag == "delete":
            bullets.append(f"  - ~~{o}~~ → *(removed)*")
        elif tag == "insert":
            bullets.append(f"  - + **{n}**")

    if not bullets:
        return [f"- **{label} Diff:** *(no change)*"]

    return [f"- **{label} Diff:**"] + bullets


def find_repeated_word(text: str) -> str | None:
    words = [w.strip(".,;:!?\"'()") for w in text.split()]
    for i in range(len(words) - 1):
        if len(words[i]) >= 2 and words[i].lower() == words[i + 1].lower():
            return words[i]
    return None


def run_watchlist(prop_en: str | None, prop_te: str | None) -> list[str]:
    warnings = []
    if prop_en and not is_no_change_note(prop_en):
        if "(" in prop_en or ")" in prop_en:
            warnings.append("EN has parentheses `(...)` (Gate 3b)")
        for term, msg in EN_WATCHLIST:
            if term in prop_en:
                warnings.append(msg)
        rep = find_repeated_word(prop_en)
        if rep:
            warnings.append(f"repeated EN word `{rep}`")

    if prop_te and not is_no_change_note(prop_te):
        if "(" in prop_te or ")" in prop_te:
            warnings.append("TE has parentheses `(...)` (Gate 5)")
        if LATIN_RE.search(prop_te):
            warnings.append("stray Latin text in TE (Gate 5)")
        for term, msg in TE_WATCHLIST:
            if term in prop_te:
                warnings.append(msg)
        rep = find_repeated_word(prop_te)
        if rep:
            warnings.append(f"repeated TE word `{rep}`")

    return warnings


def strip_prior_1e_lines(body: str) -> str:
    """Remove any previously generated EN Diff / TE Diff / 1E Check lines for idempotency."""
    had_trailing_nl = body.endswith("\n")
    lines = body.splitlines()
    cleaned = []
    skip_indented = False
    for line in lines:
        if re.match(r"^- \*\*(EN Diff|TE Diff|⚠️ 1E Check):\*\*", line):
            skip_indented = True
            continue
        if skip_indented:
            if line.startswith("  - "):
                continue
            skip_indented = False
        cleaned.append(line)
    res = "\n".join(cleaned)
    return res + ("\n" if had_trailing_nl else "")


def process_sheet(path: Path) -> tuple[int, int]:
    txt = path.read_text(encoding="utf-8")

    # Update How to Review header line
    txt = re.sub(
        r"^- \*\*How to Review[^:]*:\*\* .*$",
        "- **How to Review (Stage-1E Fast Mode):** Every card is pre-filled with **`Y`** (`EN+TE`) or **`Y+EN`** (`TE-only`, auto-reflecting TE improvements into EN for all 130 languages). Just scan the **`Diff`** bullets — leave approved cards untouched, and **only edit** exceptions (`N` to reject, `TE` for TE-only, or add `Your Custom Wording / Notes`).",
        txt,
        count=1,
        flags=re.M,
    )

    if "## Section 2" in txt:
        sec1, sec2 = txt.split("## Section 2", 1)
        sec2 = "## Section 2" + sec2
    else:
        sec1, sec2 = txt, ""

    chunks = re.split(r"(\n###\s+\d+\.\s+)", sec1)
    out = [chunks[0]]
    cards = 0
    total_warnings = 0

    for i in range(1, len(chunks), 2):
        header = chunks[i]
        body = strip_prior_1e_lines(chunks[i + 1])
        first_line = body.splitlines()[0]
        m_scope = re.search(r"Scope:\s*([^)`]+)", first_line)
        scope = m_scope.group(1).strip() if m_scope else "EN+TE"

        m_cur_en = re.search(r"^- \*\*Current EN:\*\*\s*(.+)$", body, re.M)
        m_cur_te = re.search(r"^- \*\*Current TE:\*\*\s*(.+)$", body, re.M)
        m_prop_en = re.search(r"^- \*\*Proposed EN:\*\*\s*(.+)$", body, re.M)
        m_prop_te = re.search(r"^- \*\*Proposed TE:\*\*\s*(.+)$", body, re.M)

        prop_en = m_prop_en.group(1).strip() if m_prop_en else None
        prop_te = m_prop_te.group(1).strip() if m_prop_te else None

        inserted_lines = []
        if m_cur_en and prop_en:
            inserted_lines.extend(build_diff_bullets("EN", m_cur_en.group(1).strip(), prop_en))
        if m_cur_te and prop_te:
            inserted_lines.extend(build_diff_bullets("TE", m_cur_te.group(1).strip(), prop_te))

        warnings = run_watchlist(prop_en, prop_te)
        if warnings:
            total_warnings += len(warnings)
            inserted_lines.append(f"- **⚠️ 1E Check:** {'; '.join(warnings)}")

        default_dec = "Y+EN" if scope == "TE-only" else "Y"

        def repl_dec(m):
            existing = m.group(2).strip()
            val = existing if existing else default_dec
            prefix = "\n".join(inserted_lines) + "\n" if inserted_lines else ""
            return f"{prefix}{m.group(1)} {val}"

        new_body = re.sub(
            r"^(- \*\*Your Decision[^:]*:\*\*)(.*)$",
            repl_dec,
            body,
            count=1,
            flags=re.M,
        )
        # Always guarantee a clean blank line after every card
        new_body = new_body.rstrip("\n") + "\n\n"
        out.append("\n" + header.lstrip("\n"))
        out.append(new_body)
        cards += 1

    final_txt = "".join(out).rstrip("\n") + "\n\n" + sec2.lstrip("\n") if sec2 else "".join(out).rstrip("\n") + "\n"
    # Normalize any accidental triple blank lines before ### headings to exactly one blank line
    final_txt = re.sub(r"\n{3,}(###\s+\d+\.)", r"\n\n\1", final_txt)
    path.write_text(final_txt, encoding="utf-8")
    return cards, total_warnings


def main():
    ap = argparse.ArgumentParser(description="Stage-1E Fact-Check Sheet Post-Processor")
    ap.add_argument("--skandha", type=int, help="Skandha number (e.g. 3)")
    ap.add_argument("--chapter", type=int, help="Single chapter number")
    ap.add_argument("--all", action="store_true", help="Process all chapters in the skandha")
    ap.add_argument("--file", type=str, help="Direct path to a fact_check_sheet.md")
    args = ap.parse_args()

    targets = []
    if args.file:
        targets.append(Path(args.file))
    elif args.skandha and args.all:
        sk_dir = JSONS_DIR / f"sk{args.skandha}"
        targets = sorted(sk_dir.glob("ch*/fact_check_sheet.md"))
    elif args.skandha and args.chapter:
        targets.append(JSONS_DIR / f"sk{args.skandha}" / f"ch{args.chapter:02d}" / "fact_check_sheet.md")
    else:
        ap.error("Specify --file, or --skandha with --chapter or --all")

    total_files = 0
    total_cards = 0
    total_warns = 0
    for t in targets:
        if not t.exists():
            print(f"[SKIP] Missing: {t}")
            continue
        c, w = process_sheet(t)
        total_files += 1
        total_cards += c
        total_warns += w

    print(f"[STAGE-1E COMPLETE] Processed {total_files} sheet(s): {total_cards} cards upgraded, {total_warns} watchlist note(s) flagged.")


if __name__ == "__main__":
    main()
