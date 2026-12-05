---
name: bhagavatam-translation-pipeline
description: >-
  Runbook for updating the 130 Language Cards, propagating surgical fixes across
  Śrīmad Bhāgavatam chapter JSONs, running Stage 2A Quality Gates, rendering
  all 130 chapter HTMLs, and syncing to the Angular PWA on Windows. Activate
  when working on Bhāgavatam translations, language cards, quality gates,
  HTML rendering, or chapter propagation.
---

# Śrīmad Bhāgavatam 130-Language Pipeline Runbook

## 1. Windows Sandbox Execution Split

- **Network / Vertex AI scripts (`BypassSandbox: true`):** `00_build_language_cards.py` (when calling API), `02_generate_language_jsons.py`, `04_proofread_chapters.py`, and custom Vertex AI propagation scripts.
- **Local file/audit/render scripts (`BypassSandbox: false`):** `00_build_language_cards.py --audit-only` / `--audit-atomic`, `03_run_quality_gates.py`, `05_apply_proofread_fixes.py`, `06_render_chapter_html.py`, `07_sync_to_app.py`, and read-only Python inspections.

## 2. Additive Language Card Updates (Safe Upgrade)

Always back up `config/language_cards/` before modifying keys, update `config/language_cards/en.json` and `te.json` first, then run additive key generation (preserves curated keys untouched):

```powershell
python madhav-kalkiram-bhagavat-ji\scripts\00_build_language_cards.py --add-missing-keys --all-langs --thinking-level MEDIUM --workers 8
python madhav-kalkiram-bhagavat-ji\scripts\00_build_language_cards.py --audit-atomic --all-langs
```

Verify `130/130 CLEAN` before using new glossary keys in chapter propagation.

## 3. Surgical Multi-Language Chapter Propagation

1. **Back up the chapter folder** (`src/jsons/sk<S>/ch<CC>/` → `backups/sk<S>_ch<CC>_pre_prop/`) before batch edits.
2. **Edit pivots first:** Update `en_base.json` and curated `te_base.json` (plus any user-supplied language JSONs). Keep `"en"` and `"te"` in `SKIP_CODES`.
3. **Run targeted propagation** using `gemini-3.1-flash-lite` (`thinking_level="MEDIUM"`, `temperature=0.0`), instructing **no `" / "` slashes**, **no extra `(...)` glosses**, and **zero untranslated English**.
4. **Run Stage 2A Quality Gates** (`--langs` plural for targeted checks, `--all-langs` for full audit):
   ```powershell
   python madhav-kalkiram-bhagavat-ji\scripts\03_run_quality_gates.py --skandha <S> --chapter <C> --all-langs
   ```
5. **Post-propagation leak scan:** Inspect `dist_audit/sk<S>/ch<CC>/gate_audit_sk<S>_ch<CC>.json` and scan all edited fields for `" / "`, untranslated English fragments, leftover *Viśvarūpa*, or bare *āropa* (`आरोप` without `अध्य-`). Clean only offending fields, re-run `03_run_quality_gates.py --all-langs` (note: verify whether any remaining `fr` `'ignorance'` or `ko` `'알라'` flags are the known benign substring matches).

## 4. Render Chapter HTML & Sync PWA

Note CLI flag difference: `06_render_chapter_html.py` uses **`--lang`** (singular) or **`--all-langs`** (not `--langs`):

```powershell
python madhav-kalkiram-bhagavat-ji\scripts\06_render_chapter_html.py --skandha <S> --chapter <C> --all-langs
python madhav-kalkiram-bhagavat-ji\scripts\07_sync_to_app.py
```

When finishing a chapter whose next chapter now exists, re-render the previous chapter's HTML (`--chapter <C-1> --all-langs`) before `07_sync_to_app.py` so its `next_chapter_btn` link is active.
