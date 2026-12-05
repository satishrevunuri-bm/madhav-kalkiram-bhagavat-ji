# -*- coding: utf-8 -*-
"""
10_meaning_audit.py — Zero-Cost Python Meaning & Bleed Audit Engine

Combines free Google round-trip back-translation (`deep_translator`) with local `numpy`
and linguistic detectors to surface severe false friends, polarity/meaning inversions,
transliterated English loanwords, and dominant-language bleed (e.g., Hindi in Braj/Haryanvi)
across all low-resource and high-watch languages at $0 API cost.

Usage:
  python scripts/10_meaning_audit.py --chapter 3 --tier low_resource
  python scripts/10_meaning_audit.py --chapter 3 --langs ar,yi,am,ny,ceb,tr,bgc
  python scripts/10_meaning_audit.py --chapter 2 --langs yi --no-cache
"""

import argparse
import concurrent.futures
import json
import re
import socket
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from difflib import SequenceMatcher
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from deep_translator import GoogleTranslator

socket.setdefaulttimeout(15)
_GT_LOCK = threading.Lock()
_LAST_GT_CALL = 0.0

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
CONFIG_DIR = PROJECT_ROOT / "config"
JSONS_ROOT = PROJECT_ROOT / "src" / "jsons"
DIST_AUDIT_DIR = PROJECT_ROOT / "dist_audit"

# Verified Google Translate aliases for codes differing from config/languages.json
GOOGLE_CODE_MAP = {
    "he": "iw",
    "zh": "zh-CN",
    "fil": "tl",
    "jv": "jw",
    "ku-Latn": "ku",
}
NO_GOOGLE_CODES = {
    "awa", "bgc", "bo", "bra", "brx", "gbm", "hne", "kfy", "kok",
    "ks", "ks-deva", "mag", "mni", "mwr", "new", "raj", "sat", "sd-deva", "tcy",
}

# Curated low-resource + high-watch languages out of the 130 catalog
LOW_RESOURCE_LANGS = [
    # Regional Indian & Himalayan
    "as", "awa", "bgc", "bho", "bo", "bra", "brx", "doi", "gbm", "hne",
    "kfy", "kok", "ks", "ks-deva", "lus", "mag", "mai", "mni", "mwr", "new",
    "raj", "sa", "sat", "sd", "sd-deva", "tcy",
    # African
    "am", "ha", "ig", "mg", "ny", "sn", "so", "st", "sw", "xh", "yo", "zu",
    # Central Asian, Caucasian & RTL / non-Latin
    "be", "ckb", "hy", "ka", "kk", "ku-Latn", "ky", "lo", "mk", "mn", "my",
    "ps", "tg", "uz", "yi",
    # Austronesian, Pacific & Creole
    "ceb", "haw", "hmn", "ht", "jv", "mi", "ms", "sm", "su", "tl",
    # Small European, Celtic & Classical
    "co", "cy", "eo", "eu", "fy", "ga", "gd", "gl", "is", "la", "lb", "mt",
    # Critical watch medium/high-resource (false-friend / Ch3 MANUAL_REVIEW)
    "ar", "fa", "tr", "ur", "zh",
]

CONTACT_BLEED_ANCHORS = {
    "hi": {"awa", "bgc", "bho", "bra", "doi", "gbm", "hne", "kfy", "mag", "mai", "mwr", "new", "raj", "ks-deva", "sd-deva"},
    "kn": {"tcy"},
    "bn": {"mni"},
    "ru": {"be", "kk", "ky", "tg"},
}

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "by", "for", "from",
    "had", "has", "have", "he", "her", "his", "in", "into", "is", "it", "its",
    "of", "on", "or", "our", "she", "that", "the", "their", "them", "then",
    "there", "these", "they", "this", "those", "to", "was", "were", "when",
    "where", "which", "who", "will", "with", "within", "all", "very", "even",
    "thus", "such", "own", "only", "also", "just", "one", "two", "four",
}

# False-friend words in English back-translation that should not appear unless present in source EN
FALSE_FRIEND_TRAPS = {
    "invoice", "financial", "accountant", "receipt", "billing", "tax", "salary", "rent",
    "broom", "swept", "sweep", "sweeping", "blanket", "blankets", "quilt",
    "opinion", "opinions", "purchase order", "power of attorney", "social gathering",
    "elementary", "shirt", "trousers", "clothing", "clothes", "garment", "garments",
    "tourist", "traveler", "passenger", "police", "hospital", "office", "ticket",
    "sport", "sports", "game", "games", "beer", "wine", "church", "mosque",
    "pastor", "bishop", "priest", "imam", "bible", "quran", "koran", "islam",
    "christian", "jesus", "allah", "captain", "professor", "president",
}

