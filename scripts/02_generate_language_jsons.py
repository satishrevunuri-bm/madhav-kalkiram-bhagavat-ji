# -*- coding: utf-8 -*-
"""
02_generate_language_jsons.py — Stage 1 of Śrīmad Bhāgavata Mahāpurāṇa Pipeline v3
High-Fidelity Native-Preacher Translation Engine using Gemini 3.1 Flash Lite (Vertex AI global).

Pipeline v3 Innovations:
1. Permanent Master Language Cards (`config/language_cards/{lang}.json`):
   - Loads each language's vetted register & grammar rules, 42-concept sacred glossary with
     concept-scoped `[avoid: ...]` traps, colophon template, and `global_hard_bans`.
2. Gemini 3.1 Flash Lite (`location="global"`, `thinking_level="HIGH"`, `max_output_tokens=28000`):
   - Single-shot synonym-free chapter translation (splits into 2 balanced batches if >45 verses).
   - Implicit Vertex AI prefix caching via static English chapter JSON inside `system_instruction`.
3. Strict Zero-Omission Completeness Rule:
   - Prevents verse compression or summarization across all 130 languages.
4. Deterministic Sanskrit Transliteration (Zero LLM Tokens):
   - Builds `transliterate` (`v{n}_sanskrit`, `v{n}_devanagari`, `v{n}_iast`) 100% locally via
     `indic_transliteration`.
5. Clean UI Cache Management:
   - Reuses static UI labels across chapters (>1) while refreshing cleanly on Chapter 1 `--force`.

Usage:
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 1 --langs te,bgc,ckb,ja,es --force
  python scripts/02_generate_language_jsons.py --skandha 1 --chapter 1 --all-langs --workers 8 --force
"""

import os
import sys
import re
import json
import time
import math
import logging
import argparse
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate
except ImportError:
    sanscript = None
    transliterate = None

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(threadName)s: %(message)s')
logger = logging.getLogger(__name__)

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
CARDS_DIR = CONFIG_DIR / "language_cards"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(SCRIPT_DIR / "gcp_vertexai_key.json")

DEFAULT_MODEL = "gemini-3.1-flash-lite"
DEFAULT_LOCATION = "global"

# Pricing per 1M tokens for gemini-3.1-flash-lite (Standard online)
PRICE_IN_PER_1M = 0.25
PRICE_OUT_PER_1M = 1.50

INDIC_SCHEME_MAP = {
    "te": sanscript.TELUGU if sanscript else "telugu",
    "ta": sanscript.TAMIL if sanscript else "tamil",
    "kn": sanscript.KANNADA if sanscript else "kannada",
    "ml": sanscript.MALAYALAM if sanscript else "malayalam",
    "bn": sanscript.BENGALI if sanscript else "bengali",
    "as": sanscript.BENGALI if sanscript else "bengali",
    "mni": sanscript.BENGALI if sanscript else "bengali",
    "or": sanscript.ORIYA if sanscript else "oriya",
    "gu": sanscript.GUJARATI if sanscript else "gujarati",
    "pa": sanscript.GURMUKHI if sanscript else "gurmukhi",
    "tcy": sanscript.KANNADA if sanscript else "kannada",
}

DEVANAGARI_LANG_CODES = {
    "hi", "sa", "mr", "ne", "bho", "awa", "bra", "mai", "mag",
    "hne", "bgc", "mwr", "raj", "kfy", "gbm", "doi", "kok",
    "ks-deva", "sd-deva", "new", "brx"
}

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

STATIC_UI_KEYS = [
    "view_mode_label", "mode_all_btn", "mode_shloka_btn", "mode_meaning_btn",
    "verses_label", "shloka_prefix", "synonyms_label", "translation_label",
    "prev_chapter_btn", "next_chapter_btn", "contents_btn", "back_to_top_btn"
]

