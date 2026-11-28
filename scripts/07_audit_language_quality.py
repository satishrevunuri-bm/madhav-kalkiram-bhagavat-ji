# -*- coding: utf-8 -*-
"""
07_audit_language_quality.py
Automated AI Linguistic & Theological Quality Auditor for Srimad Bhagavatam translations.
Audits generated language base JSONs against Sanskrit roots and the Gold-Standard English Baseline.
Evaluates:
  1. Theological Fidelity (Bhakti reverence, Absolute Truth personification)
  2. Syntactic & Idiomatic Naturalness (no literal English calques or false friends)
  3. Proper Noun & Delimiter Integrity
Outputs a comprehensive Markdown scorecard report in dist_audit/

Usage:
  python scripts/07_audit_language_quality.py --skandha 1 --chapter 1 --langs hi,ta,bn,es,ru,ja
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

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s]: %(message)s')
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

AUDIT_RUBRIC_PROMPT = """
You are an impartial, world-class Vedic scholar and computational linguist auditing translations of Śrīmad Bhāgavata Mahāpurāṇa.
You are evaluating a translation from English to {target_language} for Skandha {skandha}, Chapter {chapter}.

Evaluate the provided translation samples (covering Verse 1, 2, 8, 15, 23, Chapter Overview, and Colophon) across 4 strict criteria:
1. THEOLOGICAL FIDELITY (1-5):
   - Is 'Satyam Param' revered as the Personal Embodiment of Absolute Truth?
   - Is Bhagavān Śrī Kṛṣṇa glorified with supreme reverence (Bhakti)?
   - Are sacred concepts (Dharma, Rasa, Yajna, Maya) translated with deep spiritual depth rather than secularized/mundane terms?
2. SYNTACTIC & IDIOMATIC NATURALNESS (1-5):
   - Does the text read like majestic, authentic literature in {target_language}?
   - Is it free from awkward English prepositional calques (e.g. mechanical literal translations like 'in essence' into literal locatives)?
3. PURITY & FALSE FRIENDS (1-5):
   - Are sacred entities treated with purity (e.g. for Holy Ganga, avoiding vernacular false friends like terms for deceased persons)?
   - Are spiritual titles free from mundane corporate/administrative vocabulary?
4. STRUCTURAL INTEGRITY (1-5):
   - Are standard Western numerals (0-9) used in shloka dandas?
   - Is the word-by-word Anvaya cleanly structured with em-dashes (`—`)?

