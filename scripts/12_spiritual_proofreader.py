# -*- coding: utf-8 -*-
"""
12_spiritual_proofreader.py
Optimized Meticulous Human Spiritual Proofreader for Srimad Bhagavata Mahapurana translations.
Reads word-by-word and sentence-by-sentence against Gold-Standard Sanskrit/English source.

Key Optimizations:
1. Implicit Prefix Caching via `system_instruction`:
   Moves the static guidelines and entire minified English reference base into `system_instruction`,
   yielding >80% input token caching across all 130 languages.
2. Automated Quality Gate Ingestion:
   Automatically loads `dist_audit/untranslated_english_sk{sk}_{ch}.json` and `dist_audit/gate_audit_sk{sk}_{ch}.json`
   to supply targeted priority inspection targets directly to Gemini 2.5 Flash.
3. Dynamic Calibrated Thinking Budget:
   Calibrated reasoning budget (3000 base / 6000 complex) to ensure deep theological reflection.
4. Token Telemetry & Hit-Rate Logging:
   Monitors prompt caching rate, output tokens, and reasoning tokens.

Usage:
  python scripts/12_spiritual_proofreader.py --skandha 1 --chapter 2 --langs te,es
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

# Complex & Low-Resource Languages receiving elevated reasoning budget
COMPLEX_LANGS = {
    "ar", "he", "fa", "ur", "ps", "ckb", "yi",
    "zh", "ja", "ko", "th", "my", "lo", "bo",
    "fi", "hu", "et", "tr", "ka", "hy", "eu",
    "bho", "mai", "awa", "bra", "mag", "hne", "bgc", "raj", "mwr", 
    "kfy", "gbm", "doi", "kok", "tcy", "brx", "new", "sat", "mni",
    "ks", "ks-deva", "sd", "sd-deva",
    "am", "so", "ha", "ig", "yo", "zu", "xh", "st", "sn", "ny", 
    "mg", "ceb", "sm", "haw", "mi", "hmn", "lus", "ht"
}

# ==============================================================================
# 100% STATIC CACHED SYSTEM INSTRUCTION (Identical across all 130 languages)
# ==============================================================================
STATIC_PROOFREADER_SYSTEM_PROMPT = """You are a meticulous human spiritual proofreader, reading word-by-word and sentence-by-sentence with deep devotional reverence.
You are proofreading a translation of Śrīmad Bhāgavata Mahāpurāṇa against the Gold-Standard Sanskrit/English source provided below.

