# -*- coding: utf-8 -*-
"""
14_patch_single_verse.py
Surgical single-verse patcher across all 130 languages for Srimad Bhagavata Mahapurana.

Updates ONLY one target verse key (e.g., v20_translation) when a small refinement is made
to en_base.json, preserving all vetted translations, honorifics, dialect grammar, and IAST
in the rest of the verse and chapter.

Two-phase safe workflow:
  1. Generate staged patches + side-by-side Before/After Markdown diff (no JSONs modified):
     python scripts/14_patch_single_verse.py --skandha 1 --chapter 1 --verse v20_translation \
       --instruction "Replace the phrase for 'disguised as a human being' with reverent 'in human form'..." \
       --skip-langs en,te --workers 10
  2. Apply staged patches after vetting:
     python scripts/14_patch_single_verse.py --skandha 1 --chapter 1 --verse v20_translation --apply
"""

import os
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
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"

KEY_FILE = SCRIPT_DIR / "gcp_vertexai_key.json"
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(KEY_FILE)

MODEL_ID = "gemini-2.5-flash"

INDIAN_SUBCONTINENTAL_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

NON_INDIAN_NON_LATIN_CODES = {
    "ru", "uk", "be", "bg", "mk", "kk", "ky", "tg", "mn",
    "ar", "fa", "ckb", "ps",
    "he", "yi",
    "zh", "ja", "ko", "th", "lo", "my",
    "ka", "hy",
    "am", "el"
}

