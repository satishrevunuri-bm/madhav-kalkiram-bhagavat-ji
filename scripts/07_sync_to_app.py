# -*- coding: utf-8 -*-
"""
07_sync_to_app.py
Syncs rendered Bhagavatam Canto HTML bundles, manifest, and assets from dist_html/
into the Angular PWA (bm-qna-ui/public/bhagavatam/), removing stale legacy chapter HTMLs.

Usage:
  python scripts/07_sync_to_app.py
"""

import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
DIST_DIR = PROJECT_ROOT / "dist_html"

APP_DIR = PROJECT_ROOT.parent / "madhav-kalkiram-home" / "bm-qna-ui"
PUBLIC_BHAGAVATAM_DIR = APP_DIR / "public" / "bhagavatam"


def sync_html_files():
    if not DIST_DIR.exists():
        print(f"[ERROR] dist_html does not exist at: {DIST_DIR}")
        return

    extensions = ["*.html", "*.json", "*.webp", "*.jpg", "*.png", "*.avif"]
    all_files = []
    for ext in extensions:
        all_files.extend(DIST_DIR.rglob(ext))

    if not all_files:
        print("[WARN] No files found in dist_html to sync.")
        return

    # Clean stale legacy chXX folders in target public/bhagavatam/ so Cloudflare file count stays minimal
    if PUBLIC_BHAGAVATAM_DIR.exists():
        for stale_ch_dir in PUBLIC_BHAGAVATAM_DIR.glob("sk*/ch*"):
            if stale_ch_dir.is_dir():
                shutil.rmtree(stale_ch_dir, ignore_errors=True)
                print(f"[CLEANED] Removed legacy directory: {stale_ch_dir}")

    print(f"[INFO] Scanning {len(all_files)} files for incremental sync to {PUBLIC_BHAGAVATAM_DIR}...")
    PUBLIC_BHAGAVATAM_DIR.mkdir(parents=True, exist_ok=True)

    synced_count = 0
    skipped_count = 0
    for src_file in all_files:
        rel_path = src_file.relative_to(DIST_DIR)
        dest_file = PUBLIC_BHAGAVATAM_DIR / rel_path
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        if (
            dest_file.exists()
            and dest_file.stat().st_size == src_file.stat().st_size
            and dest_file.read_bytes() == src_file.read_bytes()
        ):
            skipped_count += 1
            continue
        shutil.copy2(src_file, dest_file)
        synced_count += 1

    print(f"[SUCCESS] Synced {synced_count} updated files ({skipped_count} unchanged skipped) to {PUBLIC_BHAGAVATAM_DIR}!")


if __name__ == "__main__":
    sync_html_files()
