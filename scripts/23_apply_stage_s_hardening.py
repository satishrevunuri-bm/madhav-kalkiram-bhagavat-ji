#!/usr/bin/env python3
"""
23_apply_stage_s_hardening.py — Zero-token validator & sparse-patch applier for Stage S2.

Validates every worker patch in dist_audit/sk<N>/stage_s/<wave>_out/*.json:
  - Protects colophon_translation (never modified)
  - Checks global_hard_bans (Unicode combining-mark-aware boundaries)
  - Enforces indian_pure_native purity (zero Latin letters, zero parentheses)
  - Enforces non-Latin global (IAST) anchor preservation
  - Rejects empty / severely truncated outputs

Dry-run by default; pass --apply to write patches to src/jsons/sk<N>/ and log
applied chapters in dist_audit/sk<N>/stage_s/apply_log.json.

Usage:
  python scripts/23_apply_stage_s_hardening.py --skandha 1 --wave wave1
  python scripts/23_apply_stage_s_hardening.py --skandha 1 --wave wave1 --apply
"""

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LATIN_RE = re.compile(r"[A-Za-z]")
PAREN_RE = re.compile(r"[()]")
IAST_ANCHOR_RE = re.compile(r"\([^)]*[A-Za-z\u0100-\u017F\u1E00-\u1EFF][^)]*\)")
FORMAT_BAN_RE = re.compile(r"(\*\*|__|##|\[verse|\bTODO\b)", re.IGNORECASE)


def has_hard_ban(text: str, bans: list[str]) -> str | None:
    if not bans or not text:
        return None
    low = text.lower()
    for b in bans:
        b = (b or "").strip()
        if not b:
            continue
        # Unicode-safe word boundary check (handles combining marks)
        pat = r"(?<![\w\u0900-\u0D7F\u0600-\u06FF])" + re.escape(b.lower()) + r"(?![\w\u0900-\u0D7F\u0600-\u06FF])"
        if re.search(pat, low):
            return b
    return None


