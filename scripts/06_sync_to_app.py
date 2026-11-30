# -*- coding: utf-8 -*-
"""
06_sync_to_app.py
Syncs all rendered Bhagavatam chapter HTML files from dist_html/
into the Angular PWA (bm-qna-ui/public/bhagavatam/).

Usage:
  python scripts/06_sync_to_app.py
"""

import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
DIST_DIR = PROJECT_ROOT / "dist_html"

# Target Angular app directory
APP_DIR = PROJECT_ROOT.parent / "madhav-kalkiram-home" / "bm-qna-ui"
PUBLIC_BHAGAVATAM_DIR = APP_DIR / "public" / "bhagavatam"

def sync_html_files():
    if not DIST_DIR.exists():
        print(f"[ERROR] dist_html does not exist at: {DIST_DIR}")
        return

    extensions = ["*.html", "*.webp", "*.jpg", "*.png", "*.avif"]
    all_files = []
    for ext in extensions:
        all_files.extend(DIST_DIR.rglob(ext))

    if not all_files:
        print("[WARN] No files found in dist_html to sync.")
        return

    print(f"[INFO] Syncing {len(all_files)} files to {PUBLIC_BHAGAVATAM_DIR}...")
    PUBLIC_BHAGAVATAM_DIR.mkdir(parents=True, exist_ok=True)

    synced_count = 0
    for src_file in all_files:
        rel_path = src_file.relative_to(DIST_DIR)
        dest_file = PUBLIC_BHAGAVATAM_DIR / rel_path
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_file, dest_file)
        synced_count += 1

    print(f"[SUCCESS] {synced_count} files synced to {PUBLIC_BHAGAVATAM_DIR} successfully!")

if __name__ == "__main__":
    sync_html_files()