def load_languages_map() -> dict:
    with open(CONFIG_DIR / "languages.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def load_language_notes() -> dict:
    notes_file = CONFIG_DIR / "proofreading_language_notes.json"
    if not notes_file.exists():
        return {}
    with open(notes_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {k: v for k, v in data.items() if not k.startswith("_") and isinstance(v, list)}

def get_script_rule(lang_code: str) -> str:
    if lang_code in INDIAN_SUBCONTINENTAL_CODES:
        return "Pure native Indian script with ZERO Latin/English characters and ZERO parenthetical glosses."
    if lang_code in NON_INDIAN_NON_LATIN_CODES:
        return "Preserve exact existing script and any existing Roman IAST parentheticals already present in the current verse; do NOT add new parentheticals or drop existing ones."
    return "Latin script: preserve exact existing IAST diacritics on Sanskrit names."

def patch_one(
    client,
    lang_code: str,
    lang_name: str,
    verse_key: str,
    en_verse: str,
    current_verse: str,
    instruction: str,
    lang_notes: list,
    thinking_budget: int = 4000,
) -> dict:
    notes_txt = ""
    if lang_notes:
        notes_txt = "\nLANGUAGE NOTES:\n" + "\n".join(f"- {n}" for n in lang_notes) + "\n"

    system_instruction = (
        "You are a master Śrīmad Bhāgavata Mahāpurāṇa literary editor.\n"
        "Your ONLY job is to make ONE surgical, minimal edit to an already-vetted target-language verse "
        "to match a small wording refinement in the Gold-Standard English verse.\n"
        "RULES:\n"
        "1. Keep ALL unaffected words, honorifics, dialectal grammar, Sanskrit names, IAST diacritics, and punctuation IDENTICAL.\n"
        "2. Change ONLY the specific phrase described in the edit instruction.\n"
        "3. Never standardize a regional language into a neighboring language (e.g., keep Haryanvi as Haryanvi, Bhojpuri as Bhojpuri, etc.).\n"
        "4. If the current translation ALREADY expresses the refined meaning cleanly without any 'disguise/costume/mask' nuance, set changed=false and return the exact current text.\n"
        "5. Return ONLY valid JSON: {\"changed\": true/false, \"updated_text\": \"...\", \"note\": \"2-8 word summary\"}."
    )

    user_prompt = (
        f"TARGET LANGUAGE: {lang_name} ({lang_code})\n"
        f"SCRIPT RULE: {get_script_rule(lang_code)}\n"
        f"{notes_txt}\n"
        f"UPDATED GOLD-STANDARD ENGLISH ({verse_key}):\n{en_verse}\n\n"
        f"CURRENT {lang_name.upper()} ({verse_key}):\n{current_verse}\n\n"
        f"SURGICAL EDIT INSTRUCTION:\n{instruction}\n"
    )

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=0.0,
        response_mime_type="application/json",
        max_output_tokens=8192,
        thinking_config=types.ThinkingConfig(thinking_budget=thinking_budget),
    )

    for attempt in range(1, 6):
        try:
            resp = client.models.generate_content(
                model=MODEL_ID,
                contents=user_prompt,
                config=config,
            )
            parsed = json.loads(resp.text.strip())
            updated = parsed.get("updated_text", current_verse).strip()
            changed = bool(parsed.get("changed", updated != current_verse)) and (updated != current_verse)
            return {
                "lang_code": lang_code,
                "language": lang_name,
                "changed": changed,
                "before": current_verse,
                "after": updated,
                "note": parsed.get("note", ""),
            }
        except Exception as e:
            wait_s = min(30, 3 * attempt)
            logger.warning(f"[{lang_code}] Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"[{lang_code}] Failed after 5 attempts")

def main():
    parser = argparse.ArgumentParser(description="Surgical single-verse patcher across all languages.")
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--chapter", type=int, required=True)
    parser.add_argument("--verse", type=str, required=True, help="e.g. v20_translation")
    parser.add_argument("--instruction", type=str, default="")
    parser.add_argument("--langs", type=str, default="", help="Optional comma-separated subset")
    parser.add_argument("--skip-langs", type=str, default="en", help="Comma-separated codes to skip")
    parser.add_argument("--workers", type=int, default=10)
    parser.add_argument("--thinking-budget", type=int, default=4000)
    parser.add_argument("--apply", action="store_true", help="Apply staged patch JSON to base files")
    parser.add_argument("--exclude-apply", type=str, default="", help="Optional comma-separated codes to exclude on --apply")
    args = parser.parse_args()

    ch_dir = JSONS_ROOT / f"sk{args.skandha}" / f"ch{args.chapter:02d}"
    audit_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / f"ch{args.chapter:02d}"
    audit_dir.mkdir(parents=True, exist_ok=True)
    stage_json = audit_dir / f"patch_{args.verse}_sk{args.skandha}_ch{args.chapter:02d}.json"
    stage_md = audit_dir / f"patch_{args.verse}_sk{args.skandha}_ch{args.chapter:02d}.md"

    if args.apply:
        if not stage_json.exists():
            raise FileNotFoundError(f"Staged patch file not found: {stage_json}")
        staged = json.loads(stage_json.read_text(encoding="utf-8"))
        exclude = {x.strip() for x in args.exclude_apply.split(",") if x.strip()}
        applied = 0
        skipped = 0
        for rec in staged:
            code = rec["lang_code"]
            if code in exclude or not rec.get("changed"):
                skipped += 1
                continue
            jpath = ch_dir / f"{code}_base.json"
            data = json.loads(jpath.read_text(encoding="utf-8"))
            if data["translate"].get(args.verse) != rec["before"]:
                logger.warning(f"[{code}] Current verse differs from staged 'before', skipping.")
                skipped += 1
                continue
            data["translate"][args.verse] = rec["after"]
            jpath.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            applied += 1
        logger.info(f"[APPLIED] Updated {applied} language JSONs for {args.verse} (skipped {skipped}).")
        return

    if not args.instruction:
        raise ValueError("--instruction is required when generating staged patches.")

    lang_map = load_languages_map()
    notes_map = load_language_notes()
    en_data = json.loads((ch_dir / "en_base.json").read_text(encoding="utf-8"))
    en_verse = en_data["translate"][args.verse]

    skip_set = {x.strip() for x in args.skip_langs.split(",") if x.strip()}
    if args.langs:
        target_codes = [x.strip() for x in args.langs.split(",") if x.strip() and x.strip() not in skip_set]
    else:
        target_codes = [c for c in lang_map.keys() if c not in skip_set]

    client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
    logger.info(f"Staging surgical {args.verse} patches across {len(target_codes)} languages (workers={args.workers})...")

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {}
        for code in target_codes:
            jpath = ch_dir / f"{code}_base.json"
            data = json.loads(jpath.read_text(encoding="utf-8"))
            cur = data["translate"][args.verse]
            futs[ex.submit(
                patch_one,
                client, code, lang_map.get(code, code), args.verse,
                en_verse, cur, args.instruction, notes_map.get(code, []), args.thinking_budget
            )] = code

        for fut in concurrent.futures.as_completed(futs):
            code = futs[fut]
            try:
                res = fut.result()
                results.append(res)
                tag = "CHANGED" if res["changed"] else "UNCHANGED"
                logger.info(f"[{res['lang_code']}] {tag}: {res['note']}")
            except Exception as exc:
                logger.error(f"[{code}] FAILED: {exc}")
                results.append({
                    "lang_code": code,
                    "language": lang_map.get(code, code),
                    "changed": False,
                    "before": json.loads((ch_dir / f"{code}_base.json").read_text(encoding="utf-8"))["translate"][args.verse],
                    "after": "",
                    "note": f"ERROR: {exc}",
                })

    results.sort(key=lambda r: (not r["changed"], r["lang_code"]))
    stage_json.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    changed_cnt = sum(1 for r in results if r["changed"])
    unchanged_cnt = len(results) - changed_cnt
    md_lines = [
        f"# Surgical Patch Diff: Skandha {args.skandha}, Chapter {args.chapter} — `{args.verse}`",
        "",
        f"- **Updated English Base:** {en_verse}",
        f"- **Total Audited:** `{len(results)}` | **Changed:** `{changed_cnt}` | **Already Clean (Unchanged):** `{unchanged_cnt}`",
        "",
        "| Code | Language | Status | Before | After | Note |",
        "| :--- | :--- | :---: | :--- | :--- | :--- |",
    ]
    for r in results:
        st = "CHANGED" if r["changed"] else "UNCHANGED"
        b = r["before"].replace("|", "\\|").replace("\n", " ")
        a = r["after"].replace("|", "\\|").replace("\n", " ")
        n = r["note"].replace("|", "\\|").replace("\n", " ")
        md_lines.append(f"| `{r['lang_code']}` | {r['language']} | `{st}` | {b} | {a} | {n} |")

    stage_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    logger.info(f"Staged JSON: {stage_json}")
    logger.info(f"Diff Report: {stage_md} (Changed={changed_cnt}, Unchanged={unchanged_cnt})")

if __name__ == "__main__":
    main()