def normalize_verse_key(k: str) -> str | None:
    if k in ("chapter_title", "chapter_intro"):
        return k
    if re.fullmatch(r"v\d+_translation", k):
        return k
    m = re.fullmatch(r"v(\d+)", k)
    if m:
        return f"v{m.group(1)}_translation"
    if re.fullmatch(r"\d+", k):
        return f"v{k}_translation"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skandha", type=int, required=True)
    parser.add_argument("--wave", default="wave1")
    parser.add_argument("--apply", action="store_true", help="Write validated patches to src/jsons/")
    args = parser.parse_args()

    sk = args.skandha
    s_dir = ROOT / "dist_audit" / f"sk{sk}" / "stage_s"
    in_dir = s_dir / f"{args.wave}_in"
    out_dir = s_dir / f"{args.wave}_out"
    manifest_path = in_dir / "_manifest.json"
    if not manifest_path.exists():
        raise SystemExit(f"Missing manifest: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    missing_files = []
    parse_errors = []
    validation_errors = []
    total_chapters_applied = 0
    total_fields_changed = 0
    apply_records = []

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for w in manifest["workers"]:
        wid = w["worker_id"]
        lang = w["lang"]
        out_path = ROOT / w["out_file"]
        if not out_path.exists():
            missing_files.append(wid)
            continue

        try:
            patch = json.loads(out_path.read_text(encoding="utf-8"))
        except Exception as e:
            parse_errors.append(f"{wid}: {e}")
            continue

        bundle = json.loads((ROOT / w["in_file"]).read_text(encoding="utf-8"))
        card = bundle.get("language_card", {})
        script_group = card.get("script_group", "")
        bans = card.get("global_hard_bans", []) or []

        ch_patches = patch.get("chapters", {})
        if not isinstance(ch_patches, dict):
            parse_errors.append(f"{wid}: missing 'chapters' dict")
            continue

        for ch in w["chapters"]:
            cp = ch_patches.get(ch)
            if not isinstance(cp, dict):
                continue

            json_path = ROOT / "src" / "jsons" / f"sk{sk}" / ch / f"{lang}_base.json"
            data = json.loads(json_path.read_text(encoding="utf-8"))
            tr = data.get("translate", {})

            # Collect flat edits from chapter_title, chapter_intro, and verses dict
            raw_edits = {}
            for top_k in ("chapter_title", "chapter_intro"):
                if isinstance(cp.get(top_k), str) and cp[top_k].strip():
                    raw_edits[top_k] = cp[top_k].strip()
            vdict = cp.get("verses", {})
            if isinstance(vdict, dict):
                for vk, val in vdict.items():
                    if vk == "colophon_translation":
                        continue
                    nk = normalize_verse_key(str(vk))
                    if nk and isinstance(val, str) and val.strip():
                        raw_edits[nk] = val.strip()

            valid_edits = {}
            for k, new_val in raw_edits.items():
                if k == "colophon_translation" or k not in tr:
                    continue
                old_val = tr.get(k, "")
                if new_val == old_val:
                    continue

                # Validate bans, script purity, formatting, and length
                if FORMAT_BAN_RE.search(new_val):
                    validation_errors.append(f"{wid} {ch}:{k} formatting ban")
                    continue
                hit = has_hard_ban(new_val, bans)
                if hit:
                    validation_errors.append(f"{wid} {ch}:{k} hard_ban '{hit}'")
                    continue
                if script_group == "indian_pure_native":
                    if LATIN_RE.search(new_val) or PAREN_RE.search(new_val):
                        validation_errors.append(f"{wid} {ch}:{k} Indian Latin/paren violation")
                        continue
                elif script_group == "non_indian_non_latin_iast":
                    old_anchors = IAST_ANCHOR_RE.findall(old_val)
                    if old_anchors and not IAST_ANCHOR_RE.search(new_val):
                        validation_errors.append(f"{wid} {ch}:{k} dropped (IAST) anchor")
                        continue
                if len(old_val) >= 40 and len(new_val) < max(15, int(len(old_val) * 0.25)):
                    validation_errors.append(f"{wid} {ch}:{k} suspicious truncation ({len(old_val)} -> {len(new_val)})")
                    continue

                valid_edits[k] = new_val

            if valid_edits:
                total_chapters_applied += 1
                total_fields_changed += len(valid_edits)
                if args.apply:
                    for k, val in valid_edits.items():
                        tr[k] = val
                    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                    apply_records.append({
                        "wave": args.wave,
                        "lang": lang,
                        "chapter": ch,
                        "verses_changed": len(valid_edits),
                        "applied_at": now_iso,
                    })

    print(f"=== Stage S2 Apply ({'APPLY' if args.apply else 'DRY-RUN'}) Sk{sk} [{args.wave}] ===")
    print(f"Workers expected : {len(manifest['workers'])}")
    print(f"Missing outputs  : {len(missing_files)} {missing_files[:10]}")
    print(f"Parse errors     : {len(parse_errors)} {parse_errors[:5]}")
    print(f"Rejected edits   : {len(validation_errors)}")
    for e in validation_errors[:15]:
        print(f"  - {e}")
    print(f"Chapters updated : {total_chapters_applied}")
    print(f"Fields updated   : {total_fields_changed}")

    if args.apply and apply_records:
        log_path = s_dir / "apply_log.json"
        existing = {"applied": []}
        if log_path.exists():
            try:
                existing = json.loads(log_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        existing.setdefault("applied", []).extend(apply_records)
        log_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Updated apply log: {log_path}")
        print(f"Next: python scripts/21_sync_metrics_ledger.py --skandha {sk}")
        print(f"Next: python scripts/03_run_quality_gates.py --skandha {sk} --all-chapters --all-langs --check-only")


if __name__ == "__main__":
    main()
