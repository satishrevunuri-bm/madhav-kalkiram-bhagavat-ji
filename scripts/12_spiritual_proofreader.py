# -*- coding: utf-8 -*-
"""
12_spiritual_proofreader.py
Optimized Preacher-Editor Spiritual Proofreader for Srimad Bhagavata Mahapurana.

Key Optimizations (matching 02_generate_language_jsons.py):
1. 100% Language-Agnostic Prefix-Cached `system_instruction`:
   - Holds the Pravacana-kara & Master Literary Editor persona, universal 5-point
     audit rubric, JSON schema, and entire minified Gold-Standard English base
     (~3,500 invariant tokens across all 130 languages).
   - Zero language-specific clutter or cross-language examples inside system_instruction.
2. Modular Per-Language Watchlists (`config/proofreading_language_notes.json`):
   - Injected ONLY at the bottom of the dynamic user prompt for that specific language.
3. Stateless Non-Latin IAST Annotation:
   - For the 25 Non-Indian Non-Latin languages only, instructs the proofreader to
     attach Roman IAST in parentheses (<IAST>) on key Sanskrit divine/scriptural nouns
     without tracking repeat counts (03_run_quality_gates.py deterministically retains
     the first mention and strips subsequent duplicates).
4. Automated Quality Gate Ingestion + High Thinking & Output Headroom:
   - Loads dist_audit/untranslated_english_sk{sk}_{ch}.json and gate_audit_sk{sk}_{ch}.json.
   - Calibrated thinking budget (6000 base / 10000 complex), max_output_tokens=20000,
     and 5-attempt exponential backoff retries.

Usage:
  python scripts/12_spiritual_proofreader.py --skandha 1 --chapter 2 --langs te,ar,hi,kn,es --force
  python scripts/12_spiritual_proofreader.py --skandha 1 --chapter 2 --all-langs --workers 8
"""

import os
import sys
import json
import time
import argparse
import logging
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
SRC_DIR = PROJECT_ROOT / "src"
JSONS_ROOT = SRC_DIR / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"
DIST_AUDIT_DIR.mkdir(parents=True, exist_ok=True)

KEY_FILE = SCRIPT_DIR / "gcp_vertexai_key.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(KEY_FILE)

client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
MODEL_ID = "gemini-2.5-flash"

# 38 Indian & Subcontinental Languages (Strict Native Script Purity)
INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

# 25 Non-Indian, Non-Latin World Languages (Native Phonetics + Parenthetical Roman IAST)
NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am", "el"
}

# Complex & Low-Resource Languages receiving elevated reasoning budget
COMPLEX_LANGS = {
    "ar", "he", "fa", "ur", "ps", "ckb", "yi", "el",
    "zh", "ja", "ko", "th", "my", "lo", "bo", "si",
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "fi", "hu", "et", "tr", "ka", "hy", "eu",
    "ta", "te", "kn", "ml", "tcy", "or", "bn", "as", "pa", "gu", "mr",
    "bho", "mai", "awa", "bra", "mag", "hne", "bgc", "raj", "mwr",
    "kfy", "gbm", "doi", "kok", "brx", "new", "sat", "mni",
    "ks", "ks-deva", "sd", "sd-deva",
    "am", "so", "ha", "ig", "yo", "zu", "xh", "st", "sn", "ny",
    "mg", "ceb", "sm", "haw", "mi", "hmn", "lus", "ht", "gd"
}

# Known valid native cognates to exclude from noisy Gate 2 alerts
BENIGN_COGNATES = {
    "fr": {"compassion", "ignorance", "dissolution"},
    "la": {"labor"},
}