def load_languages_map() -> dict:
    with open(CONFIG_DIR / "languages.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return {x["code"]: x.get("name", x["code"]) for x in data}
    return data

def load_language_card(lang_code: str) -> dict:
    card_path = CARDS_DIR / f"{lang_code}.json"
    if not card_path.exists():
        raise FileNotFoundError(f"Permanent Language Card missing: {card_path}")
    return json.loads(card_path.read_text(encoding="utf-8"))

def get_cached_ui_translations(skandha: int, chapter: int, lang_code: str, fresh_ui: bool = False) -> dict:
    """Reuses static UI labels across chapters (>1) unless fresh_ui is requested."""
    if fresh_ui or chapter == 1:
        return {}
    ui_cache = {}
    keys_to_fetch = list(STATIC_UI_KEYS) + ["canto_badge", "canto_title"]

    ch1_file = JSONS_ROOT / f"sk{skandha}" / "ch01" / f"{lang_code}_base.json"
    if ch1_file.exists():
        try:
            ch1_tr = json.loads(ch1_file.read_text(encoding="utf-8")).get("translate", {})
            for k in keys_to_fetch:
                if ch1_tr.get(k):
                    ui_cache[k] = ch1_tr[k]
        except Exception as e:
            logger.debug(f"[{lang_code}] Error reading ch01 UI cache: {e}")

    if len(ui_cache) < len(keys_to_fetch):
        cache_file = CONFIG_DIR / "ui_cache" / f"{lang_code}.json"
        if cache_file.exists():
            try:
                cached = json.loads(cache_file.read_text(encoding="utf-8"))
                for k in keys_to_fetch:
                    if k not in ui_cache and cached.get(k):
                        ui_cache[k] = cached[k]
            except Exception as e:
                logger.debug(f"[{lang_code}] Error reading disk UI cache: {e}")
    return ui_cache

def persist_ui_translations(lang_code: str, translated_dict: dict):
    cache_dir = CONFIG_DIR / "ui_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / f"{lang_code}.json"
    to_save = {k: translated_dict[k] for k in STATIC_UI_KEYS + ["canto_badge", "canto_title"] if translated_dict.get(k)}
    if not to_save:
        return
    try:
        existing = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
        existing.update(to_save)
        cache_file.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        logger.debug(f"[{lang_code}] Failed to persist UI cache: {e}")

def build_deterministic_transliterate_block(en_data: dict, lang_code: str, total_verses: int) -> dict:
    """Constructs `transliterate` 100% deterministically in local Python (zero LLM tokens)."""
    en_tl = en_data.get("transliterate", {})
    tl_block = {}
    for i in range(1, total_verses + 1):
        devanagari_verse = en_tl.get(f"v{i}_sanskrit") or en_tl.get(f"v{i}_devanagari", "")
        iast_verse = en_tl.get(f"v{i}_iast", "")

        if lang_code in INDIC_SCHEME_MAP and sanscript is not None:
            scheme = INDIC_SCHEME_MAP[lang_code]
            tl_block[f"v{i}_sanskrit"] = transliterate(devanagari_verse, sanscript.DEVANAGARI, scheme)
            tl_block[f"v{i}_devanagari"] = devanagari_verse
            if lang_code not in INDIAN_SUBCONTINENTAL_CODES:
                tl_block[f"v{i}_iast"] = iast_verse
        elif lang_code in DEVANAGARI_LANG_CODES:
            tl_block[f"v{i}_sanskrit"] = devanagari_verse
            if lang_code not in INDIAN_SUBCONTINENTAL_CODES:
                tl_block[f"v{i}_iast"] = iast_verse
        else:
            tl_block[f"v{i}_sanskrit"] = devanagari_verse
            tl_block[f"v{i}_iast"] = iast_verse
    return tl_block

def build_static_system_prompt(skandha: int, chapter: int, en_data: dict, static_payload: dict) -> str:
    """
    Lean, non-redundant system prompt (invariant across all 129 languages for prefix caching).
    Language-specific grammar, honorifics, tense/voice, and sacred vocabulary live exclusively
    in each language's Permanent Master Language Card in the user prompt.
    """
    en_tr = en_data.get("translate", {})
    canto_title = en_tr.get("canto_title", f"Canto {skandha}")
    chapter_title = en_tr.get("chapter_title", f"Chapter {chapter}")

    return (
        "You are a revered Śrīmad Bhāgavata Mahāpurāṇa preacher (Pravacana-kāra / Kathā-vācaka) "
        "in Sanskrit, English, and the target language specified at the bottom of the prompt. "
        f"You know Skanda {skandha}, Canto {skandha}, Chapter {chapter} in English, Sanskrit and target language.\n"
        "Your sacred duty is to translate EVERY key in the chapter JSON (headings, chapter overview, UI labels, "
        "every verse, and colophon) into majestic, natural, flowing, devotionally elevated classical prose in the target language.\n\n"
        "OPERATIONAL LAWS:\n"
        "1. STRICT ZERO-OMISSION: Render EVERY clause, epithet, metaphor, philosophical nuance, speaker address, "
        "and detail present in each English verse. NEVER summarize, shorten, drop clauses, or condense long verses.\n"
        "2. LANGUAGE CARD LAW: Strictly follow the Target Language Card provided in the user prompt—obey all "
        "`register_and_grammar_rules`, use the preferred terms from `core_sacred_glossary`, "
        "and NEVER emit any word from `global_hard_bans`.\n"
        f"3. COLOPHON: Render `colophon_translation` using the card's `Colophon closing formula` with exact "
        f"Canto {skandha} and Chapter {chapter} numbers (no extra subtitle).\n"
        "4. NUMERALS & CLEANLINESS: Use Western digits (0-9) for verse/chapter/canto numbers. "
        "ZERO Markdown (`**`, `*`, `` ` ``), ZERO HTML tags, ZERO empty `()`, and ZERO translator notes.\n"
        "5. OUTPUT: Return ONLY a single valid JSON object with the exact requested keys.\n\n"
        "### SOURCE ENGLISH CHAPTER JSON TO TRANSLATE:\n"
        + json.dumps(static_payload, ensure_ascii=False, separators=(",", ":"))
    )

def build_user_prompt(lang_code: str, lang_name: str, card: dict, extra_ui_payload: dict) -> str:
    sgroup = card.get("script_group", "latin_iast")
    if sgroup == "indian_pure_native":
        script_directive = (
            "100% pure native script ONLY: emit ZERO Latin/English letters and ZERO parenthetical `(IAST)` glosses anywhere."
        )
    elif sgroup == "non_indian_non_latin_iast":
        script_directive = (
            "Render Sanskrit divine and scriptural names in the target script with Roman `(IAST)` in parentheses on "
            "FIRST mention ONLY in the chapter (subsequent mentions use target script only). Put ONLY Sanskrit IAST "
            "terms inside parentheses—NEVER put English words/phrases like `(Vedic)` or `(Threefold miseries)` and NEVER add Romaji/Pinyin to native words."
        )
    else:
        script_directive = (
            "Preserve proper IAST diacritics on Sanskrit divine names and scriptural terms with native case inflections/prepositions "
            "and ZERO redundant parenthetical glosses."
        )

    raw_glossary = card.get("core_sacred_glossary", {})
    glossary_to_send = {
        k: re.sub(r"\s*\[avoid:[^\]]*\]", "", str(v)).strip()
        for k, v in raw_glossary.items()
        if str(v).strip()
    }

    card_compact = {
        "register_and_grammar_rules": card["register_and_grammar_rules"],
        "core_sacred_glossary": glossary_to_send,
        "global_hard_bans": card["global_hard_bans"],
    }

    extra_block = ""
    if extra_ui_payload:
        extra_block = (
            "\nADDITIONAL UI KEYS TO INCLUDE IN THE SAME JSON OBJECT:\n"
            + json.dumps(extra_ui_payload, ensure_ascii=False, separators=(",", ":"))
            + "\n"
        )

    return (
        f"TARGET LANGUAGE: {lang_name} (code: '{lang_code}')\n"
        f"PERSONA: Deliver this chapter as a revered native {lang_name} Śrīmad Bhāgavata Kathā-vācaka.\n"
        f"SCRIPT RULE: {script_directive}\n\n"
        "TARGET LANGUAGE CARD:\n"
        + json.dumps(card_compact, ensure_ascii=False, separators=(",", ":"))
        + f"\n{extra_block}\n"
        f"Translate EVERY key in SOURCE ENGLISH CHAPTER JSON TO TRANSLATE (including chapter_badge, chapter_title, "
        f"chapter_overview_label, chapter_intro, every v*_translation, colophon_translation, and all ADDITIONAL UI KEYS) "
        f"into {lang_name}. Leave ZERO keys in English. Return ONLY valid JSON with exact matching keys."
    )

def call_translate_llm(
    client,
    model_id: str,
    system_prompt: str,
    user_prompt: str,
    label: str,
    thinking_level: str = "HIGH",
    max_output_tokens: int = 65536,
) -> tuple[dict, float]:
    t0 = time.time()
    for attempt in range(1, 6):
        # On retry after a deterministic cutoff/JSON failure, switch to MEDIUM thinking + slight temp jitter
        cur_thinking = thinking_level.upper() if attempt == 1 else ("MEDIUM" if thinking_level.upper() == "HIGH" else thinking_level.upper())
        cur_temp = 0.0 if attempt == 1 else 0.15
        tcfg = types.ThinkingConfig(thinking_level=cur_thinking) if cur_thinking and cur_thinking != "NONE" else None

        cfg = types.GenerateContentConfig(
            system_instruction=system_prompt,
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
            cache_pct = (cached_tok / in_tok * 100.0) if in_tok > 0 else 0.0

            if not resp.text:
                raise ValueError(f"Empty resp.text (finish={fin_reason}, out={out_tok}, thk={thk_tok})")
            raw = resp.text.strip()
            if raw.startswith("```"):
                raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.S).strip()
            try:
                data = json.loads(raw)
            except Exception as je:
                raise ValueError(f"{je} (finish={fin_reason}, out={out_tok}, thk={thk_tok}, think={cur_thinking})")
            logger.info(
                f"{label} OK in {time.time()-t0:4.1f}s | think={cur_thinking} in={in_tok} (cache={cache_pct:.0f}%) "
                f"out={out_tok} thk={thk_tok} | ${cost:.4f}"
            )
            return data, cost
        except Exception as e:
            wait_s = min(20, 3 * attempt)
            logger.warning(f"{label} Attempt {attempt}/5 failed: {e} (retrying in {wait_s}s)")
            time.sleep(wait_s)
    raise RuntimeError(f"{label} failed after 5 attempts")

def generate_language_chapter(
    client,
    model_id: str,
    lang_code: str,
    lang_name: str,
    skandha: int,
    chapter: int,
    en_data: dict,
    force: bool = False,
    fresh_ui: bool = False,
    thinking_level: str = "HIGH",
    max_output_tokens: int = 28000,
) -> dict:
    ch_str = f"ch{chapter:02d}"
    out_dir = JSONS_ROOT / f"sk{skandha}" / ch_str
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{lang_code}_base.json"

    if out_file.exists() and not force:
        logger.info(f"[{lang_code}] Already exists ({out_file.name}); skipping (use --force).")
        return {"lang_code": lang_code, "status": "SKIPPED", "cost": 0.0}

    card = load_language_card(lang_code)
    en_meta = en_data.get("meta", {})
    en_tr = en_data.get("translate", {})
    total_verses = int(en_meta.get("total_verses", 0)) or sum(1 for k in en_tr if re.match(r"^v\d+_translation$", k))

    tl_block = build_deterministic_transliterate_block(en_data, lang_code, total_verses)
    ui_cache = get_cached_ui_translations(skandha, chapter, lang_code, fresh_ui=fresh_ui)

    # Synonym-free single-shot for <=45 verses; 2 balanced batches for very long chapters (>45 verses)
    single_batch = total_verses <= 45
    mid_verse = total_verses if single_batch else math.ceil(total_verses / 2)

    header_keys = [
        "canto_badge", "chapter_badge", "canto_title", "chapter_title",
        "chapter_overview_label", "chapter_intro", "view_mode_label",
        "mode_all_btn", "mode_shloka_btn", "mode_meaning_btn",
        "verses_label", "shloka_prefix", "synonyms_label", "translation_label",
        "prev_chapter_btn", "next_chapter_btn", "contents_btn", "back_to_top_btn"
    ]
    ui_key_set = set(STATIC_UI_KEYS + ["canto_badge", "canto_title"])

    part1_keys = [k for k in header_keys if k in en_tr and k not in ui_cache]
    for i in range(1, mid_verse + 1):
        if f"v{i}_translation" in en_tr:
            part1_keys.append(f"v{i}_translation")
    if single_batch and "colophon_translation" in en_tr:
        part1_keys.append("colophon_translation")

    part1_static = {k: en_tr[k] for k in part1_keys if k not in ui_key_set}
    part1_ui = {k: en_tr[k] for k in part1_keys if k in ui_key_set}

    total_cost = 0.0
    sys_p1 = build_static_system_prompt(skandha, chapter, en_data, part1_static)
    usr_p1 = build_user_prompt(lang_code, lang_name, card, part1_ui)
    tr_p1, c1 = call_translate_llm(
        client, model_id, sys_p1, usr_p1,
        label=f"[{lang_code:8s} Sk{skandha}Ch{chapter} P1]",
        thinking_level=thinking_level,
        max_output_tokens=max_output_tokens,
    )
    total_cost += c1

    tr_p2 = {}
    if not single_batch:
        part2_keys = [f"v{i}_translation" for i in range(mid_verse + 1, total_verses + 1) if f"v{i}_translation" in en_tr]
        if "colophon_translation" in en_tr:
            part2_keys.append("colophon_translation")
        part2_static = {k: en_tr[k] for k in part2_keys}
        sys_p2 = build_static_system_prompt(skandha, chapter, en_data, part2_static)
        usr_p2 = build_user_prompt(lang_code, lang_name, card, {})
        tr_p2, c2 = call_translate_llm(
            client, model_id, sys_p2, usr_p2,
            label=f"[{lang_code:8s} Sk{skandha}Ch{chapter} P2]",
            thinking_level=thinking_level,
            max_output_tokens=max_output_tokens,
        )
        total_cost += c2

    final_tr = dict(ui_cache)
    final_tr.update(tr_p1)
    if tr_p2:
        final_tr.update(tr_p2)

    # Strip any accidental synonym keys and copy canonical Sanskrit colophon verbatim
    final_tr = {k: v for k, v in final_tr.items() if not k.endswith("_synonyms")}
    if "colophon_sanskrit" in en_tr:
        final_tr["colophon_sanskrit"] = en_tr["colophon_sanskrit"]

    # Validate required verse keys present
    missing_v = [f"v{i}_translation" for i in range(1, total_verses + 1) if not final_tr.get(f"v{i}_translation")]
    if missing_v:
        raise RuntimeError(f"[{lang_code}] Missing translated verse keys: {missing_v}")

    if chapter == 1 or fresh_ui:
        persist_ui_translations(lang_code, final_tr)

    final_data = {
        "meta": dict(en_meta),
        "translate": final_tr,
        "transliterate": tl_block,
    }
    out_file.write_text(json.dumps(final_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"lang_code": lang_code, "status": "GENERATED", "cost": total_cost}

def main():
    parser = argparse.ArgumentParser(description="Stage 1 (Pipeline v3): Generate high-fidelity chapter JSONs using Language Cards.")
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--chapter", type=int, default=1)
    parser.add_argument("--lang", type=str, default="", help="Single language code")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated language codes")
    parser.add_argument("--all-langs", action="store_true", help="Translate all 129 non-English languages")
    parser.add_argument("--force", action="store_true", help="Overwrite existing JSON files")
    parser.add_argument("--fresh-ui", action="store_true", help="Force re-translation of static UI labels")
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--location", type=str, default=DEFAULT_LOCATION)
    parser.add_argument("--thinking-level", type=str, default="MEDIUM")
    parser.add_argument("--max-output-tokens", type=int, default=65536)
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    en_file = JSONS_ROOT / f"sk{args.skandha}" / ch_str / "en_base.json"
    if not en_file.exists():
        raise FileNotFoundError(f"English base not found: {en_file}")
    en_data = json.loads(en_file.read_text(encoding="utf-8"))

    lang_map = load_languages_map()
    if args.all_langs:
        targets = [c for c in lang_map.keys() if c != "en"]
    elif args.langs:
        targets = [x.strip() for x in args.langs.split(",") if x.strip() and x.strip() != "en"]
    elif args.lang:
        targets = [args.lang.strip()]
    else:
        raise ValueError("Specify --lang, --langs, or --all-langs")

    client = genai.Client(vertexai=True, project="gcv1-505014", location=args.location)
    logger.info(
        f"Stage 1 (v3) starting: Sk{args.skandha} Ch{args.chapter} | {len(targets)} languages | "
        f"model={args.model} ({args.location}, thinking={args.thinking_level}, workers={args.workers})"
    )

    t_start = time.time()
    total_cost = 0.0
    generated = 0
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(
                generate_language_chapter,
                client,
                args.model,
                code,
                lang_map.get(code, code),
                args.skandha,
                args.chapter,
                en_data,
                args.force,
                args.fresh_ui,
                args.thinking_level,
                args.max_output_tokens,
            ): code
            for code in targets
        }
        for fut in concurrent.futures.as_completed(futs):
            code = futs[fut]
            try:
                res = fut.result()
                total_cost += res["cost"]
                if res["status"] == "GENERATED":
                    generated += 1
            except Exception as e:
                logger.error(f"[{code}] FAILED: {e}")
                failed.append(code)

    logger.info(
        f"Stage 1 complete in {time.time()-t_start:.1f}s | generated={generated}/{len(targets)} | "
        f"failed={len(failed)} {failed} | total_cost=${total_cost:.4f}"
    )

if __name__ == "__main__":
    main()