ANTONYM_PAIRS = [
    ({"humble", "modest", "meek", "humility"}, {"arrogant", "immodest", "haughty", "boastful", "proud"}),
    ({"pure", "purity", "sinless"}, {"impure", "sinful", "dirty"}),
    ({"truth", "true", "real"}, {"false", "lie", "unreal"}),
    ({"liberated", "liberation", "free"}, {"imprisoned", "enslaved"}),
    ({"bless", "blessed", "auspicious"}, {"curse", "cursed", "inauspicious"}),
]

NEGATION_WORDS = {"not", "no", "never", "neither", "nor", "without", "unable", "cannot", "can't", "don't", "didn't", "won't"}

# Transliterated English loanword stems to watch for phonetically in non-Latin scripts (vowel-aware)
PHONETIC_EN_LOAN_TARGETS = {
    "lord": "lord",
    "view": "vyu",
    "realms": "relm",
    "attached": "atach",
    "attachment": "atachm",
    "devote": "devot",
    "subtle": "sabtl",
    "accounts": "akaunt",
    "extract": "ekstrakt",
    "reverend": "reverend",
    "sensual": "sensu",
    "social": "soshal",
    "preside": "prezaid",
    "sovereign": "soveren",
    "latent": "latent",
    "manifold": "manifld",
    "culminate": "kulminat",
    "potency": "potens",
    "attractions": "atraksh",
    "perfection": "perfek",
    "primordial": "primord",
}

ARABIC_SKELETON = {
    "ا": "a", "أ": "a", "إ": "i", "آ": "a", "ى": "a", "و": "o", "ي": "i", "ئ": "y", "ؤ": "w", "ة": "t", "ه": "h",
    "ب": "b", "پ": "p", "ت": "t", "ث": "th", "ج": "j", "چ": "ch", "ح": "h", "خ": "kh",
    "د": "d", "ذ": "dh", "ر": "r", "ز": "z", "ژ": "zh", "س": "s", "ش": "sh",
    "ص": "s", "ض": "zh", "ط": "t", "ظ": "z", "ع": "a", "غ": "gh", "ف": "f", "ڤ": "v",
    "ق": "q", "ك": "k", "ک": "k", "گ": "g", "ل": "l", "م": "m", "ن": "n", "ـ": "",
}

HEBREW_SKELETON = {
    "א": "a", "ע": "a", "י": "i", "ו": "o", "ב": "v", "ג": "g", "ד": "d", "ה": "h",
    "ז": "z", "ח": "kh", "ט": "t", "כ": "k", "ך": "k", "ל": "l", "מ": "m", "ם": "m",
    "נ": "n", "ן": "n", "ס": "s", "פ": "f", "ף": "f", "צ": "ts", "ץ": "ts",
    "ק": "k", "ר": "r", "ש": "sh", "ת": "t",
}

CYRILLIC_SKELETON = {
    "а": "a", "е": "e", "ё": "yo", "и": "i", "й": "y", "о": "o", "у": "u", "ы": "i", "э": "e", "ю": "yu", "я": "ya",
    "б": "b", "в": "v", "г": "g", "ґ": "g", "д": "d", "ж": "zh", "з": "z", "к": "k", "л": "l", "м": "m",
    "н": "n", "п": "p", "р": "r", "с": "s", "т": "t", "ф": "f", "х": "h", "ц": "ts", "ч": "ch",
    "ш": "sh", "щ": "sh", "ь": "", "ъ": "",
}


def google_lang_code(lang_code: str) -> Optional[str]:
    if lang_code in NO_GOOGLE_CODES:
        return None
    return GOOGLE_CODE_MAP.get(lang_code, lang_code)


def tokenize_en(text: str) -> List[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())


def content_words_en(text: str) -> set:
    return {w for w in tokenize_en(text) if len(w) >= 3 and w not in STOPWORDS}


def strip_diacritics_latin(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c)).lower()