Return a valid JSON object matching this exact schema:
{{
  "language": "{target_language}",
  "lang_code": "{lang_code}",
  "theological_fidelity_score": float,
  "syntactic_naturalness_score": float,
  "purity_score": float,
  "structural_integrity_score": float,
  "overall_score": float,
  "status": "PASS" or "FLAG_FOR_REVIEW",
  "summary": "Brief 2-3 sentence assessment of the quality in this language.",
  "strengths": ["list of 2-3 key strengths observed"],
  "observations": ["list of any subtle nuances, observations, or suggestions for perfection"]
}}
"""

def audit_single_language(lang_code: str, lang_name: str, skandha: int, chapter: int) -> dict:
    ch_str = f"ch{chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{skandha}" / ch_str
    en_file = chapter_dir / "en_base.json"
    target_file = chapter_dir / f"{lang_code}_base.json"

    if not target_file.exists():
        logger.error(f"Target file not found: {target_file}")
        return {"lang_code": lang_code, "status": "FILE_NOT_FOUND"}

    with open(en_file, "r", encoding="utf-8") as f:
        en_data = json.load(f)
    with open(target_file, "r", encoding="utf-8") as f:
        target_data = json.load(f)

    # Extract sample verses for targeted audit
    sample_keys = [
        "chapter_title", "chapter_intro",
        "v1_translation", "v1_synonyms",
        "v2_translation",
        "v8_translation",
        "v15_translation",
        "v23_translation",
        "colophon_translation"
    ]

    en_sample = {k: en_data.get("translate", {}).get(k, "") for k in sample_keys}
    target_sample = {k: target_data.get("translate", {}).get(k, "") for k in sample_keys}

    user_payload = {
        "english_baseline": en_sample,
        "target_translation": target_sample
    }

    prompt = AUDIT_RUBRIC_PROMPT.format(
        target_language=lang_name,
        lang_code=lang_code,
        skandha=skandha,
        chapter=chapter
    )

    config = types.GenerateContentConfig(
        temperature=0.0,
        response_mime_type="application/json"
    )

    try:
        resp = client.models.generate_content(
            model=MODEL_ID,
            contents=[prompt, json.dumps(user_payload, ensure_ascii=False, indent=2)],
            config=config
        )
        result = json.loads(resp.text)
        logger.info(f"[{lang_code}] Audit completed: Score {result.get('overall_score')} -> {result.get('status')}")
        return result
    except Exception as e:
        logger.error(f"[{lang_code}] Audit failed: {e}")
        return {
            "language": lang_name,
            "lang_code": lang_code,
            "status": "ERROR",
            "summary": str(e)
        }

def generate_markdown_report(results: list, skandha: int, chapter: int, out_path: Path):
    md = [
        f"# Linguistic & Theological Quality Audit Report",
        f"**Scripture:** Śrīmad Bhāgavata Mahāpurāṇa · **Canto {skandha}, Chapter {chapter}**",
        f"**Date:** {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Evaluator Engine:** Gemini 2.5 Flash (`temperature=0.0`) with Adversarial Vedic Rubric",
        "",
        "## Executive Summary Table",
        "",
        "| Language | Code | Theological (1-5) | Naturalness (1-5) | Purity (1-5) | Structural (1-5) | Overall Score | Status |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"
    ]

    for r in results:
        if r.get("status") == "ERROR":
            md.append(f"| {r.get('language')} | `{r.get('lang_code')}` | - | - | - | - | - | **ERROR** |")
            continue
        status_badge = "✅ **PASS**" if r.get("status") == "PASS" else "⚠️ **REVIEW**"
        md.append(
            f"| {r.get('language')} | `{r.get('lang_code')}` | "
            f"{r.get('theological_fidelity_score', 0):.1f} | "
            f"{r.get('syntactic_naturalness_score', 0):.1f} | "
            f"{r.get('purity_score', 0):.1f} | "
            f"{r.get('structural_integrity_score', 0):.1f} | "
            f"**{r.get('overall_score', 0):.2f}** | {status_badge} |"
        )

    md.append("")
    md.append("---")
    md.append("## Detailed Language Audits")
    md.append("")

    for r in results:
        if r.get("status") == "ERROR":
            continue
        md.append(f"### {r.get('language')} (`{r.get('lang_code')}`)")
        md.append(f"- **Overall Score:** {r.get('overall_score', 0):.2f} / 5.0 ({r.get('status')})")
        md.append(f"- **Summary:** {r.get('summary')}")
        md.append("- **Key Strengths:**")
        for s in r.get("strengths", []):
            md.append(f"  * {s}")
        md.append("- **Nuances & Observations:**")
        for o in r.get("observations", []):
            md.append(f"  * {o}")
        md.append("")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    logger.info(f"Audit report saved to: {out_path}")

def main():
    parser = argparse.ArgumentParser(description="Audit Bhagavatam language translations")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    parser.add_argument("--langs", type=str, default=None, help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Audit all available languages in chapter")
    parser.add_argument("--workers", type=int, default=8, help="Concurrent auditor worker threads")
    args = parser.parse_args()

    with open(CONFIG_DIR / "languages.json", "r", encoding="utf-8") as f:
        languages_map = json.load(f)

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str

    if args.langs:
        codes = [c.strip().lower() for c in args.langs.split(",") if c.strip()]
    elif args.all_langs:
        available_files = list(chapter_dir.glob("*_base.json"))
        codes = [f.stem.replace("_base", "") for f in available_files if f.name != "en_base.json"]
    else:
        print("Please specify --langs <code> or --all-langs. Example: python scripts/07_audit_language_quality.py --all-langs")
        return

    logger.info(f"Initiating quality audit for {len(codes)} languages using {args.workers} workers...")
    results = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_to_code = {
            executor.submit(audit_single_language, code, languages_map.get(code, code.upper()), args.skandha, args.chapter): code
            for code in codes
        }
        for future in concurrent.futures.as_completed(future_to_code):
            code = future_to_code[future]
            try:
                res = future.result()
                results.append(res)
            except Exception as e:
                logger.error(f"[{code}] Audit task threw error: {e}")
                results.append({
                    "language": languages_map.get(code, code.upper()),
                    "lang_code": code,
                    "status": "ERROR",
                    "summary": str(e)
                })

    # Sort results alphabetically by language name
    results.sort(key=lambda r: r.get("language", ""))

    report_suffix = "full_audit" if args.all_langs else "audit"
    report_path = DIST_AUDIT_DIR / f"sk{args.skandha}_{ch_str}_{report_suffix}.md"
    generate_markdown_report(results, args.skandha, args.chapter, report_path)

    passed = sum(1 for r in results if r.get("status") == "PASS")
    flagged = sum(1 for r in results if r.get("status") != "PASS")
    print(f"\n[AUDIT COMPLETED] {len(results)} Languages Audited: {passed} PASSED, {flagged} FLAGGED.")
    print(f"Comprehensive Audit Report written to: {report_path}")

if __name__ == "__main__":
    main()
