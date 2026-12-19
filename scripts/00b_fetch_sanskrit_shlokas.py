#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
00b_fetch_sanskrit_shlokas.py
One-time fetcher that downloads the canonical GRETIL Bhagavatapurana e-text
(all 12 Skandhas, uniform verse-tagged IAST), parses Skandhas 7-12 (197 chapters),
and deterministically generates canonical Devanagari + IAST via indic_transliteration
into src/sanskrit_raw/sk<S>/ch<CC>_transliterate.json.

Usage:
  python scripts/00b_fetch_sanskrit_shlokas.py --skandhas 7 8 9 10 11 12
"""

import argparse
import json
import re
import ssl
import urllib.request
from collections import defaultdict
from pathlib import Path
from indic_transliteration import sanscript

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
OUT_ROOT = PROJECT_ROOT / "src" / "sanskrit_raw"
CACHE_FILE = OUT_ROOT / "gretil_bhagavatapurana.txt"

CANTO_CHAPTERS = {
    1: 19, 2: 10, 3: 33, 4: 31, 5: 26, 6: 19,
    7: 15, 8: 24, 9: 24, 10: 90, 11: 31, 12: 13,
}

USER_AGENT = "BhagavatamPipeline/1.0 (canonical-sanskrit-fetch)"

GRETIL_CANDIDATE_URLS = [
    "https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_bhAgavatapurANa.txt",
    "https://raw.githubusercontent.com/ambuda-org/gretil/main/1_sanskr/tei/sa_bhAgavatapurANa.xml",
    "https://gretil.sub.uni-goettingen.de/gretil/corpustei/sa_bhAgavatapurANa.xml",
]

# Also support per-skandha GRETIL URLs if unified file isn't at those paths
GRETIL_PER_SKANDHA_TEMPLATES = [
    "https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/plaintext/sa_bhAgavatapurANa-{sk:02d}.txt",
    "https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/3_purana/bhagp/bhp_{sk:02d}u.htm",
    "https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/3_purana/bhagp/bhagp{sk:02d}u.htm",
]


def fetch_url(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=45, context=ctx) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as e:
        if "CERTIFICATE_VERIFY_FAILED" in str(e) and "gretil.sub.uni-goettingen.de" in url:
            unverified = ssl._create_unverified_context()
            with urllib.request.urlopen(req, timeout=45, context=unverified) as resp:
                return resp.read().decode("utf-8", errors="replace")
        raise


def download_gretil_text(skandhas: list[int]) -> str:
    if CACHE_FILE.exists() and CACHE_FILE.stat().st_size > 100_000:
        print(f"[CACHE] Using {CACHE_FILE} ({CACHE_FILE.stat().st_size:,} bytes)")
        return CACHE_FILE.read_text(encoding="utf-8")

    # Try unified file first
    for url in GRETIL_CANDIDATE_URLS:
        if "bhp_07u.htm" in url:
            continue
        try:
            print(f"[TRY] {url}")
            txt = fetch_url(url)
            if len(txt) > 500_000 and ("BhP_" in txt or "bhagavat" in txt.lower() or "skandha" in txt.lower()):
                OUT_ROOT.mkdir(parents=True, exist_ok=True)
                CACHE_FILE.write_text(txt, encoding="utf-8")
                print(f"[OK] Downloaded unified GRETIL text ({len(txt):,} chars) -> {CACHE_FILE}")
                return txt
        except Exception as e:
            print(f"  [FAIL] {e}")

    # Try per-skandha files
    combined = []
    for sk in skandhas:
        got = False
        for tmpl in GRETIL_PER_SKANDHA_TEMPLATES:
            url = tmpl.format(sk=sk)
            try:
                print(f"[TRY] {url}")
                txt = fetch_url(url)
                if len(txt) > 20_000:
                    combined.append(txt)
                    print(f"  [OK] Sk{sk} ({len(txt):,} chars)")
                    got = True
                    break
            except Exception as e:
                print(f"  [FAIL] {e}")
        if not got:
            print(f"  [MISS] Could not fetch GRETIL file for Sk{sk}")

    full_txt = "\n".join(combined)
    if len(full_txt) > 50_000:
        OUT_ROOT.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(full_txt, encoding="utf-8")
    return full_txt


def iast_line_to_devanagari(line: str) -> str:
    # Normalize GRETIL spacing/symbols before transliterating
    s = line.strip()
    # GRETIL uses / for single danda and // for double danda
    s = s.replace("//", " ॥ ").replace("/", " । ")
    s = re.sub(r"\s+", " ", s).strip()
    dev = sanscript.transliterate(s, sanscript.IAST, sanscript.DEVANAGARI)
    dev = re.sub(r"\s+।", " ।", dev)
    dev = re.sub(r"\s+॥", " ॥", dev)
    return dev.strip()


def format_verse(iast_lines: list[str], verse_num: int) -> tuple[str, str]:
    clean_iast_lines = []
    dev_lines = []
    for idx, ln in enumerate(iast_lines):
        s = ln.strip()
        if not s:
            continue
        # Strip any trailing GRETIL ref or danda markers
        s_nodanda = re.sub(r"\s*(?://|/|।|॥)+\s*$", "", s).strip()
        is_speaker = bool(re.search(r"\b(?:uvāca|ūcuḥ)\s*$", s_nodanda, flags=re.I))
        # IAST line (lowercase, no mid-verse |)
        iast_clean = re.sub(r"\s+", " ", s_nodanda.replace("|", "").replace("/", "")).lower().strip()
        clean_iast_lines.append(iast_clean)
        # Devanagari line
        dev = sanscript.transliterate(iast_clean, sanscript.IAST, sanscript.DEVANAGARI)
        dev = dev.replace(" ऽ", "ऽ")
        if not is_speaker and idx < len(iast_lines) - 1:
            # Half-verse danda on non-speaker penultimate/mid lines if original had /
            if "/" in s or "।" in s:
                dev = f"{dev} ।"
        dev_lines.append(dev)

    if dev_lines:
        dev_lines[-1] = re.sub(r"\s*।\s*$", "", dev_lines[-1]).strip() + f" ॥ {verse_num} ॥"
    if clean_iast_lines:
        clean_iast_lines[-1] = f"{clean_iast_lines[-1]} ({verse_num})"
    return "\n".join(dev_lines), "\n".join(clean_iast_lines)


def parse_gretil(raw_text: str) -> dict[tuple[int, int], dict[int, list[str]]]:
    # Strip HTML tags if .htm
    txt = re.sub(r"<[^>]+>", "", raw_text)
    txt = txt.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    # Drop everything before "# Text"
    if "# Text" in txt:
        txt = txt.split("# Text", 1)[1]

    # Split glued "// bhp_SS.CC.VVV* //" blocks onto separate lines
    txt = re.sub(r"(//\s*bhp_\d+\.\d+\.\d+\*?\s*//)", r"\1\n", txt, flags=re.I)
    # Split glued speaker prefix "bhp_SS.CC.VVV/0 <speaker uvāca/ūcuḥ> <verse text>" onto 2 lines
    txt = re.sub(
        r"(bhp_\d+\.\d+\.\d+/0\s+[^\n]*?\b(?:uvāca|ūcuḥ))\s+(?=\S)",
        r"\1\n",
        txt,
        flags=re.I,
    )

    speaker_re = re.compile(r"^bhp_(\d+)\.(\d+)\.(\d+)/0\s+(.+)$", flags=re.I)
    verse_re = re.compile(r"//\s*bhp_(\d+)\.(\d+)\.(\d+)\*?\s*//", flags=re.I)

    chapters: dict[tuple[int, int], dict[int, list[str]]] = defaultdict(lambda: defaultdict(list))
    speakers: dict[tuple[int, int, int], str] = {}

    buf: list[str] = []
    for raw_ln in txt.splitlines():
        ln = raw_ln.strip()
        if not ln or ln.startswith("#") or ln.startswith("%"):
            continue
        sm = speaker_re.match(ln)
        if sm:
            sk, ch, v, spk = int(sm.group(1)), int(sm.group(2)), int(sm.group(3)), sm.group(4).strip()
            speakers[(sk, ch, v)] = spk
            buf = []
            continue
        vm = verse_re.search(ln)
        if vm:
            sk, ch, v = int(vm.group(1)), int(vm.group(2)), int(vm.group(3))
            before = ln[:vm.start()].strip()
            if before:
                # Handle GRETIL inline meter markers $, &, %
                if "&" in before or "$" in before or "%" in before:
                    # Deduplicate identical half-verses if GRETIL duplicated before &
                    parts = [p.strip() for p in before.split("&") if p.strip()]
                    dedup_parts = []
                    for p in parts:
                        if not dedup_parts or p != dedup_parts[-1]:
                            dedup_parts.append(p)
                    for idx, p in enumerate(dedup_parts):
                        p_clean = re.sub(r"\s*[$%]\s*", " ", p).strip()
                        if idx < len(dedup_parts) - 1:
                            p_clean += " /"
                        buf.append(p_clean)
                else:
                    buf.append(before)
            if (sk, ch, v) in speakers:
                chapters[(sk, ch)][v].append(speakers.pop((sk, ch, v)))
            if buf:
                chapters[(sk, ch)][v].extend(buf)
                buf = []
        else:
            buf.append(ln)

    return chapters


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skandhas", nargs="+", type=int, default=[7, 8, 9, 10, 11, 12])
    args = ap.parse_args()

    raw = download_gretil_text(args.skandhas)
    if not raw:
        print("[ERROR] Could not download GRETIL text from any candidate URL.")
        return

    parsed = parse_gretil(raw)
    print(f"\nParsed {len(parsed)} total chapters from GRETIL.")

    total_ok = 0
    total_warn = 0
    for sk in args.skandhas:
        n_ch = CANTO_CHAPTERS.get(sk, 0)
        sk_dir = OUT_ROOT / f"sk{sk}"
        sk_dir.mkdir(parents=True, exist_ok=True)
        print(f"\n=== Writing Skandha {sk} ({n_ch} chapters) ===")
        for ch in range(1, n_ch + 1):
            vmap = parsed.get((sk, ch), {})
            if not vmap:
                print(f"  [MISS] Sk{sk} Ch{ch:02d}: 0 verses")
                total_warn += 1
                continue
            tr: dict[str, str] = {}
            v_nums = sorted(vmap.keys())
            for v in v_nums:
                dev, iast = format_verse(vmap[v], v)
                tr[f"v{v}_sanskrit"] = dev
                tr[f"v{v}_iast"] = iast
            max_v = v_nums[-1]
            gaps = [i for i in range(1, max_v + 1) if i not in vmap]
            out_path = sk_dir / f"ch{ch:02d}_transliterate.json"
            payload = {
                "skandha_num": sk,
                "chapter_num": ch,
                "total_verses": len(v_nums),
                "max_verse_num": max_v,
                "missing_verse_nums": gaps,
                "source": "GRETIL sa_bhAgavatapurANa",
                "transliterate": tr,
            }
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            status = "OK" if not gaps else f"WARN(gaps={gaps})"
            if gaps:
                total_warn += 1
            else:
                total_ok += 1
            print(f"  [{status}] Sk{sk} Ch{ch:02d}: {len(v_nums)} verses (max={max_v})")

    print(f"\nDone! Clean chapters: {total_ok} | Warnings/Missing: {total_warn} | Output: {OUT_ROOT}")


if __name__ == "__main__":
    main()