def build_static_system_instruction(skandha: int, chapter: int, en_base_minified: str) -> str:
    return f"""You are a revered Śrīmad Bhāgavata Mahāpurāṇa preacher (Pravacana-kāra / Kathā-vācaka) and master literary editor, deeply versed in Sanskrit, English, and the target language specified at the end of this prompt.
You know Canto {skandha} and Chapter {chapter} inside and out.

Your sacred duty is to proofread a translation of this chapter sentence-by-sentence against the Gold-Standard English base below, catching ONLY genuine defects that impair spiritual truth, grammatical accuracy, or devotional reverence:

1. SEMANTIC INVERSIONS & FALSE FRIENDS: Mistranslations that reverse, distort, or trivialize the sacred philosophical meaning of a verse.
2. GRAMMAR, VOICE & POLARITY ERRORS: Active/passive inversions, missing grammatical or case markers, verb/gender/agreement mismatches, or broken script punctuation/spacing.
3. HONORIFIC & SACRED REGISTER CONSISTENCY: Ensure the Supreme Lord and venerable sages consistently receive the highest respectful honorific pronouns, verb forms, and dignified native sacred titles across all verses—never dropping into casual singular mid-chapter or leaving raw foreign loanwords where a reverent native sacred title belongs.
4. UNTRANSLATED ENGLISH & SCRIPT PURITY: Fix every leaked English prose word (including items flagged in quality_gate_alerts) and remove unwanted inline explanatory parentheses when directed.
5. SCRIPT & LANGUAGE-SPECIFIC DIRECTIVES: Strictly apply the target_script_directive and any language_specific_checks provided at the end of the user prompt.

CALIBRATION (NO LATERAL NITPICKS & DO NOT BREAK STRUCTURE):
- Do NOT flag acceptable literary synonyms, valid regional phrasing, or stylistic word-order preferences.
- NEVER delete the UI middle-dot separator '·' in 'chapter_badge' (e.g., 'Chapter 2 · 34 Shlokas'), and NEVER delete em-dash clauses (such as 'who are Viṣṇu, Brahmā, and Śiva') or descriptive phrases that are present in the Gold-Standard English base.
- Score 0 to 100. Set status to "PASS" if score >= 85 and issues is empty []; otherwise set status to "MUST_FIX".

STRICT RULES FOR "error" AND "fix":
- "error" must be an exact, verbatim substring copied from the target verse (include 2-5 words of surrounding context when needed so it matches uniquely within that verse).
- "fix" must contain ONLY the exact drop-in replacement text in the target language (or "" to delete)—NEVER put English explanations, notes, or instructions inside "fix".
- Put a concise 2-6 word explanation in "short_note".

Return ONLY a valid JSON object matching this exact schema (zero markdown commentary):
{{
  "language": "<target language>",
  "lang_code": "<lang code>",
  "score": <integer 0-100>,
  "status": "<PASS or MUST_FIX>",
  "summary": "<1 brief sentence on devotional quality and flow>",
  "issues": [
    {{
      "verse": "<exact key e.g. v6_translation or chapter_badge>",
      "error": "<exact verbatim substring from target field>",
      "fix": "<exact drop-in replacement in target language ONLY, or empty string>",
      "short_note": "<2-6 word reason>"
    }}
  ]
}}

### GOLD-STANDARD ENGLISH REFERENCE BASE (Canto {skandha}, Chapter {chapter}):
{en_base_minified}
"""

