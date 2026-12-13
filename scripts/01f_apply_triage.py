import argparse
import json
import re
from pathlib import Path

START_MARKER = "<!-- STAGE-1F-TRIAGE-START -->"
END_MARKER = "<!-- STAGE-1F-TRIAGE-END -->"


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\*?\([^)]*No change needed[^)]*\)\*?", "", text, flags=re.IGNORECASE).strip()
    if not cleaned:
        return []
    parts = [p.strip() for p in re.split(r"[.!?।॥]+", cleaned) if p.strip()]
    return parts


def parse_card_te_texts(sheet_text: str) -> dict[int, tuple[str, str]]:
    """Extract (current_te, proposed_te) for each numbered card in Section 1."""
    result = {}
    card_splits = re.split(r"(?=^### \d+\.)", sheet_text, flags=re.MULTILINE)
    for block in card_splits:
        m_num = re.match(r"^### (\d+)\.", block)
        if not m_num:
            continue
        num = int(m_num.group(1))
        m_curr = re.search(r"^- \*\*Current TE:\*\*\s*(.+)$", block, flags=re.MULTILINE)
        m_prop = re.search(r"^- \*\*Proposed TE:\*\*\s*(.+)$", block, flags=re.MULTILINE)
        curr_te = m_curr.group(1).strip() if m_curr else ""
        prop_te = m_prop.group(1).strip() if m_prop else ""
        result[num] = (curr_te, prop_te)
    return result


def check_sentence_merge(curr_te: str, prop_te: str) -> str | None:
    if not curr_te or not prop_te or "No change needed" in prop_te or "No TE change" in prop_te:
        return None
    c_sents = split_sentences(curr_te)
    p_sents = split_sentences(prop_te)
    if not c_sents or not p_sents:
        return None
    c_max = max(len(s.split()) for s in c_sents)
    p_max = max(len(s.split()) for s in p_sents)
    if len(p_sents) < len(c_sents) and p_max >= 16 and p_max >= c_max + 4:
        return f"Sentence merge ({len(c_sents)}→{len(p_sents)} sents, max {c_max}→{p_max} words)"
    return None


def should_flag(item: dict, merge_note: str | None = None) -> tuple[bool, list[str]]:
    reasons = []
    cf = item.get("curr_factual", 100)
    pf = item.get("prop_factual", 100)
    cr = item.get("curr_readability", 100)
    pr = item.get("prop_readability", 100)
    if pr < cr:
        reasons.append(f"Readability dropped ({cr}→{pr})")
    if pr < 85:
        reasons.append(f"Full-verse readability <85 ({pr})")
    if pf < cf:
        reasons.append(f"Factual dropped ({cf}→{pf})")
    if item.get("false_friend_or_clash"):
        reasons.append("False-friend/cultural clash")
    if item.get("bulky_gloss"):
        reasons.append("Bulky/parenthetical gloss")
    if item.get("major_rewrite") and (pf - cf) <= 3:
        reasons.append(f"Stylistic churn (Factual {cf}→{pf})")
    if merge_note:
        reasons.append(merge_note)
    if item.get("verdict") in ("TWEAK_PROPOSED", "KEEP_CURRENT", "CHECK_NUANCE"):
        if not reasons:
            reasons.append(item.get("verdict"))
    return (len(reasons) > 0), reasons


def build_triage_block(data: dict, card_te: dict[int, tuple[str, str]]) -> tuple[str, int, int]:
    cards = data.get("cards", [])
    flagged = []
    safe_nums = []
    merge_catches = 0

    for c in cards:
        num = c["card"]
        curr_te, prop_te = card_te.get(num, ("", ""))
        merge_note = check_sentence_merge(curr_te, prop_te)
        was_llm_flagged, _ = should_flag(c, None)
        is_flagged, triggers = should_flag(c, merge_note)
        if is_flagged:
            if merge_note and not was_llm_flagged:
                merge_catches += 1
            flagged.append((c, triggers, merge_note))
        else:
            safe_nums.append(num)

    total = len(cards)
    n_flag = len(flagged)
    n_safe = len(safe_nums)
    pct_skip = round((n_safe / total) * 100) if total else 0

    lines = [
        START_MARKER,
        f"## 🟡 Stage-1F Quick Triage Index — Only **{n_flag} / {total}** Cards Need Your Eye ({pct_skip}% Auto-Safe)",
        f"- **🟢 Auto-Safe (Skip — {n_safe} cards):** " + (", ".join(f"`#{n}`" for n in safe_nums) if safe_nums else "*None*"),
        "- **How to Use (Fastest Mode — Zero Scrolling):** Every `🟡` row is pre-filled with **`1F TE+EN`** (applies `Suggested TE` + mirrors into EN) or **`1D TE+EN`** (when flagged only for a sentence merge). Just read the rows below — leave approved rows untouched, and only change **`Decision`** (`N` to keep Current, `1D` for Stage-1D, `1F TE` for TE-only) or add **`User Notes`** on exceptions.",
        "",
    ]

    if flagged:
        lines.append("| Card | Verse | Factual | Readability | Verdict | Why Check & Suggested Better Wording | Decision | User Notes |")
        lines.append("| :-: | :-: | :-: | :-: | :---: | :--- | :---: | :--- |")
        for c, triggers, merge_note in flagged:
            card_no = c["card"]
            verse = c.get("verse", "")
            f_str = f"{c.get('curr_factual', '?')}→{c.get('prop_factual', '?')}"
            r_str = f"{c.get('curr_readability', '?')}→{c.get('prop_readability', '?')}"
            verdict = c.get("verdict", "CHECK")
            if verdict == "AUTO_SAFE" and merge_note:
                verdict = "SENT_MERGE"
            reason = (c.get("reason") or "; ".join(triggers)).replace("|", "\\|").replace("\n", " ").strip()
            if merge_note and merge_note not in reason:
                reason = f"[{merge_note}] {reason}"
            sug = (c.get("suggested_te") or "").replace("|", "\\|").replace("\n", " ").strip()
            detail = f"{reason}"
            if sug:
                detail += f" **Suggested TE:** `{sug}`"
                default_dec = "1F TE+EN"
            else:
                default_dec = "1D TE+EN"
            lines.append(f"| `#{card_no}` | `{verse}` | {f_str} | {r_str} | `{verdict}` | {detail} | {default_dec} |  |")
    else:
        lines.append("_All cards passed Stage-1F as Auto-Safe!_")

    sec2 = data.get("section2_flags") or []
    if sec2:
        lines.append("")
        lines.append("### 🟠 Section 2 Cultural Watchlist Flags")
        for s in sec2:
            v = s.get("verse", "")
            iss = (s.get("issue") or "").replace("\n", " ").strip()
            fix = (s.get("suggested_fix") or "").replace("\n", " ").strip()
            lines.append(f"- **`{v}`:** {iss} → *{fix}* | **Decision (`Y` / `N`):** Y | **Notes:** ")

    lines.append("")
    lines.append("---")
    lines.append(END_MARKER)
    return "\n".join(lines), n_flag, merge_catches