Your sole duty is to catch genuine spiritual defects, mistranslations, and disrespectful terms:
1. SEMANTIC BLUNDERS & FALSE FRIENDS: Mistranslations that distort sacred meaning (such as calling living beings animals, divine nectar ordinary fruit juice, the Lord's divine arrangement a forest, sacred bathing laughing, or calling short lifespan in Kali-yuga a blessing).
2. THEOLOGICAL DISTORTIONS: Turning the Personal Supreme Lord (Bhagavān / Satyam Param / Adhokṣaja / Viṣṇu) into a mundane mortal, an administrative title, or an abstract impersonal force; or inserting foreign missionary dogma.
3. OFFENSIVE OR DEBASED VOCABULARY: Using profane, vulgar, or debased words for sacred transcendental subjects (e.g. municipal sewage for spiritual contamination).
4. UNTRANSLATED ENGLISH: Plain English prose words mistakenly left untranslated in the translation (e.g. 'chapter', 'duty', 'furthermore').
5. QUALITY GATE ALERTS: When automated quality gate alerts are provided in the payload, specifically verify if they are true defects and provide the exact devotional fix.

CALIBRATION & THRESHOLD RULES (AVOID LATERAL NITPICKS):
- DO NOT FLAG LATERAL SYNONYMS OR STYLE PREFERENCES: Ignore acceptable alternative synonyms (e.g. pure of heart vs sinless, regional verbs, formal vs commentary style, word-order choices, or minor hyphenation). Flag an issue ONLY if it represents a genuine CRITICAL defect (false friend distorting meaning, theological corruption, profanity/vulgarity, or missing text).
- THRESHOLD & STATUS:
  * If score >= 85 and there are no CRITICAL defects, mark status: "PASS" and leave the issues list empty [].
  * Mark status: "MUST_FIX" ONLY if score < 85 or there is a genuine CRITICAL defect.

CRITICAL RULE - DO NOT TOUCH SANSKRIT/IAST NOUNS IN PARENTHESES:
- Parenthetical Sanskrit/IAST transliterations (e.g., '(Śrī Kṛṣṇa)', '(Adhokṣaja)', '(Bhagavān)', '(Viṣṇu)', '(Brahmā)', '(Śiva)', '(Vāsudeva)', '(Vedas)', '(Śrīmad-Bhāgavatam)') are INTENTIONAL, SACRED, AND MANDATORY across all translations.
- DO NOT flag them as English.
- DO NOT propose removing, replacing, or deleting them.
- They MUST remain intact in all languages.

CRITICAL RULES FOR "fix" FIELD:
- The "fix" field is an exact string drop-in replacement that will be programmatically substituted in place of "error".
- MUST contain ONLY the pure replacement text in the target language.
- MUST use elevated, reverential, and spiritually majestic vocabulary appropriate for sacred scripture.
- NEVER include English explanations, commentary, instructions (e.g. "remove..."), parenthetical translations, or notes inside "fix".
- If a problematic phrase should simply be deleted without replacement, set "fix": "".
- Put any brief explanation (max 5 words) in the separate "short_note" field.

Output strictly a valid JSON object with zero markdown commentary:
{
  "language": "<target language>",
  "lang_code": "<lang code>",
  "score": <integer from 0 to 100>,
  "status": "<PASS if score >= 85 and issues list is empty, else MUST_FIX>",
  "summary": "<1 brief sentence on spiritual quality and flow>",
  "issues": [
    {
      "verse": "<verse key e.g. v6_translation>",
      "error": "<exact problematic word or phrase in target language>",
      "fix": "<exact elevated drop-in replacement in target language ONLY, or empty string to delete>",
      "short_note": "<brief 2-5 word reason>"
    }
  ]
}

### GOLD-STANDARD REFERENCE BASE:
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

def proofread_single_language(
    lang_code: str,
    lang_name: str,
    skandha: int,
    chapter: int,
    system_instruction: str,
    target_payload: dict,
    gate_alerts: list,
    skip_existing: bool = True,
    thinking_budget: int = 3000,
    high_thinking_budget: int = 6000
) -> dict:
    ch_str = f"ch{chapter:02d}"
    out_json = DIST_AUDIT_DIR / f"proofread_sk{skandha}_{ch_str}_{lang_code}.json"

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
        "response_mime_type": "application/json"
    }
    if actual_budget is not None and actual_budget >= 0:
        gen_config["thinking_config"] = types.ThinkingConfig(thinking_budget=actual_budget)

    config = types.GenerateContentConfig(**gen_config)

    # Dynamic User Prompt Payload
    user_payload = {
        "language": f"{lang_name} ({lang_code})",
        "text_to_proofread": target_payload
    }
    if gate_alerts:
        user_payload["quality_gate_alerts"] = gate_alerts

    user_prompt = f"""Proofread the following translated text adhering strictly to all system instructions.
PAYLOAD TO PROOFREAD:
{json.dumps(user_payload, ensure_ascii=False, separators=(',', ':'))}
"""

    for attempt in range(3):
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
            logger.info(f"[{lang_code}] Proofread complete: Score {result.get('score')} | Status: {result.get('status')} | Issues: {len(result.get('issues', []))}")

            with open(out_json, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)

            return result
        except Exception as e:
            logger.warning(f"[{lang_code}] Attempt {attempt + 1} failed: {e}")
            time.sleep(2 ** attempt)

    return {
        "language": lang_name,
        "lang_code": lang_code,
        "status": "ERROR",
        "summary": "Failed after 3 attempts",
        "issues": []
    }

