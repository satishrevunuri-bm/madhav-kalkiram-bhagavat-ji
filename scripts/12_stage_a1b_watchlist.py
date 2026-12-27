#!/usr/bin/env python3
"""
Stage A1B — Zero-Token Deterministic Watchlist & Sanskrit-Context Scanner.

Scans finished Skandha EN (en_base.json) and TE (te_base.json) files against
high-confidence watchlists and Sanskrit/IAST ritual-context rules, writing
findings to dist_audit/sk<S>/stage_a1/a1b_watchlist.json.

Does NOT modify src/jsons/ or config/language_cards/.
"""

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JSONS_DIR = ROOT / "src" / "jsons"
AUDIT_DIR = ROOT / "dist_audit"

# Unambiguous Telugu terms that should always be flagged for Stage A1C review
TE_HARD_WATCHLIST = [
    ("వేదయజ్ఞ", "Unnatural EN->TE calque for Vedic sacrifice; prefer యజ్ఞం (or వైదిక యజ్ఞం when Vedas are stressed)."),
    ("ప్రేమోన్మాద", "Modern Telugu crime-news/stalker connotation; use ప్రేమపరవశం / దివ్యప్రేమ పారవశ్యం."),
    ("ఆమరణ నిరాహార దీక్ష", "Modern political hunger-strike jargon; use ప్రాయోపవేశం when Sanskrit has prāyopaviṣṭa."),
    ("నిరాహార దీక్ష", "Political protest jargon; verify against Sanskrit and prefer ఉపవాస వ్రతం or ప్రాయోపవేశం."),
]

# Sanskrit IAST patterns for ritual water-sipping (ācamana), Prāyopaveśa, sense/mind vṛttis, sātvata, -maya
IAST_ACAMANA_VERB = re.compile(r"(upaspṛś|upaspṛṣṭ|spṛṣṭvā)", re.IGNORECASE)
IAST_WATER = re.compile(r"(jala|apaḥ|āpaḥ|salila|vāri|ambu|toya|sarasvat)", re.IGNORECASE)
IAST_PRAYOPAVESHA = re.compile(r"prāyop", re.IGNORECASE)
IAST_MIND_SENSE_VRTTI = re.compile(r"(vṛtti|indriya|manas|manaḥ|citta|karaṇa)", re.IGNORECASE)
IAST_SATVATA = re.compile(r"sātvat", re.IGNORECASE)
IAST_MAYA = re.compile(r"may[īāeoaṁṃy]", re.IGNORECASE)
EN_BARE_PURUSHA = re.compile(r"(?<!Ādi )(?<!Virāṭ )(?<!Parama )(?<!Supreme )(?<!Primeval )(?<!Ancient )(?<!Original )\bPuruṣa\b")
TE_BARE_PURUSHA = re.compile(r"(?<!ఆది )(?<!ఆది)(?<!విరాట్ )(?<!విరాట్)(?<!పరమ )(?<!పరమ)(?<!పురాణ )(?<!పురాణ)(?<!యజ్ఞ )(?<!యజ్ఞ)(?<!దివ్య)(?<!దివ్య )(?<!సాధు)(?<!సాధు )(?<!మహా)(?<!మహా )పురుష(?:ుడు|ుని|ుడి| రూప|ులకు)")
TE_LEENAM = re.compile(r"లీనమ[యైా]|లీనం\s+చేశ|లీనం\s+అయ")