def move_section2_after_triage(text: str) -> str:
    """Move Section 2 (Surprising-but-Verified Canonical Notes) right after STAGE-1F block and before Section 1."""
    sec1_anchor = "## Section 1: Actionable Flags — Your Review"
    sec2_match = re.search(r"\n*(?:---\n+)?(## Section 2:[\s\S]*?)(?=\n+(?:## Section 1:|===)|\Z)", text)
    if not sec2_match or sec1_anchor not in text:
        return text
    sec2_body = sec2_match.group(1).strip()
    # If Section 2 is already before Section 1, do nothing
    if sec2_match.start() < text.index(sec1_anchor):
        return text
    # Remove Section 2 (and its leading --- separator if at the end) from its old spot
    before = text[:sec2_match.start()].rstrip()
    after = text[sec2_match.end():].lstrip("\n")
    text = before + ("\n\n" + after if after else "\n")
    # Insert Section 2 right before Section 1
    sec2_block = sec2_body + "\n\n---\n\n"
    text = text.replace(sec1_anchor, sec2_block + sec1_anchor, 1)
    return text


def inject_triage(sheet_path: Path, triage_path: Path) -> tuple[int, int, int, int]:
    data = json.loads(triage_path.read_text(encoding="utf-8"))
    text = sheet_path.read_text(encoding="utf-8")

    # Remove any previous Stage-1F block (idempotent)
    pattern = re.compile(re.escape(START_MARKER) + r"[\s\S]*?" + re.escape(END_MARKER) + r"\n*", re.MULTILINE)
    text = pattern.sub("", text)

    card_te = parse_card_te_texts(text)
    block, n_flag, merge_catches = build_triage_block(data, card_te)
    block += "\n\n"

    # Place Stage-1F right before Section 2 (if already moved) or before Section 1
    sec2_anchor = "## Section 2:"
    sec1_anchor = "## Section 1: Actionable Flags — Your Review"
    if sec2_anchor in text and sec1_anchor in text and text.index(sec2_anchor) < text.index(sec1_anchor):
        text = text.replace(sec2_anchor, block + sec2_anchor, 1)
    elif sec1_anchor in text:
        text = text.replace(sec1_anchor, block + sec1_anchor, 1)
    else:
        text = block + text

    # Ensure Section 2 sits right after Stage-1F and before Section 1
    text = move_section2_after_triage(text)

    sheet_path.write_text(text, encoding="utf-8")
    return len(data.get("cards", [])), n_flag, len(data.get("section2_flags") or []), merge_catches


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--skandha", type=int, required=True)
    p.add_argument("--chapters", type=str, required=True, help="Comma-separated chapter numbers or range like 11-33")
    p.add_argument("--triage-dir", type=str, required=True)
    args = p.parse_args()

    ch_nums = []
    for part in args.chapters.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            ch_nums.extend(range(int(a), int(b) + 1))
        else:
            ch_nums.append(int(part))

    base = Path(rf"c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk{args.skandha}")
    tdir = Path(args.triage_dir)

    tot_cards = 0
    tot_flagged = 0
    tot_sec2 = 0
    tot_merges = 0
    for ch in ch_nums:
        cc = f"ch{ch:02d}"
        sheet = base / cc / "fact_check_sheet.md"
        tjson = tdir / f"triage_{cc}.json"
        if not tjson.exists():
            print(f"[MISSING] {tjson}")
            continue
        total, n_flag, n_s2, n_m = inject_triage(sheet, tjson)
        tot_cards += total
        tot_flagged += n_flag
        tot_sec2 += n_s2
        tot_merges += n_m
        pct = round(((total - n_flag) / total) * 100) if total else 0
        m_tag = f" (+{n_m} sent-merge)" if n_m else ""
        print(f"  sk{args.skandha}/{cc}: {n_flag}/{total} NEEDS_EYE ({pct}% auto-safe){m_tag} | Sec2: {n_s2}")

    overall_pct = round(((tot_cards - tot_flagged) / tot_cards) * 100) if tot_cards else 0
    print(f"TOTAL: {tot_flagged}/{tot_cards} NEEDS_EYE ({overall_pct}% auto-safe) | +{tot_merges} sentence-merge catches | Sec2: {tot_sec2}")


if __name__ == "__main__":
    main()
