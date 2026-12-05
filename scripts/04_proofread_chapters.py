# -*- coding: utf-8 -*-
"""
04_proofread_chapters.py — Stage 2B of Śrīmad Bhāgavata Mahāpurāṇa Pipeline v3
Strict 2-Metric Automated Spiritual & Linguistic Proofreader + Auto-Triage.

Metrics (HARD CAP: 5 + 5 = 10 MAX per language):
  1. `grammar_tense_breaking` (max 5): Spelling typos, broken/colloquial grammar or wrong tense/voice,
     broken honorifics, script-mixing leaks, or Gate 9 hard-ban leaks.
  2. `inverted_meaning` (max 5): Reversed, doctrinally distorted, false-friend mistranslated, or
     omitted/compressed meanings compared to `en_base.json`.

Auto-Triage:
  - `PASS_CLEAN`    : 0 findings AND Stage 2A Gates 1-10 clean
  - `AUTO_APPLY`    : 1-9 findings (and not hitting 10 cap / no Gate 8 CRITICAL)
  - `MANUAL_REVIEW` : 10 findings (cap reached) OR Gate 8 CRITICAL failure

Outputs:
  - dist_audit/sk{sk}/ch{ch}/proofread_v3/{lang}.json
  - dist_audit/sk{sk}/ch{ch}/proofread_triage_sk{sk}_ch{ch}.json
  - dist_audit/sk{sk}/ch{ch}/proofread_summary_sk{sk}_ch{ch}.md

Usage:
  python scripts/04_proofread_chapters.py --skandha 1 --chapter 1 --langs te,bgc,ckb,ja,es
  python scripts/04_proofread_chapters.py --skandha 1 --chapter 1 --all-langs --workers 8
  python scripts/04_proofread_chapters.py --skandha 1 --chapter 1 --langs te,bgc,ckb,ja,es --model gemini-3.5-flash-lite
"""

import os
import re
import json
import time
import logging
import argparse
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(threadName)s: %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
CARDS_DIR = CONFIG_DIR / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(SCRIPT_DIR / "gcp_vertexai_key.json")

DEFAULT_MODEL = "gemini-3.1-flash-lite"
DEFAULT_LOCATION = "global"
PRICE_IN_PER_1M = 0.25
PRICE_OUT_PER_1M = 1.50

MAX_PER_METRIC = 5