def char_ngram_cosine(a: str, b: str, n: int = 3) -> float:
    a_clean = re.sub(r"\s+", " ", a.strip().lower())
    b_clean = re.sub(r"\s+", " ", b.strip().lower())
    if len(a_clean) < n or len(b_clean) < n:
        return 0.0
    va: Dict[str, int] = {}
    vb: Dict[str, int] = {}
    for i in range(len(a_clean) - n + 1):
        g = a_clean[i : i + n]
        va[g] = va.get(g, 0) + 1
    for i in range(len(b_clean) - n + 1):
        g = b_clean[i : i + n]
        vb[g] = vb.get(g, 0) + 1
    vocab = set(va) | set(vb)
    vec_a = np.array([va.get(k, 0) for k in vocab], dtype=np.float32)
    vec_b = np.array([vb.get(k, 0) for k in vocab], dtype=np.float32)
    denom = float(np.linalg.norm(vec_a) * np.linalg.norm(vec_b))
    return float(np.dot(vec_a, vec_b) / denom) if denom > 0 else 0.0


def non_latin_consonant_skeletons(text: str) -> List[Tuple[str, str]]:
    """Returns [(original_token, approx_consonant_skeleton)] for non-Latin tokens."""
    out = []
    # Strip Hebrew/Arabic vowel marks first
    cleaned = "".join(c for c in text if unicodedata.category(c) != "Mn")
    for tok in re.findall(r"[^\s\d.,;:!?\"'()\[\]{}<>/\\|—–-]+", cleaned):
        if any("ARABIC" in unicodedata.name(c, "") for c in tok):
            skel = "".join(ARABIC_SKELETON.get(c, "") for c in tok)
        elif any("HEBREW" in unicodedata.name(c, "") for c in tok):
            skel = "".join(HEBREW_SKELETON.get(c, "") for c in tok)
        elif any("CYRILLIC" in unicodedata.name(c, "") for c in tok.lower()):
            skel = "".join(CYRILLIC_SKELETON.get(c.lower(), "") for c in tok)
        else:
            continue
        if len(skel) >= 3:
            out.append((tok, skel))
    return out