def load_languages_map() -> dict:
    lang_file = CONFIG_DIR / "languages.json"
    if not lang_file.exists():
        raise FileNotFoundError(f"Language configuration file not found at: {lang_file}")
    with open(lang_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def load_language_proofreading_notes() -> dict:
    notes_file = CONFIG_DIR / "proofreading_language_notes.json"
    if not notes_file.exists():
        return {}
    try:
        with open(notes_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {k: v for k, v in data.items() if not k.startswith("_") and isinstance(v, list)}
    except Exception as e:
        logger.warning(f"Failed to load {notes_file}: {e}")
        return {}

def get_target_script_directive(lang_code: str) -> str:
    if lang_code in INDIAN_SUBCONTINENTAL_CODES:
        return (
            "Pure Native Indian Script: Enforce 100% pure native script with ZERO Latin/English characters "
            "and remove any unnecessary explanatory parenthetical glosses."
        )
    if lang_code in NON_INDIAN_NON_LATIN_CODES:
        return (
            "Non-Latin World Script with Roman IAST Anchors: Ensure key Sanskrit divine names and scriptural terms "
            "(Śrīmad-Bhāgavatam, Śrī Kṛṣṇa, Vāsudeva, Bhagavān, Adhokṣaja, Nārāyaṇa, Hari, Parama Puruṣa, "
            "Brahman, Paramātmā, Vyāsadeva, Śukadeva, Sūta Gosvāmī, Naimiṣāraṇya, Viṣvaksena, Prajāpatis, "
            "Viriñci, Hara, Viṣṇu, Brahmā, Śiva) carry their Roman IAST in parentheses like (Śrī Kṛṣṇa) directly after "
            "their native transliteration. Do NOT worry about counting or tracking repeated occurrences across verses—"
            "our deterministic post-processor automatically retains the first mention and strips duplicates."
        )
    return (
        "Latin Script: Preserve proper IAST diacritics on Sanskrit divine names and scriptural terms "
        "with no redundant parenthetical duplicates."
    )

def proofread_single_language(
    lang_code: str,
    lang_name: str,
    skandha: int,
    chapter: int,
    system_instruction: str,
    target_payload: dict,
    gate_alerts: list,
    lang_notes: list,
    skip_existing: bool = True,
    thinking_budget: int = 10000,
    high_thinking_budget: int = 10000,
    max_output_tokens: int = 28000
) -> dict:
    ch_str = f"ch{chapter:02d}"
    chapter_audit_dir = DIST_AUDIT_DIR / f"sk{skandha}" / ch_str
    chapter_audit_dir.mkdir(parents=True, exist_ok=True)
    out_json = chapter_audit_dir / f"proofread_sk{skandha}_{ch_str}_{lang_code}.json"

    if lang_code == "en":
        result = {
            "language": "English",
            "lang_code": "en",
            "score": 100,
            "status": "PASS",
            "summary": "Gold standard original reference language.",
            "issues": []
        }
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        return result

    if skip_existing and out_json.exists():
        try:
            with open(out_json, "r", encoding="utf-8") as f:
                cached = json.load(f)
                if "score" in cached and "issues" in cached:
                    logger.info(f"[{lang_code}] Skipping already proofread (Score: {cached.get('score')})")
                    return cached
        except Exception:
            pass

    actual_budget = high_thinking_budget if lang_code in COMPLEX_LANGS else thinking_budget
    gen_config = {
        "system_instruction": system_instruction,
        "temperature": 0.0,
        "response_mime_type": "application/json",
        "max_output_tokens": max_output_tokens
    }
    if actual_budget is not None and actual_budget >= 0:
        gen_config["thinking_config"] = types.ThinkingConfig(thinking_budget=actual_budget)

    config = types.GenerateContentConfig(**gen_config)

    # Dynamic User Prompt Payload
    user_payload = {
        "text_to_proofread": target_payload
    }
    if gate_alerts:
        user_payload["quality_gate_alerts"] = gate_alerts

    script_directive = get_target_script_directive(lang_code)
    notes_block = ""
    if lang_notes:
        bullet_lines = "\n".join(f"- {note}" for note in lang_notes)
        notes_block = f"\n### LANGUAGE-SPECIFIC CHECKS FOR {lang_name.upper()} ({lang_code}):\n{bullet_lines}\n"

    user_prompt = (
        f"Proofread the following translated chapter JSON against the Gold-Standard English base in the system instructions.\n"
        f"PAYLOAD TO PROOFREAD:\n"
        f"{json.dumps(user_payload, ensure_ascii=False, separators=(',', ':'))}\n\n"
        f"### TARGET SCRIPT DIRECTIVE:\n"
        f"- {script_directive}\n"
        f"{notes_block}\n"
        f"### TARGET LANGUAGE DIRECTIVE:\n"
        f"- Target Language: {lang_name} (Language Code: '{lang_code}')\n"
        f"- Return ONLY the valid JSON audit object with exact drop-in fixes in {lang_name}.\n"
    )

    for attempt in range(5):
        try:
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=user_prompt,
                config=config
            )
            usage = getattr(resp, "usage_metadata", None)
            if usage:
                prompt_toks = getattr(usage, "prompt_token_count", 0) or 0
                cached_toks = getattr(usage, "cached_content_token_count", 0) or 0
                cand_toks = getattr(usage, "candidates_token_count", 0) or 0
                thought_toks = getattr(usage, "thoughts_token_count", 0) or 0
                cache_pct = (cached_toks / prompt_toks * 100) if prompt_toks > 0 else 0.0
                logger.info(
                    f"[{lang_code}] Tokens: prompt={prompt_toks} (cached={cached_toks}, {cache_pct:.1f}%), "
                    f"candidates={cand_toks}, thoughts={thought_toks}"
                )

            result = json.loads(resp.text)
            result["language"] = lang_name
            result["lang_code"] = lang_code
            logger.info(
                f"[{lang_code}] Proofread complete: Score {result.get('score')} | "
                f"Status: {result.get('status')} | Issues: {len(result.get('issues', []))}"
            )

            with open(out_json, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
                f.write("\n")

            return result
        except Exception as e:
            wait_sec = min(30, 3 * (2 ** attempt))
            logger.warning(f"[{lang_code}] Attempt {attempt + 1}/5 failed: {e} (retrying in {wait_sec}s)")
            time.sleep(wait_sec)

    return {
        "language": lang_name,
        "lang_code": lang_code,
        "status": "ERROR",
        "summary": "Failed after 5 attempts",
        "issues": []
    }

def main():
    parser = argparse.ArgumentParser(description="Run optimized Preacher-Editor spiritual proofreader on translated chapters.")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (default: 1)")
    parser.add_argument("--chapter", type=int, default=2, help="Chapter number (default: 2)")
    parser.add_argument("--lang", type=str, default="", help="Single language code")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Audit all 130 languages")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent workers (default: 8)")
    parser.add_argument("--force", action="store_true", help="Re-audit even if audit scorecard already exists")
    parser.add_argument("--thinking-budget", type=int, default=10000, help="Base thinking budget (default: 10000)")
    parser.add_argument("--high-thinking-budget", type=int, default=10000, help="Elevated thinking budget for complex/non-Latin languages (default: 10000)")
    parser.add_argument("--max-output-tokens", type=int, default=28000, help="Maximum output tokens including thinking (default: 28000)")

    args = parser.parse_args()
    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"

    if not en_file.exists():
        logger.error(f"English reference file not found: {en_file}")
        sys.exit(1)

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)

    # Minify English translation reference
    en_tr = en_data.get("translate", {})
    en_payload = {}
    for hdr_key in ["chapter_badge", "chapter_title", "chapter_overview_label", "chapter_intro"]:
        if hdr_key in en_tr:
            en_payload[hdr_key] = en_tr[hdr_key]
    for k, v in en_tr.items():
        if k.endswith("_translation") and k != "colophon_translation":
            en_payload[k] = v
    if "colophon_translation" in en_tr:
        en_payload["colophon_translation"] = en_tr["colophon_translation"]

    en_base_minified = json.dumps(en_payload, ensure_ascii=False, separators=(',', ':'))
    system_instruction = build_static_system_instruction(args.skandha, args.chapter, en_base_minified)

    # Load Quality Gate alerts & language-specific proofreading notes
    chapter_audit_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str
    chapter_audit_dir.mkdir(parents=True, exist_ok=True)
    untranslated_file = chapter_audit_dir / f"untranslated_english_sk{args.skandha}_{ch_str}.json"
    gate_audit_file = chapter_audit_dir / f"gate_audit_sk{args.skandha}_{ch_str}.json"

    untranslated_catalog = {}
    if untranslated_file.exists():
        try:
            with open(untranslated_file, "r", encoding="utf-8") as f:
                untranslated_catalog = json.load(f)
        except Exception:
            pass

    gate_audit_catalog = {}
    if gate_audit_file.exists():
        try:
            with open(gate_audit_file, "r", encoding="utf-8") as f:
                gate_audit_catalog = json.load(f)
        except Exception:
            pass

    languages_map = load_languages_map()
    language_notes_map = load_language_proofreading_notes()

    if args.lang:
        langs_to_process = [(args.lang, languages_map.get(args.lang, args.lang.upper()))]
    elif args.langs:
        req_codes = [c.strip() for c in args.langs.split(",") if c.strip()]
        langs_to_process = [(code, languages_map.get(code, code.upper())) for code in req_codes]
    elif args.all_langs:
        langs_to_process = list(languages_map.items())
    else:
        logger.error("Please specify --lang, --langs, or --all-langs")
        sys.exit(1)

    logger.info(
        f"Starting Preacher-Editor spiritual proofreading for {len(langs_to_process)} languages "
        f"on Skandha {args.skandha}, Chapter {args.chapter} "
        f"(base_budget={args.thinking_budget}, high_budget={args.high_thinking_budget}, max_output_tokens={args.max_output_tokens})..."
    )

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {}
        for code, name in langs_to_process:
            target_file = chapter_dir / f"{code}_base.json"
            if not target_file.exists():
                continue
            with open(target_file, "r", encoding="utf-8") as f:
                t_data = json.load(f)
            t_tr = t_data.get("translate", {})
            t_payload = {}
            for hdr_key in ["chapter_badge", "chapter_title", "chapter_overview_label", "chapter_intro"]:
                if hdr_key in t_tr:
                    t_payload[hdr_key] = t_tr[hdr_key]
            for k, v in t_tr.items():
                if k.endswith("_translation") and k != "colophon_translation":
                    t_payload[k] = v
            if "colophon_translation" in t_tr:
                t_payload["colophon_translation"] = t_tr["colophon_translation"]

            # Merge genuine Gate alerts (filtering known benign cognates like French 'compassion')
            alerts = []
            benign = BENIGN_COGNATES.get(code, set())
            if code in untranslated_catalog:
                for it in untranslated_catalog[code]:
                    real_words = [w for w in it.get("words", []) if w.lower() not in benign]
                    if real_words:
                        alerts.append(f"Untranslated English flagged in {it.get('key')}: {real_words}")
            if code in gate_audit_catalog:
                for f_item in gate_audit_catalog[code].get("findings", []):
                    if f_item.get("gate") != "Gate 2 (Untranslated English)":
                        alerts.append(f"{f_item.get('gate')}: {f_item.get('details')}")

            lang_notes = language_notes_map.get(code, [])

            future = executor.submit(
                proofread_single_language,
                code,
                name,
                args.skandha,
                args.chapter,
                system_instruction,
                t_payload,
                alerts,
                lang_notes,
                not args.force,
                args.thinking_budget,
                args.high_thinking_budget,
                args.max_output_tokens
            )
            future_map[future] = code

        for future in concurrent.futures.as_completed(future_map):
            code = future_map[future]
            try:
                res = future.result()
                results.append(res)
            except Exception as e:
                logger.error(f"Thread failed for {code}: {e}")

    results.sort(key=lambda x: x.get("score", 0), reverse=True)

    # Print summary table
    print("\n" + "=" * 95)
    print(f"{'LANG':<18} | {'CODE':<8} | {'SCORE':<6} | {'STATUS':<9} | {'ISSUES':<7} | {'SUMMARY'}")
    print("=" * 95)
    for r in results:
        lang_str = str(r.get("language", ""))[:18]
        code_str = str(r.get("lang_code", ""))[:8]
        score_val = r.get("score", "N/A")
        status_str = str(r.get("status", ""))[:9]
        issues_cnt = len(r.get("issues", []))
        summary_str = str(r.get("summary", ""))[:40]
        print(f"{lang_str:<18} | {code_str:<8} | {str(score_val):<6} | {status_str:<9} | {str(issues_cnt):<7} | {summary_str}")
    print("=" * 95)

    # Save Markdown report
    md_report = chapter_audit_dir / f"spiritual_proofread_report_sk{args.skandha}_{ch_str}.md"
    with open(md_report, "w", encoding="utf-8") as f:
        f.write(f"# Spiritual Proofreading Report: Skandha {args.skandha}, Chapter {args.chapter}\n\n")
        f.write("| Language | Code | Score | Status | Issues | Summary |\n")
        f.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")
        for r in results:
            f.write(f"| {r.get('language')} | `{r.get('lang_code')}` | **{r.get('score')}** | `{r.get('status')}` | {len(r.get('issues', []))} | {r.get('summary')} |\n")

        f.write("\n\n## Actionable Issues Breakdown\n\n")
        for r in results:
            issues = r.get("issues", [])
            if issues:
                f.write(f"### {r.get('language')} (`{r.get('lang_code')}`)\n\n")
                f.write("| Verse | Problematic Text | Recommended Spiritual Replacement | Note |\n")
                f.write("| :--- | :--- | :--- | :--- |\n")
                for iss in issues:
                    f.write(f"| `{iss.get('verse')}` | `{iss.get('error')}` | **`{iss.get('fix')}`** | {iss.get('short_note', '')} |\n")
                f.write("\n")

    logger.info(f"Consolidated proofreading report saved to: {md_report}")

if __name__ == "__main__":
    main()