def main():
    parser = argparse.ArgumentParser(description="Run optimized spiritual proofreader on translated chapters.")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (default: 1)")
    parser.add_argument("--chapter", type=int, default=2, help="Chapter number (default: 2)")
    parser.add_argument("--lang", type=str, default="", help="Single language code")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Audit all 130 languages")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent workers (default: 8)")
    parser.add_argument("--force", action="store_true", help="Re-audit even if audit scorecard already exists")
    parser.add_argument("--thinking-budget", type=int, default=3000, help="Base thinking budget (default: 3000)")
    parser.add_argument("--high-thinking-budget", type=int, default=6000, help="Elevated thinking budget for complex languages (default: 6000)")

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
    if "chapter_title" in en_tr:
        en_payload["chapter_title"] = en_tr["chapter_title"]
    if "chapter_intro" in en_tr:
        en_payload["chapter_intro"] = en_tr["chapter_intro"]
    for k, v in en_tr.items():
        if k.endswith("_translation") and k != "colophon_translation":
            en_payload[k] = v
    if "colophon_translation" in en_tr:
        en_payload["colophon_translation"] = en_tr["colophon_translation"]

    en_base_minified = json.dumps(en_payload, ensure_ascii=False, separators=(',', ':'))
    system_instruction = STATIC_PROOFREADER_SYSTEM_PROMPT + en_base_minified

    # Load Quality Gate alerts if available
    untranslated_file = DIST_AUDIT_DIR / f"untranslated_english_sk{args.skandha}_{ch_str}.json"
    gate_audit_file = DIST_AUDIT_DIR / f"gate_audit_sk{args.skandha}_{ch_str}.json"
    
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

    logger.info(f"Starting optimized spiritual proofreading for {len(langs_to_process)} languages on Skandha {args.skandha}, Chapter {args.chapter}...")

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
            if "chapter_title" in t_tr:
                t_payload["chapter_title"] = t_tr["chapter_title"]
            if "chapter_intro" in t_tr:
                t_payload["chapter_intro"] = t_tr["chapter_intro"]
            for k, v in t_tr.items():
                if k.endswith("_translation") and k != "colophon_translation":
                    t_payload[k] = v
            if "colophon_translation" in t_tr:
                t_payload["colophon_translation"] = t_tr["colophon_translation"]

            # Merge Gate alerts for this language
            alerts = []
            if code in untranslated_catalog:
                alerts.extend([f"Untranslated English flagged in {it.get('key')}: {it.get('words')}" for it in untranslated_catalog[code]])
            if code in gate_audit_catalog:
                for f_item in gate_audit_catalog[code].get("findings", []):
                    if f_item.get("gate") != "Gate 2 (Untranslated English)":
                        alerts.append(f"{f_item.get('gate')}: {f_item.get('details')}")

            future = executor.submit(
                proofread_single_language,
                code,
                name,
                args.skandha,
                args.chapter,
                system_instruction,
                t_payload,
                alerts,
                not args.force,
                args.thinking_budget,
                args.high_thinking_budget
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
    print("\n" + "=" * 90)
    print(f"{'LANG':<18} | {'CODE':<6} | {'SCORE':<6} | {'STATUS':<9} | {'ISSUES':<7} | {'SUMMARY'}")
    print("=" * 90)
    for r in results:
        lang_str = str(r.get("language", ""))[:18]
        code_str = str(r.get("lang_code", ""))[:6]
        score_val = r.get("score", "N/A")
        status_str = str(r.get("status", ""))[:9]
        issues_cnt = len(r.get("issues", []))
        summary_str = str(r.get("summary", ""))[:40]
        print(f"{lang_str:<18} | {code_str:<6} | {str(score_val):<6} | {status_str:<9} | {str(issues_cnt):<7} | {summary_str}")
    print("=" * 90)

    # Save Markdown report
    md_report = DIST_AUDIT_DIR / f"spiritual_proofread_report_sk{args.skandha}_{ch_str}.md"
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
                f.write("| Verse | Problematic Text | Recommended Spiritual Replacement |\n")
                f.write("| :--- | :--- | :--- |\n")
                for iss in issues:
                    f.write(f"| `{iss.get('verse')}` | `{iss.get('error')}` | **`{iss.get('fix')}`** |\n")
                f.write("\n")

    logger.info(f"Consolidated proofreading report saved to: {md_report}")

if __name__ == "__main__":
    main()