def load_languages_map() -> dict:
    with open(CONFIG_DIR / "languages.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def build_static_proofread_system_prompt(skandha: int, chapter: int, en_tr: dict) -> str:
    en_subset = {
        k: v for k, v in en_tr.items()
        if isinstance(v, str) and (
            k.endswith("_translation")
            or k in ["chapter_badge", "chapter_title", "chapter_intro", "colophon_translation", "shloka_prefix", "verses_label"]
        )
    }
    return (
        "You are a revered Śrīmad Bhāgavata Mahāpurāṇa preacher (Pravacana-kāra / Kathā-vācaka) "
        "in Sanskrit, English, and the target language specified at the bottom of the prompt. "
        f"You know Skanda {skandha}, Canto {skandha}, Chapter {chapter} in English, Sanskrit and target language.\n"
        "Your sacred duty is to proofread the target-language chapter word by word and sentence by sentence "
        "against the English reference and Target Language Card.\n\n"
        "AUDIT LAWS (HARD CAP: 5 + 5 = 10 MAX):\n"
        "1. `grammar_tense_breaking` (MAX 5): Report ONLY unambiguous spelling typos, colloquial/grammar/tense/honorific "
        "breaks violating `register_and_grammar_rules`, or wrong sacred terminology violating `core_sacred_glossary`.\n"
        "2. `inverted_meaning` (MAX 5): Report ONLY reversed active/passive voice, inverted/distorted meaning, "
        "dropped/compressed clauses, or real Stage 2A gate alerts (e.g., Gate 6/10).\n"
        "3. ZERO NITPICKING: Do NOT suggest stylistic rewrites or synonym swaps when already accurate, grammatical, "
        "and reverent. Return empty lists `[]` if clean.\n"
        "4. VERBATIM PATCH: Copy `error_sentence` character-for-character (including exact punctuation) from `target[key]`, "
        "and supply its complete drop-in `fix_sentence`.\n"
        "5. OUTPUT: Return ONLY valid JSON:\n"
        '{"grammar_tense_breaking":[{"key":"...","reason":"...","error_sentence":"...","fix_sentence":"..."}],'
        '"inverted_meaning":[{"key":"...","reason":"...","error_sentence":"...","fix_sentence":"..."}]}\n\n'
        "### ENGLISH REFERENCE TEXT:\n"
        + json.dumps(en_subset, ensure_ascii=False, separators=(",", ":"))
    )

def proofread_one_language(
    client,
    model_id: str,
    lang_code: str,
    lang_name: str,
    skandha: int,
    chapter: int,
    sys_prompt: str,
    gate_info: dict,
    out_dir: Path,
    thinking_level: str = "MEDIUM",
    max_output_tokens: int = 24576,
) -> dict:
    ch_str = f"ch{chapter:02d}"
    tgt_file = JSONS_ROOT / f"sk{skandha}" / ch_str / f"{lang_code}_base.json"
    if not tgt_file.exists():
        raise FileNotFoundError(f"Target chapter JSON missing: {tgt_file}")

    tgt_tr = json.loads(tgt_file.read_text(encoding="utf-8")).get("translate", {})
    tgt_subset = {
        k: v for k, v in tgt_tr.items()
        if isinstance(v, str) and (
            k.endswith("_translation")
            or k in ["chapter_badge", "chapter_title", "chapter_intro", "colophon_translation", "shloka_prefix", "verses_label"]
        )
    }

    card = json.loads((CARDS_DIR / f"{lang_code}.json").read_text(encoding="utf-8"))
    raw_glossary = card.get("core_sacred_glossary", {})
    glossary_to_send = {
        k: re.sub(r"\s*\[avoid:[^\]]*\]", "", str(v)).strip()
        for k, v in raw_glossary.items()
        if str(v).strip()
    }
    card_compact = {
        "script_group": card.get("script_group"),
        "register_and_grammar_rules": card.get("register_and_grammar_rules", []),
        "core_sacred_glossary": glossary_to_send,
    }

    gate_findings = gate_info.get("findings", []) if gate_info else []
    gate_block = ""
    if gate_findings:
        gate_block = (
            "\nSTAGE 2A DETERMINISTIC QUALITY GATE ALERTS (FIX THESE IF REAL):\n"
            + json.dumps(gate_findings, ensure_ascii=False, separators=(",", ":"))
            + "\n"
        )

    user_prompt = (
        f"TARGET LANGUAGE: {lang_name} (code: '{lang_code}')\n"
        f"PERSONA: Proofread this chapter word by word and sentence by sentence as a revered native {lang_name} Śrīmad Bhāgavata Kathā-vācaka.\n"
        "TARGET LANGUAGE CARD:\n"
        + json.dumps(card_compact, ensure_ascii=False, separators=(",", ":"))
        + gate_block
        + "\nTARGET TRANSLATION JSON TO PROOFREAD:\n"
        + json.dumps(tgt_subset, ensure_ascii=False, separators=(",", ":"))
        + "\n\nReturn ONLY valid JSON matching the 2-metric schema (empty arrays if clean)."
    )

    t0 = time.time()
    for attempt in range(1, 6):
        cur_thinking = thinking_level.upper() if attempt == 1 else ("MEDIUM" if thinking_level.upper() == "HIGH" else thinking_level.upper())
        cur_temp = 0.0 if attempt == 1 else 0.15
        tcfg = types.ThinkingConfig(thinking_level=cur_thinking) if cur_thinking and cur_thinking != "NONE" else None
        cfg = types.GenerateContentConfig(
            system_instruction=sys_prompt,
            temperature=cur_temp,
            response_mime_type="application/json",
            max_output_tokens=max_output_tokens,
            **({"thinking_config": tcfg} if tcfg else {}),
        )
        try:
            resp = client.models.generate_content(model=model_id, contents=user_prompt, config=cfg)
            usage = getattr(resp, "usage_metadata", None)
            in_tok = getattr(usage, "prompt_token_count", 0) or 0
            cached_tok = getattr(usage, "cached_content_token_count", 0) or 0
            out_tok = getattr(usage, "candidates_token_count", 0) or 0
            thk_tok = getattr(usage, "thoughts_token_count", 0) or 0
            cand = resp.candidates[0] if getattr(resp, "candidates", None) else None
            fin_reason = getattr(cand, "finish_reason", "UNKNOWN") if cand else "NO_CAND"
            cost = (in_tok / 1e6) * PRICE_IN_PER_1M + ((out_tok + thk_tok) / 1e6) * PRICE_OUT_PER_1M

            if not resp.text:
                raise ValueError(f"Empty resp.text (finish={fin_reason}, out={out_tok}, thk={thk_tok})")
            raw = resp.text.strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
            try:
                parsed = json.loads(raw)
            except Exception as je:
                raise ValueError(f"{je} (finish={fin_reason}, out={out_tok}, thk={thk_tok}, think={cur_thinking})")

            g_list = (parsed.get("grammar_tense_breaking") or [])[:MAX_PER_METRIC]
            m_list = (parsed.get("inverted_meaning") or [])[:MAX_PER_METRIC]
            total_f = len(g_list) + len(m_list)

            has_critical_gate = any(f.get("severity") == "CRITICAL" for f in gate_findings)
            gates_clean = len(gate_findings) == 0

            if has_critical_gate or total_f >= (MAX_PER_METRIC * 2):
                triage = "MANUAL_REVIEW"
            elif total_f == 0 and gates_clean:
                triage = "PASS_CLEAN"
            elif total_f == 0 and not gates_clean:
                triage = "MANUAL_REVIEW"
            else:
                triage = "AUTO_APPLY"

            result = {
                "lang_code": lang_code,
                "language": lang_name,
                "model": model_id,
                "triage": triage,
                "counts": {
                    "grammar_tense_breaking": len(g_list),
                    "inverted_meaning": len(m_list),
                    "total": total_f,
                    "stage2a_gates": len(gate_findings),
                },
                "cost": round(cost, 5),
                "grammar_tense_breaking": g_list,
                "inverted_meaning": m_list,
                "stage2a_gate_findings": gate_findings,
            }
            (out_dir / f"{lang_code}.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )
            cache_pct = (cached_tok / in_tok * 100.0) if in_tok > 0 else 0.0
            logger.info(
                f"[{lang_code:8s}] {triage:13s} | gram={len(g_list)} mean={len(m_list)} gates={len(gate_findings)} | "
                f"{time.time()-t0:4.1f}s in={in_tok}(c={cache_pct:.0f}%) out={out_tok} thk={thk_tok} | ${cost:.4f}"
            )
            return result
        except Exception as e:
            wait_s = min(30, 4 * attempt)
            logger.warning(f"[{lang_code}] Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"[{lang_code}] Stage 2B failed after 5 attempts")

def write_markdown_summary(summary_path: Path, skandha: int, chapter: int, model_id: str, results: list, total_cost: float):
    by_triage = {"PASS_CLEAN": [], "AUTO_APPLY": [], "MANUAL_REVIEW": []}
    for r in sorted(results, key=lambda x: x["lang_code"]):
        by_triage.setdefault(r["triage"], []).append(r)

    lines = [
        f"# Stage 2B Proofread Summary — Skandha {skandha}, Chapter {chapter}",
        f"- **Model:** `{model_id}` | **Languages:** `{len(results)}` | **Total Cost:** `${total_cost:.4f}`",
        f"- **Triage:** `PASS_CLEAN={len(by_triage['PASS_CLEAN'])}` | "
        f"`AUTO_APPLY={len(by_triage['AUTO_APPLY'])}` | `MANUAL_REVIEW={len(by_triage['MANUAL_REVIEW'])}`",
        "",
        "| Lang | Language | Triage | Grammar/Tense | Inverted Meaning | Stage 2A Gates | Cost |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in sorted(results, key=lambda x: x["lang_code"]):
        c = r["counts"]
        lines.append(
            f"| `{r['lang_code']}` | {r['language']} | **{r['triage']}** | "
            f"{c['grammar_tense_breaking']}/5 | {c['inverted_meaning']}/5 | {c['stage2a_gates']} | `${r['cost']:.4f}` |"
        )

    for r in sorted(results, key=lambda x: x["lang_code"]):
        if r["counts"]["total"] == 0 and r["counts"]["stage2a_gates"] == 0:
            continue
        lines.append("")
        lines.append(f"## `{r['lang_code']}` — {r['language']} (`{r['triage']}`)")
        for bucket in ("grammar_tense_breaking", "inverted_meaning"):
            items = r.get(bucket, [])
            if not items:
                continue
            lines.append(f"### {bucket} ({len(items)})")
            for idx, it in enumerate(items, 1):
                lines.append(f"{idx}. **`{it.get('key')}`** — {it.get('reason')}")
                lines.append(f"   - **Before:** {it.get('error_sentence')}")
                lines.append(f"   - **After:** {it.get('fix_sentence')}")

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description="Stage 2B (Pipeline v3): Strict 2-Metric Proofreader & Auto-Triage.")
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--chapter", type=int, default=1)
    parser.add_argument("--lang", type=str, default="")
    parser.add_argument("--langs", type=str, default="")
    parser.add_argument("--all-langs", action="store_true")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--location", type=str, default=DEFAULT_LOCATION)
    parser.add_argument("--thinking-level", type=str, default="MEDIUM")
    parser.add_argument("--max-output-tokens", type=int, default=24576)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    en_file = JSONS_ROOT / f"sk{args.skandha}" / ch_str / "en_base.json"
    en_tr = json.loads(en_file.read_text(encoding="utf-8")).get("translate", {})

    audit_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str
    out_dir = audit_dir / "proofread_v3"
    out_dir.mkdir(parents=True, exist_ok=True)

    gate_file = audit_dir / f"gate_audit_sk{args.skandha}_{ch_str}.json"
    gate_map = json.loads(gate_file.read_text(encoding="utf-8")) if gate_file.exists() else {}

    lang_map = load_languages_map()
    if args.all_langs:
        targets = [c for c in lang_map.keys() if c != "en"]
    elif args.langs:
        targets = [x.strip() for x in args.langs.split(",") if x.strip() and x.strip() != "en"]
    elif args.lang:
        targets = [args.lang.strip()]
    else:
        raise ValueError("Specify --lang, --langs, or --all-langs")

    sys_prompt = build_static_proofread_system_prompt(args.skandha, args.chapter, en_tr)
    client = genai.Client(vertexai=True, project="gcv1-505014", location=args.location)

    logger.info(
        f"Stage 2B (v3) starting: Sk{args.skandha} Ch{args.chapter} | {len(targets)} languages | "
        f"model={args.model} ({args.location}, thinking={args.thinking_level}, workers={args.workers})"
    )

    t0 = time.time()
    results = []
    failed = []
    total_cost = 0.0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(
                proofread_one_language,
                client,
                args.model,
                code,
                lang_map.get(code, code),
                args.skandha,
                args.chapter,
                sys_prompt,
                gate_map.get(code, {}),
                out_dir,
                args.thinking_level,
                args.max_output_tokens,
            ): code
            for code in targets
        }
        for fut in concurrent.futures.as_completed(futs):
            code = futs[fut]
            try:
                res = fut.result()
                results.append(res)
                total_cost += res["cost"]
            except Exception as e:
                logger.error(f"[{code}] FAILED: {e}")
                failed.append(code)

    triage_file = audit_dir / f"proofread_triage_sk{args.skandha}_{ch_str}.json"
    triage_payload = {
        "skandha": args.skandha,
        "chapter": args.chapter,
        "model": args.model,
        "total_cost": round(total_cost, 4),
        "failed": failed,
        "summary": {
            "PASS_CLEAN": sorted(r["lang_code"] for r in results if r["triage"] == "PASS_CLEAN"),
            "AUTO_APPLY": sorted(r["lang_code"] for r in results if r["triage"] == "AUTO_APPLY"),
            "MANUAL_REVIEW": sorted(r["lang_code"] for r in results if r["triage"] == "MANUAL_REVIEW"),
        },
        "languages": {r["lang_code"]: {"triage": r["triage"], "counts": r["counts"], "cost": r["cost"]} for r in results},
    }
    triage_file.write_text(json.dumps(triage_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary_md = audit_dir / f"proofread_summary_sk{args.skandha}_{ch_str}.md"
    write_markdown_summary(summary_md, args.skandha, args.chapter, args.model, results, total_cost)

    logger.info(
        f"Stage 2B complete in {time.time()-t0:.1f}s | "
        f"PASS_CLEAN={len(triage_payload['summary']['PASS_CLEAN'])} "
        f"AUTO_APPLY={len(triage_payload['summary']['AUTO_APPLY'])} "
        f"MANUAL_REVIEW={len(triage_payload['summary']['MANUAL_REVIEW'])} "
        f"FAILED={len(failed)} | total_cost=${total_cost:.4f}"
    )
    logger.info(f"Reports saved: {triage_file} & {summary_md}")

if __name__ == "__main__":
    main()