def scan_chapter(skandha: int, ch_dir: Path) -> list[dict]:
    ch_name = ch_dir.name
    en_path = ch_dir / "en_base.json"
    te_path = ch_dir / "te_base.json"
    if not en_path.exists() or not te_path.exists():
        return []

    en_data = json.loads(en_path.read_text(encoding="utf-8"))
    te_data = json.loads(te_path.read_text(encoding="utf-8"))
    tr = en_data.get("transliterate", {})
    en_t = en_data.get("translate", {})
    te_t = te_data.get("translate", {})

    findings: list[dict] = []

    for key, te_val in te_t.items():
        if not isinstance(te_val, str):
            continue
        en_val = en_t.get(key, "")
        verse_m = re.match(r"^v(\d+)_translation$", key)
        iast = tr.get(f"v{verse_m.group(1)}_iast", "") if verse_m else ""

        # 1. TE unambiguous watchlist terms
        for term, reason in TE_HARD_WATCHLIST:
            if term in te_val:
                findings.append({
                    "chapter": ch_name,
                    "lang": "te",
                    "key": key,
                    "rule": f"te_watchlist:{term}",
                    "snippet": te_val,
                    "iast": iast,
                    "reason": reason,
                })

        # 2. Sanskrit-aware ācamana check (upaspṛś / spṛṣṭvā + water)
        if iast and IAST_ACAMANA_VERB.search(iast) and IAST_WATER.search(iast):
            if "ఆచమన" not in te_val and ("స్పృశించ" in te_val or "తాకి" in te_val):
                findings.append({
                    "chapter": ch_name,
                    "lang": "te",
                    "key": key,
                    "rule": "sanskrit_acama_te",
                    "snippet": te_val,
                    "iast": iast,
                    "reason": "Sanskrit upaspṛśya/spṛṣṭvā + water denotes ritual ācamana, not mere touching.",
                })
            if isinstance(en_val, str) and "ācamana" not in en_val.lower() and "touch" in en_val.lower():
                findings.append({
                    "chapter": ch_name,
                    "lang": "en",
                    "key": key,
                    "rule": "sanskrit_acama_en",
                    "snippet": en_val,
                    "iast": iast,
                    "reason": "Sanskrit upaspṛśya/spṛṣṭvā + water denotes ritual ācamana, not mere touching.",
                })

        # 3. Sanskrit-aware Prāyopaveśa check
        if iast and IAST_PRAYOPAVESHA.search(iast):
            if isinstance(en_val, str) and "prāyopaveśa" not in en_val.lower():
                findings.append({
                    "chapter": ch_name,
                    "lang": "en",
                    "key": key,
                    "rule": "sanskrit_prayopavesha_en",
                    "snippet": en_val,
                    "iast": iast,
                    "reason": "Sanskrit prāyopaviṣṭa/prāyopaveśa is the śāstric vow; name Prāyopaveśa in EN to prevent political hunger-strike calques.",
                })
            if "ప్రాయోపవేశ" not in te_val:
                findings.append({
                    "chapter": ch_name,
                    "lang": "te",
                    "key": key,
                    "rule": "sanskrit_prayopavesha_te",
                    "snippet": te_val,
                    "iast": iast,
                    "reason": "Sanskrit prāyopaviṣṭa/prāyopaveśa should use ప్రాయోపవేశం in Telugu.",
                })

        # 4. Sanskrit-aware mind/sense vṛtti rendered as వ్యాపార (commerce) in Telugu
        if iast and "వ్యాపార" in te_val and IAST_MIND_SENSE_VRTTI.search(iast):
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "sanskrit_vrtti_vyapara_te",
                "snippet": te_val,
                "iast": iast,
                "reason": "Sense/mind vṛtti rendered as వ్యాపార (modern 'business/trade'); prefer వృత్తులు / చేష్టలు.",
            })

        # 5. Sanskrit sātvata misread as సత్వగుణ (sattva-guṇa) in Telugu
        if iast and IAST_SATVATA.search(iast) and ("సత్వగుణ" in te_val or "సత్త్వగుణ" in te_val):
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "sanskrit_satvata_sattvaguna_te",
                "snippet": te_val,
                "iast": iast,
                "reason": "Sanskrit sātvata (devotees/Yadus) rendered as సత్వగుణ (mode of goodness); verify meaning.",
            })

        # 6. Sanskrit -maya constituent compound rendered with naming apposition అనే in Telugu
        if iast and IAST_MAYA.search(iast) and " అనే " in te_val:
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "sanskrit_maya_ane_te",
                "snippet": te_val,
                "iast": iast,
                "reason": "Sanskrit -maya compound paired with TE naming apposition 'అనే'; check if 'రూపమైన' is needed.",
            })

        # 7. Impersonal Māyāvāda merging drift (లీనం / లీనమయ్యారు) in Telugu
        if TE_LEENAM.search(te_val):
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "te_impersonal_leenam",
                "snippet": te_val,
                "iast": iast,
                "reason": "Check లీనం/లీనమయ్యారు for impersonal merging drift vs. Vaiṣṇava absorption/attainment.",
            })

        # 8. Bare Puruṣa (EN & TE) for quick manual verification
        if isinstance(en_val, str) and EN_BARE_PURUSHA.search(en_val):
            findings.append({
                "chapter": ch_name,
                "lang": "en",
                "key": key,
                "rule": "bare_purusha_en",
                "snippet": en_val,
                "iast": iast,
                "reason": "Bare Puruṣa in EN; verify if Supreme Lord (Parama Puruṣa) or ordinary person.",
            })
        if TE_BARE_PURUSHA.search(te_val):
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "bare_purusha_te",
                "snippet": te_val,
                "iast": iast,
                "reason": "Bare పురుష in TE; verify if Supreme Lord (పరమ పురుష) or ordinary person.",
            })

        # 9. Self-talk verb: తనలో తాను ... అన్నారు -> అనుకున్నారు
        if "తనలో తాను" in te_val and "అన్నారు" in te_val:
            findings.append({
                "chapter": ch_name,
                "lang": "te",
                "key": key,
                "rule": "te_selftalk_annaru",
                "snippet": te_val,
                "iast": iast,
                "reason": "'తనలో తాను ... అన్నారు' (said aloud to himself); natural Telugu is 'అనుకున్నారు' (thought to himself).",
            })

    return findings


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage A1B zero-token watchlist scanner")
    parser.add_argument("--skandha", type=int, required=True, help="Skandha number (1-12)")
    parser.add_argument("--chapters", type=int, nargs="*", help="Optional chapter numbers (default: all)")
    args = parser.parse_args()

    sk_dir = JSONS_DIR / f"sk{args.skandha}"
    if not sk_dir.exists():
        raise SystemExit(f"Missing directory: {sk_dir}")

    ch_dirs = sorted(p for p in sk_dir.iterdir() if p.is_dir() and p.name.startswith("ch"))
    if args.chapters:
        wanted = {f"ch{c:02d}" for c in args.chapters}
        ch_dirs = [p for p in ch_dirs if p.name in wanted]

    all_findings: list[dict] = []
    for ch_dir in ch_dirs:
        all_findings.extend(scan_chapter(args.skandha, ch_dir))

    out_dir = AUDIT_DIR / f"sk{args.skandha}" / "stage_a1"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "a1b_watchlist.json"
    out_path.write_text(json.dumps(all_findings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Stage A1B Sk{args.skandha}: {len(all_findings)} findings -> {out_path}")
    for f in all_findings:
        print(f"  [{f['chapter']} {f['lang'].upper()} {f['key']}] {f['rule']}")


if __name__ == "__main__":
    main()
