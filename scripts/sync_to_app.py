# -*- coding: utf-8 -*-
"""
Syncs generated Bhagavatam HTML chapters to the Angular PWA public directory:
madhav-kalkiram-home/bm-qna-ui/public/bhagavatam/
"""

import shutil
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
DIST_DIR = PROJECT_ROOT / "dist_html"

APP_PUBLIC_DIR = PROJECT_ROOT.parent / "madhav-kalkiram-home" / "bm-qna-ui" / "public" / "bhagavatam"

def sync_dist_to_app():
    if not DIST_DIR.exists():
        print(f"[ERROR] dist_html does not exist at {DIST_DIR}")
        return

    APP_PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    
    html_files = list(DIST_DIR.rglob("*.html"))
    print(f"[INFO] Syncing {len(html_files)} HTML files to {APP_PUBLIC_DIR}...")
    
    for f in html_files:
        rel_path = f.relative_to(DIST_DIR)
        dest_file = APP_PUBLIC_DIR / rel_path
        dest_file.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dest_file)
        
    print(f"[SUCCESS] All files synced to {APP_PUBLIC_DIR} successfully!")

if __name__ == "__main__":
    sync_dist_to_app()
