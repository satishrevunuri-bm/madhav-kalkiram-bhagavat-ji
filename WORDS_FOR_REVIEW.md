# Global Translation Glossary — Words for Review & Post-Rollout Sweep

A running watchlist of recurring Sanskrit/devotional terms and low-resource language nuances spotted during book-print reviews.

## How to Use This List
1. **Keep Sk4–Sk12 moving:** Append any recurring mistranslations or literal calques spotted during review here without pausing the active Skandha rollout.
2. **Preventive (for future Stage 2B Skandhas):** Add canonical per-language renderings to `config/language_cards/<lang>.json` (`preferred_terms`) before running Stage 2B on untranslated Skandhas.
3. **Unified Final Sweep (after all 12 Skandhas):** Run one deterministic/LLM-assisted 130-language glossary normalization pass across Sk1–Sk12 so every Skandha uses the exact same canonical rendering per language.

---

## Active Watchlist

| # | English / Concept | Sanskrit / IAST | Common Pitfall / Calque | Recommended Direction | Affected Scope | First Spotted | Status |
|---|---|---|---|---|---|---|---|
| 1 | **Divine pastimes / divine play** | लीला (`līlā`) | Literally translated as "games", "sports", or "children's play" (e.g., Amharic `መለኮታዊ ጨዋታዎች`, literal *games/play* in multiple non-Indian languages) | Define a dignified per-language canonical rendering (e.g., *divine deeds / sacred pastimes / transcendental līlā*) across all 91 non-Indian languages in `language_cards` | All 91 non-Indian langs (especially low-resource siblings) | Sk3 Ch03 (`am_base.json`: Title, Intro, v9, v21, v22) | Open |
| 2 | **Goddess of fortune / Śrī / Lakṣmī** | श्री (`Śrī`), लक्ष्मी (`Lakṣmī`), देवी (`Devī`) | Rendered with masculine "god" noun in gendered languages lacking feminine marking (e.g., Amharic masculine `አምላክ` instead of feminine `አምላኪት` / `እመቤት`) | Enforce feminine grammatical form for Goddess / Devī / Śrī in all gendered languages | Gendered non-Indian & low-resource langs (`am`, Semitic, Slavic, Romance, Bantu, etc.) | Sk3 Ch03 (`am_base.json`: v3, v20) | Open |
| 3 | **Sanskrit aspirates in non-aspirating scripts** | `bh`, `dh`, `gh`, `kh`, `ph`, `th` | Spelled as two syllables with an audible `h` break in scripts without aspirates (e.g., Amharic `ብሃጋቫን` *bə-ha-ga-van*, `ድሃርማ` *də-ha-r-ma* instead of smoother `ባጋቫን`, `ዳርማ`) | Decide per-script policy (phonetic smooth vs. strict IAST-faithful) and standardize across all 12 Skandhas | Non-Indic scripts without aspirates (`am`, `ar`, `he`, etc.) | Sk3 Ch03 (`am_base.json`) | Open |
| 4 | **UI / Structural label consistency** | श्लोक (`Śloka`), स्कन्ध (`Skandha`) | Mixed terms within the same file (e.g., Amharic `chapter_badge` uses `ሽሎካዎች` while `shloka_prefix` uses `ስንኝ`; `canto_title` uses `ካንቶ` while colophon uses `ስካንዳ`) | Audit and lock 100% consistent UI chrome labels (`canto_badge`, `canto_title`, `chapter_badge`, `shloka_prefix`, `verses_label`, `colophon_translation`) per language | All 130 languages (UI chrome keys) | Sk3 Ch03 (`am_base.json`) | Open |

---

## Template for Adding New Entries
```markdown
| N | **Term** | संस्कृत (`IAST`) | What went wrong / literal calque | Canonical direction | Affected langs | Sk<N> Ch<CC> (`<lang>`) | Open |
```