def _translate_gtx_or_deep(gt_code: str, text: str) -> str:
    """Rate-limited Google Translate call (<= 2 req/s globally) using gtx endpoint with deep_translator fallback."""
    global _LAST_GT_CALL
    with _GT_LOCK:
        elapsed = time.time() - _LAST_GT_CALL
        if elapsed < 0.6:
            time.sleep(0.6 - elapsed)
        _LAST_GT_CALL = time.time()

    url = (
        "https://translate.googleapis.com/translate_a/single?client=gtx"
        f"&sl={urllib.parse.quote(gt_code)}&tl=en&dt=t"
    )
    data = urllib.parse.urlencode({"q": text}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            parsed = json.loads(resp.read().decode("utf-8"))
            if isinstance(parsed, list) and parsed and isinstance(parsed[0], list):
                return "".join(seg[0] for seg in parsed[0] if seg and seg[0])
    except urllib.error.HTTPError as e:
        if e.code == 429:
            time.sleep(3.0)
        raise RuntimeError(f"GTX HTTP {e.code}") from e
    except Exception as e:
        if "getaddrinfo failed" in str(e) or "NameResolutionError" in str(e):
            raise ConnectionError(f"Offline/DNS blocked: {e}") from e
    return (GoogleTranslator(source=gt_code, target="en").translate(text) or "").strip()


def batch_back_translate(gt_code: str, texts: Dict[str, str], cache_file: Path, use_cache: bool = True) -> Tuple[Dict[str, str], Optional[str]]:
    """Back-translates target texts -> English via rate-limited batching (<= 2 req/s globally)."""
    if use_cache and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if all(k in cached for k in texts):
                return cached, None
        except Exception:
            pass

    keys = list(texts.keys())
    results: Dict[str, str] = {}
    sep = "\n888000888\n"
    batch_size = 12

    for i in range(0, len(keys), batch_size):
        chunk_keys = keys[i : i + batch_size]
        chunk_vals = [texts[k].replace("\n", " ").strip() for k in chunk_keys]
        payload = sep.join(chunk_vals)
        chunk_ok = False

        if len(payload) < 4200:
            for attempt in range(2):
                try:
                    translated = _translate_gtx_or_deep(gt_code, payload)
                    parts = [p.strip() for p in re.split(r"\s*888000888\s*", translated)]
                    if len(parts) == len(chunk_keys):
                        for k, p in zip(chunk_keys, parts):
                            results[k] = p
                        chunk_ok = True
                        break
                    break
                except Exception:
                    time.sleep(1.5 * (attempt + 1))

        if not chunk_ok:
            for k, val in zip(chunk_keys, chunk_vals):
                if not val:
                    results[k] = ""
                    continue
                for attempt in range(3):
                    try:
                        results[k] = _translate_gtx_or_deep(gt_code, val)
                        break
                    except ConnectionError as e:
                        return results, str(e)
                    except Exception as e:
                        if "HTTP 429" in str(e):
                            return results, str(e)
                        if attempt == 2:
                            return results, f"GoogleTranslator error on {k}: {e}"
                        time.sleep(2.0 * (attempt + 1))

    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    return results, None


def audit_language(
    skandha: int,
    chapter: int,
    lang_code: str,
    lang_name: str,
    en_tr: Dict[str, str],
    ref_caches: Dict[str, Dict[str, str]],
    use_cache: bool = True,
) -> dict:
    ch_str = f"ch{chapter:02d}"
    tgt_path = JSONS_ROOT / f"sk{skandha}" / ch_str / f"{lang_code}_base.json"
    if not tgt_path.exists():
        return {"lang": lang_code, "name": lang_name, "error": "missing file", "score": 0, "flags": []}

    tgt_tr = json.loads(tgt_path.read_text(encoding="utf-8")).get("translate", {})
    audit_keys = [
        k for k in en_tr
        if isinstance(en_tr.get(k), str) and isinstance(tgt_tr.get(k), str)
        and (k.endswith("_translation") or k in ("chapter_intro", "chapter_title", "colophon_translation"))
    ]

    flags = []
    gt_code = google_lang_code(lang_code)
    back_en: Dict[str, str] = {}
    bt_error = None

    if gt_code and not getattr(audit_language, "local_only", False):
        cache_path = DIST_AUDIT_DIR / f"sk{skandha}" / ch_str / "backtrans" / f"{lang_code}.json"
        back_en, bt_error = batch_back_translate(gt_code, {k: tgt_tr[k] for k in audit_keys}, cache_path, use_cache=use_cache)

    cosines = []
    for k in audit_keys:
        en_text = en_tr[k]
        tgt_text = tgt_tr[k]

        # A. Local phonetic English loanword check
        en_low = strip_diacritics_latin(en_text)
        for tok, skel in non_latin_consonant_skeletons(tgt_text):
            for loan_word, loan_skel in PHONETIC_EN_LOAN_TARGETS.items():
                if loan_skel in skel and len(loan_skel) >= 5:
                    flags.append({"key": k, "severity": "MEDIUM", "type": "phonetic_en_loan", "detail": f"Token '{tok}' phonetically contains English '{loan_word}'"})
                    break
                if skel == loan_skel or (len(skel) >= 6 and SequenceMatcher(None, skel, loan_skel).ratio() >= 0.88):
                    flags.append({"key": k, "severity": "MEDIUM", "type": "phonetic_en_loan", "detail": f"Token '{tok}' looks like English '{loan_word}'"})
                    break

        # B. Local contact-language bleed check (e.g., Haryanvi/Braj identical to Standard Hindi)
        for anchor_lang, watch_set in CONTACT_BLEED_ANCHORS.items():
            if lang_code in watch_set and anchor_lang in ref_caches:
                anchor_txt = ref_caches[anchor_lang].get(k, "")
                if anchor_txt and k.endswith("_translation"):
                    sim = char_ngram_cosine(tgt_text, anchor_txt, n=3)
                    if sim >= 0.82:
                        flags.append({"key": k, "severity": "HIGH", "type": "contact_lang_bleed", "detail": f"3-gram cosine {sim:.2f} vs '{anchor_lang}' (possible fallback to dominant language)"})

        # C. Back-translation semantic & false-friend diff
        if k in back_en and back_en[k]:
            bt_text = back_en[k]
            bt_low = bt_text.lower()
            en_tokens = set(tokenize_en(en_text))
            bt_tokens = set(tokenize_en(bt_text))

            # 1) False friend trap words introduced in back-translation
            for trap in FALSE_FRIEND_TRAPS:
                if trap in ("clothes", "clothing", "garment", "garments") and "garments" in en_tokens:
                    continue
                if " " in trap:
                    hit = trap in bt_low and trap not in en_low
                else:
                    hit = trap in bt_tokens and trap not in en_tokens
                if hit:
                    flags.append({"key": k, "severity": "HIGH", "type": "false_friend_trap", "detail": f"Back-translation produced '{trap}' (not in EN): {bt_text[:120]}"})

            # 2) Antonym reversal & negated-prefix polarity checks
            for set_a, set_b in ANTONYM_PAIRS:
                if (en_tokens & set_a and bt_tokens & set_b and not (en_tokens & set_b)) or (en_tokens & set_b and bt_tokens & set_a and not (en_tokens & set_a)):
                    flags.append({"key": k, "severity": "CRITICAL", "type": "meaning_reversal", "detail": f"Antonym flip detected EN({en_tokens & (set_a|set_b)}) -> BT({bt_tokens & (set_a|set_b)})"})
            if "unborn" in en_tokens and "born" in bt_tokens and not re.search(r"\b(not|never|no|unborn|without)\b.{0,12}\bborn\b", bt_low):
                flags.append({"key": k, "severity": "CRITICAL", "type": "meaning_reversal", "detail": f"'unborn' reversed to 'born' without negation: {bt_text[:120]}"})
            if "untouched" in en_tokens and "touched" in bt_tokens and not re.search(r"\b(not|never|un|untouched|without)\b.{0,12}\btouched\b", bt_low):
                flags.append({"key": k, "severity": "CRITICAL", "type": "meaning_reversal", "detail": f"'untouched' reversed to 'touched' without negation: {bt_text[:120]}"})

            # 3) Negation count delta on verse translations
            if k.endswith("_translation"):
                en_neg = sum(1 for w in tokenize_en(en_text) if w in NEGATION_WORDS) + len(re.findall(r"\b(unborn|untouched|innumerable|infinite|endless|unlimited|unbroken|unmanifest|uninterrupted|without|lack|lacking)\b", en_low))
                bt_neg = sum(1 for w in tokenize_en(bt_text) if w in NEGATION_WORDS) + len(re.findall(r"\b(unborn|untouched|innumerable|infinite|endless|unlimited|unbroken|unmanifest|uninterrupted|without|lack|lacking)\b", bt_low))
                if abs(en_neg - bt_neg) >= 2:
                    sim_cos = char_ngram_cosine(en_text, bt_text, n=3)
                    if sim_cos < 0.70:
                        flags.append({"key": k, "severity": "HIGH", "type": "polarity_delta", "detail": f"Negation shift EN({en_neg}) vs BT({bt_neg}), cos={sim_cos:.2f}: {bt_text[:110]}"})

            # 4) Low cosine similarity
            if k.endswith("_translation"):
                cos3 = char_ngram_cosine(en_text, bt_text, n=3)
                cosines.append(cos3)
                en_kw = content_words_en(en_text)
                bt_kw = content_words_en(bt_text)
                kw_recall = (len(en_kw & bt_kw) / len(en_kw)) if en_kw else 1.0
                if cos3 < 0.48 and kw_recall < 0.25:
                    flags.append({"key": k, "severity": "HIGH", "type": "low_semantic_match", "detail": f"cos={cos3:.2f}, kw_recall={kw_recall:.2f} | BT: {bt_text[:110]}"})

    avg_cos = round(float(np.mean(cosines)), 3) if cosines else None
    sev_weight = {"CRITICAL": 25, "HIGH": 10, "MEDIUM": 4}
    penalty = sum(sev_weight.get(f["severity"], 3) for f in flags)
    risk_score = penalty

    return {
        "lang": lang_code,
        "name": lang_name,
        "gt_supported": bool(gt_code),
        "bt_error": bt_error,
        "avg_bt_cosine": avg_cos,
        "risk_score": risk_score,
        "flag_count": len(flags),
        "flags": flags,
    }


def main():
    parser = argparse.ArgumentParser(description="Zero-cost Meaning & Bleed Audit (deep_translator + numpy)")
    parser.add_argument("--skandha", type=int, default=1)
    parser.add_argument("--chapter", type=int, default=3)
    parser.add_argument("--tier", choices=["low_resource", "all"], default="low_resource")
    parser.add_argument("--langs", type=str, default="", help="Comma-separated override list")
    parser.add_argument("--workers", type=int, default=4, help="Parallel threads (keep 3-5 to avoid Google 429)")
    parser.add_argument("--no-cache", action="store_true", help="Ignore cached back-translations")
    parser.add_argument("--local-only", action="store_true", help="Skip Google Translate; run instant local bleed + phonetic checks only")
    args = parser.parse_args()
    audit_language.local_only = args.local_only

    langs_map = json.loads((CONFIG_DIR / "languages.json").read_text(encoding="utf-8"))
    if args.langs:
        target_langs = [x.strip() for x in args.langs.split(",") if x.strip()]
    elif args.tier == "all":
        target_langs = [k for k in langs_map if k != "en"]
    else:
        target_langs = [k for k in LOW_RESOURCE_LANGS if k in langs_map]

    ch_str = f"ch{args.chapter:02d}"
    en_tr = json.loads((JSONS_ROOT / f"sk{args.skandha}" / ch_str / "en_base.json").read_text(encoding="utf-8"))["translate"]

    # Preload anchor languages for contact-bleed detection
    ref_caches: Dict[str, Dict[str, str]] = {}
    for anchor in CONTACT_BLEED_ANCHORS:
        p = JSONS_ROOT / f"sk{args.skandha}" / ch_str / f"{anchor}_base.json"
        if p.exists():
            ref_caches[anchor] = json.loads(p.read_text(encoding="utf-8")).get("translate", {})

    print(f"[INFO] Running $0 Meaning Audit on Sk{args.skandha} Ch{args.chapter} across {len(target_langs)} languages (workers={args.workers})...", flush=True)
    t0 = time.time()
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {
            ex.submit(
                audit_language,
                args.skandha,
                args.chapter,
                code,
                langs_map.get(code, code),
                en_tr,
                ref_caches,
                not args.no_cache,
            ): code
            for code in target_langs
        }
        for i, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            res = fut.result()
            results.append(res)
            if i % 10 == 0 or res["risk_score"] >= 15 or res.get("bt_error"):
                print(f"  [{i}/{len(target_langs)}] {res['lang']:8} ({res['name']}) -> risk={res['risk_score']}, flags={res['flag_count']}, avg_cos={res['avg_bt_cosine']}" + (f" [BT_ERR: {res['bt_error']}]" if res.get("bt_error") else ""), flush=True)

    results.sort(key=lambda r: (-r["risk_score"], r["avg_bt_cosine"] if r["avg_bt_cosine"] is not None else 1.0, r["lang"]))

    out_dir = DIST_AUDIT_DIR / f"sk{args.skandha}" / ch_str
    out_dir.mkdir(parents=True, exist_ok=True)
    json_out = out_dir / f"meaning_audit_sk{args.skandha}_{ch_str}.json"
    md_out = out_dir / f"meaning_audit_sk{args.skandha}_{ch_str}.md"

    json_out.write_text(json.dumps({"skandha": args.skandha, "chapter": args.chapter, "results": results}, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        f"# Meaning & Bleed Audit — Skandha {args.skandha}, Chapter {args.chapter}",
        f"*Scanned {len(results)} languages in {time.time() - t0:.1f}s at $0 API cost.*\n",
        "| Lang | Language | Google BT | Avg Cosine | Risk Score | Flags | Top Issue |",
        "| --- | --- | --- | --- | ---: | ---: | --- |",
    ]
    for r in results:
        top = r["flags"][0]["type"] + ": " + r["flags"][0]["key"] if r["flags"] else "clean"
        cos_s = f"{r['avg_bt_cosine']:.3f}" if r["avg_bt_cosine"] is not None else "local-only"
        lines.append(f"| `{r['lang']}` | {r['name']} | {'Yes' if r['gt_supported'] else 'No'} | {cos_s} | {r['risk_score']} | {r['flag_count']} | {top} |")

    lines.append("\n## Detailed Findings (Risk > 0)\n")
    for r in results:
        if not r["flags"]:
            continue
        lines.append(f"### `{r['lang']}` — {r['name']} (Risk: {r['risk_score']}, Avg Cos: {r['avg_bt_cosine']})")
        for f in r["flags"][:20]:
            lines.append(f"- **[{f['severity']}] `{f['key']}` ({f['type']}):** {f['detail']}")
        if len(r["flags"]) > 20:
            lines.append(f"- *...and {len(r['flags']) - 20} more flags in JSON.*")
        lines.append("")

    md_out.write_text("\n".join(lines), encoding="utf-8")

    print("\n" + "=" * 72)
    print(f"AUDIT COMPLETE in {time.time() - t0:.1f}s -> Top 20 Riskiest Languages:")
    print("=" * 72)
    for r in results[:20]:
        print(f"  {r['lang']:8} {r['name']:28} risk={r['risk_score']:3} flags={r['flag_count']:2} cos={r['avg_bt_cosine']}")
    print(f"\n[SAVED] {md_out}")
    print(f"[SAVED] {json_out}")


if __name__ == "__main__":
    main()
