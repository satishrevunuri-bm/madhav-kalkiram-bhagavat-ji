# Śrīmad Bhāgavatam Translation & Localization Rules

These invariants apply to all Skandhas, chapters, Language Cards (`config/language_cards/*.json`), English/Telugu base files, and cross-language propagation patches in `madhav-kalkiram-bhagavat-ji/`.

---

## 1. Dharmic & Philosophical Terminology Invariants

- **Reserve *Viśvarūpa* strictly for the Lord's Universal Form:** Never use *Viśvarūpa* (`విశ్వరూపము` / `विश्वरूप`) for the physical universe (*Viśva* / external visible universe) or the primeval/Supreme *Puruṣa*. Prefer `"this vast external universe"` / `"visible universe"` / `"primeval Puruṣa form"` in the English pivot so Sanskrit-rooted languages do not emit *Viśvarūpa*.
- **Causal Waters (`Kāraṇa-jala`):** Translate cosmic causal waters as `"causal waters of creation"` (or natural *Kāraṇa-jala* / *Pralaya-jala*), avoiding awkward literal *"world-waters"* (*Viśva-jala*).
- **Superimposition (`Adhyāropa`, Card Key #52):** For illusion/false appearance placed upon the Supreme or *Ātmā*, enforce philosophical *Adhyāropa* (`अध्यारोप` / `అధ్యారోపణ`)—never courtroom accusation/blaming words (`आरोप` / `ಆರೋಪ` / `ആരോപിക്കപ്പെട്ട`).
- **Divine Opulence (`Aiśvarya`, Card Key #51):** Render the Lord's *ṣaḍ-aiśvarya* as *Divine opulence / splendor / majesty*, never ordinary monetary *"wealth / money"*. **Never** add `"wealth"` to `global_hard_bans` (keep `Aiśvarya` concept-scoped).
- **Incarnation Agency (SOV Grammar Safety):** When Bhagavān assumes an incarnation (e.g., Emperor Pṛthu), write `"assumed the form of [Name]"` in English—never phrasing that reverses in SOV languages into *"accepted [Name]"* as a separate person.
- **Deluge Preservation:** For Matsya preserving Manu on deluge waters, prefer *"safely protected amid the vast deluge waters"*, not *"ferried across to another shore"*.
- **Sages & Enumerations:** Clarify bare `"Kumāras"` as `"the four Sanakādi Kumāra sages"`. Keep plural sage/Manu enumerations consistent (e.g., Telugu *Maharṣulu*, *Manuvulu*, not mixed *Maharṣulandaru*).

---

## 2. English-Pivot Generation & Audit Principles

- **Follow Authentic Context (Śrīdhara Svāmī, Gītā Press, BBT):** Match the Sanskrit speaker–listener mood and devotional *rasa*. Routine didactic imperatives from a guru or narrator (`śṛṇu / nibodha`) read naturally as `"Hear attentively..."`, whereas genuine compassion or entreaty may naturally use `"please..."`. Preserve subtle devotional *rasa* nuances (such as *dṛḍha-māna* → `"composure and loving pride"`, not arrogant `"fixed pride"`).
- **Natural Deity & Non-Supreme Vocatives (`-deva / -devī`):** Reserve `Bhagavān` for the Supreme Lord. When Sanskrit addresses a deity or personified principle (e.g., Dharma, Indra, Agni, Vāyu, Kāla, Mṛtyu, Lakṣmī), prefer natural gender-appropriate forms (`Dharmadeva`, `Indradeva`, `Agnideva`, `Lakṣmīdevī`) — do **not** tack on extra reverential adjectives like `"worshipful"` unless the Sanskrit itself carries one in that context (and keep male deities clearly masculine in phrasing). For sages addressed as `bhagavan`, use context-appropriate natural vocatives (e.g., `"O sage"`, `"O Nārada"`, `"O revered sage"` when reverential in context).
- **130-Language Pivot Clarity:** Prefer universally clear Dharmic/natural English over Western mythological names (`Kāmadeva`, not `Cupid`), ambiguous raw homographs (`Indian kino trees`, not `āsana trees`), or literal calques that can mislead downstream translators.
- **English-Pivot Propagation Principle:** Whenever a doctrinal or semantic issue stems from `en_base.json` and propagates across languages, fix `en_base.json` first and run a targeted surgical propagation across all 129 other languages (including `te`) rather than hot-patching one language only.

---

## 3. Telugu (`te_base.json`) Parity & House Style

- Telugu follows the same **EN-Pivot Parity + Native-Ear** pipeline as the other 128 languages (free-hand natural devotional Telugu — **no** forced archaic Grānthika `-ఎను` verb chains).
- **4 Lean Telugu Principles** (synced with `config/proofreading_language_notes.json`):
  1. Respectful honorifics (`ఆయన / వారు / -ఆరు`) for the Lord, sages, devas, and noble kings — avoid casual `-ఆడు`.
  2. Natural gender-matched `-దేవుడు / -దేవా` for male deities (`ధర్మదేవుడు`, `ఇంద్రదేవా`, `మృత్యుదేవుడు`, `అగ్నిదేవుడు`) and `-దేవి / -దేవీ` for goddesses — avoid feminine `-దేవత` for male devas.
  3. Match speaker–listener mood for imperatives (`శ్రద్ధతో వినండి / ఆలకించండి` for routine narrator/guru instruction; reserve `దయచేసి` for genuine entreaty).
  4. Reserve `భగవాన్` for the Supreme Lord; for non-Supreme deities use natural `<Name>దేవా` / `<Name>దేవీ` (without adding extra `పూజ్యులైన` unless the Sanskrit context calls for it).
- **No bracketed explanatory glosses**, **no em-dashes (`—`)**, and **no hyphens** inside Indian-script Sanskrit compounds in Telugu prose.

---

## 4. Universal Hygiene, Non-Condensing & Swarm Guardrails

- **Universal Non-Condensing / Surgical Preservation:** Never condense, summarize, or compress verses into telegraphic headlines. Keep complete devotional verb clauses and closing cadences intact. Sentence-level `>=35%` shrink in Stage 2B is flagged for manual audit review (applied, not omitted).
- **Zero Slash-Separated Glossary Leaks (`" / "`):** When passing Language Card entries (such as `"A / B"`), choose **one** grammatically inflected native phrase and **never** leave `" / "` in prose.
- **Zero Unprompted Parenthetical Glosses (`Gate 3b`):** When `en_base.json` has zero parentheses `()` in a field, **never** insert inline parentheticals (only keep first-mention `(IAST)` anchors in `non_indian_non_latin_iast` scripts when matching card rules).
- **Clean Format & Ban Safety:** ZERO em-dashes (`—`), ZERO asterisks (`*`), ZERO ellipses (`...`), ZERO `global_hard_bans` (such as `"Lord"`), ZERO English reference leaks (`Gate 2`), and ZERO Latin `[A-Za-z]` letters in Indian-script prose.
- **Protected Scripts & Infra:** Use exact Vertex AI model `gemini-3.1-flash-lite` (not `gemini-3.1-flash-lite-preview`) on project `gcv1-505014`, location `global`. When touching `mni`, keep pure Manipuri numerals (`কুন-নিগী` for 22, `মরি` for four—not Hindi `চার`) and `হী` for boat.
- **Swarm Operational Guardrails:**
  - Hard-stop launching new waves at **5% remaining weekly quota** (reserve buffer before ~3% 429 throttling).
  - Always `kill` finished workers immediately; keep concurrency at **16–24 active workers** on fresh quota (drop to **4–8** if any 429 occurs).
  - **10-Chapter Checkpoint Rule (Stage 2B):** Pause every **10 chapters** (once all active workers finish and are `kill`ed), run `04b_apply_blind_native_ear.py` + `03_run_quality_gates.py`, make a **local `git commit`**, and wait for `/compact` before resuming. Use **1 fresh chat window per Skandha**.

---

## 5. Golden EN Creation (`Stage 1A → 1B → 1C`)

1. **Stage 1A — Golden EN Generation (`claude-opus-5-5-medium`, `1` ch/worker — Option B Canonical Sanskrit Merge):**
   - **Coordinator Runbook (4 Steps):**
     1. **Ensure & Pre-Audit Raw Sanskrit:** Confirm `src/sanskrit_raw/sk<S>/ch<CC>_transliterate.json` exists (if not, run `python scripts/00b_fetch_sanskrit_shlokas.py --skandhas <S>`). Before launching Claude, run a zero-token Python pre-audit on `src/sanskrit_raw/sk<S>/` for `missing_verse_nums`, `bhp_` prefix leaks, consecutive duplicate verses, and Devanagari↔IAST sync (`indic_transliteration`).
     2. **Launch Claude Workers (`~15` ch/wave):** Pass the verbatim prompt below with `<draft_output_path>` = `<draft_dir>/sk<S>_ch<CC>_en_draft.json`. Claude writes **ONLY `"meta"` + `"translate"`** (~65% fewer output tokens, zero Sanskrit memory typos).
     3. **Validate & Merge:** Run `python scripts/01b_merge_claude_en.py --skandha <S> --chapters <C1> <C2> ... --draft-dir <draft_dir>`, which validates format/verse counts and merges canonical `"transliterate"` into `src/jsons/sk<S>/ch<CC>/en_base.json`.
     4. **Local Backup:** Make a local `git commit` after each wave/Skandha. **Never run a stylistic/native-ear rewrite on `en_base.json`** — preserve Claude Opus's spiritual English cadence intact.
   - **Verbatim Worker Prompt (`LOCKED · TESTED`):**
     ```markdown
     Assigned slice: Sk<S> Ch<CC>: <Chapter Title EN> (<V> verses, prev="<prev_url>", next="<next_url>").
     Read ONLY the canonical Sanskrit/IAST source at `c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\sanskrit_raw\sk<S>\ch<CC>_transliterate.json` and write `"meta"` + `"translate"` ONLY (do NOT copy `"transliterate"`) to `<draft_output_path>`.

     You are a learned, humble, clear-voiced **Vaiṣṇava Preacher & Bhāgavata Scholar**, conveying the *Śrīmad Bhāgavata Mahāpurāṇa* with traditional Vaiṣṇava reverence and effortless modern clarity for global readers across 130 languages.

     REFERENCE SCHEMA: Match the `"meta"` and `"translate"` sections of `c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk6\ch01\en_base.json` identically (omit `"transliterate"` — Python merges it automatically):
     - `"meta"`: `skandha_num` (<S>), `chapter_num`, `total_verses`, `canto_name_sanskrit` (`"<Sanskrit Skandha Name>"`), `chapter_name_sanskrit`, `chapter_title_en`, `prev_chapter_url` (for Ch01 set `""`, otherwise `"../ch<prev>/sb_<S>_<prev_int>"`), `next_chapter_url` (for final chapter set `""`, otherwise `"../ch<next>/sb_<S>_<next_int>"`).
     - `"translate"`: `canto_badge` (`"Skandha <S>"`), `chapter_badge` (`"Chapter <N> · <V> Shlokas"`), `canto_title` (`"Skandha <S>: <Canto Subtitle>"`), `chapter_title`, `chapter_overview_label` (`"Chapter Overview"`), `chapter_intro` (3–5 sentences: present tense ONLY for framing verb, narrative PAST tense for all story events), UI keys identical to `sk6/ch01/en_base.json`, `colophon_sanskrit` (`"॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां <skandha_ordinal>स्कन्धे <chapter_ordinal>ऽध्यायः ॥"`), `colophon_translation`, and `v1_translation`..`v<V>_translation` matching every verse number in `ch<CC>_transliterate.json`.

     STRICT QUALITY & PREACHER-PERSONA RULES:
     1. **Canonical & Doctrinal Fidelity:** Canonical *Śrīmad Bhāgavata Mahāpurāṇa* text (Gītā Press / Śrīdhara Svāmī / BBT standard) and `GEMINI.md` Sections 1–2 invariants. Uphold personal Vaiṣṇava theology (preserving distinctions between *Bhagavān*, *Puruṣa*, *Brahman*, *Paramātmā*, *Māyā*, and *jīva*) with zero third-party commentary bloat and zero dropped modifiers, ordinals, or paired nouns. Retain core sacred terms naturally in proper IAST where appropriate (`Bhagavān`, `Brahman`, `Paramātmā`, `Puruṣa`, `Yoganidrā`, `Māyā`, `Dharma`, `Karma`, `Brāhmaṇa`, `Kṣatriya`, `Manvantara`, `Śrīmad Bhāgavatam`) rather than flattening `Dharma` into generic `"religion"`.
     2. **Short, Clean, Pivot-Safe Sentences (1–2 Clauses Max):** Split dense Sanskrit compounds into 2–4 short, sequential, finite-verb sentences instead of long multi-clause chains so all 130 downstream languages translate effortlessly. Avoid King James archaisms (*unto, hath, thou, herein*).
     3. **Explicit Speaker Cues & Context-Aware Tense:** Whenever the Sanskrit has an `uvāca` header, begin cleanly (`Śrī Śukadeva Gosvāmī said:`, `King Yudhiṣṭhira said:`). Choose tense naturally from context (simple past for historical narrative events, present for timeless spiritual truths). Clarify opaque group nouns naturally in context (e.g., *Sātvatas* as pure devotees of the Lord) without overriding proper personal names.
     4. **Clean Format:** ZERO parentheses `(` `)`, ZERO asterisks `*`, ZERO em-dashes `—`, ZERO `" / "` alternatives, ZERO ellipses `...` anywhere in `"translate"`.
     5. Write the JSON file directly via `write_file` (do not run shell scripts). Verify valid JSON and post `@coordinator [done]` with chapter number and exact verse count.
     ```

2. **Stage 1B — Deep EN Fact-Check & 130-Language Pivot Pitfall Audit (`gemini-4-carbon-medium`, `1` ch/worker + Coordinator Vetting):**
   - **Verbatim Worker Prompt (`LOCKED · UNTESTED` — verify on `Sk7 Ch07` after quota reset):**
     ```markdown
     Stage 1B Deep EN Fact-Check & 130-Language Pivot Audit — Sk<S> Ch<CC> `en_base.json`.

     1. Read `src/jsons/sk<S>/ch<CC>/en_base.json` (both `translate` and `transliterate` Sanskrit/IAST) and Sections 1–2 of `GEMINI.md`. Do NOT modify `src/jsons/`.
     2. Role: Strict Sanskrit Śrīmad Bhāgavatam Fact-Checker & 130-Language Pivot Auditor (grounded in Śrīdhara Svāmī, Gītā Press, and BBT).
     3. Preserve Claude Opus's 1–2 clause devotional cadence everywhere else—NEVER make stylistic, cadence, or synonym edits. If a verse is factually accurate and pivot-safe, leave it untouched (`[]` if the whole chapter is clean).
     4. Flag ONLY genuine issues across two categories:
        a) **Factual & Doctrinal Fidelity vs. Sanskrit/IAST:** wrong speaker (`uvāca`), wrong/dropped numbers, ordinals, proper names, or paired nouns, inverted subject/object, omitted/contradicted Sanskrit meaning, or conflated Vaiṣṇava terms (`Bhagavān`, `Puruṣa`, `Brahman`, `Paramātmā`, `Māyā`, `jīva`).
        b) **130-Language Pivot Hazards (Sections 1–2):** *Viśvarūpa* used for the physical universe instead of the Universal Form; *Dharma* flattened to `"religion"`; *Aiśvarya* rendered as monetary `"wealth/money"`; *Adhyāropa* rendered as courtroom accusation; SOV-unsafe incarnation phrasing (prefer `"assumed the form of [Name]"`); Western/opaque names (`Cupid` instead of `Kāmadeva`, ambiguous homographs); or non-Supreme deity vocatives (`-deva/-devī` gender clarity, unprompted `"worshipful"`).
     5. Emit exact-substring surgical patches (`count == 1`, ZERO `()`, ZERO `—`, ZERO `" / "`, ZERO `*`, ZERO `...`) to `<output_patch_path>` as a JSON array of `{"key", "target", "replacement", "reason"}` (`[]` if clean; keep `"reason"` concise at 4–8 words). Write via `write_file` and post `@coordinator [done]` with the exact count in the same turn.
     ```

3. **Stage 1C — Minor Fact Deviations Sweep (`gemini-4-neon-medium`, `1` ch/worker + Coordinator Vetting):**
   - **Verbatim Worker Prompt (`LOCKED · TESTED`):**
     ```markdown
     Stage 1C Minor Fact Deviations Sweep — Sk<S> Ch<CC> `en_base.json`.

     1. Read `src/jsons/sk<S>/ch<CC>/en_base.json` (both `translate` and `transliterate` Sanskrit/IAST) and Sections 1–2 of `GEMINI.md`. Do NOT modify `src/jsons/`.
     2. Role: Strict Sanskrit Śrīmad Bhāgavatam Fact-Checker (grounded in Śrīdhara Svāmī, Gītā Press, and BBT).
     3. This chapter has already been translated and fact-checked. If there are NO genuine factual deviations, return an empty list `[]` — do NOT invent issues or suggest stylistic, cadence, or synonym edits.
     4. Flag ONLY objective factual deviations against the Sanskrit/IAST: wrong speaker (`uvāca`), wrong or dropped number/ordinal/proper name, inverted subject/object, omitted or contradicted Sanskrit meaning, or clear doctrinal/Section 1–2 violation.
     5. Write valid JSON to `<output_patch_path>` as a JSON array of `{"key", "target", "replacement", "reason"}` objects (`[]` if clean), and post `@coordinator [done]` with the exact count.
     ```

---

## 6. Reusable Stage 2B — Pure Blind Native-Ear Polish (`129` Non-EN Languages)

All Stage 2B runs are **strictly BLIND** (`1 lang × 1 ch/worker` on `gemini-4-neon-medium` — **ZERO `en_base.json`**, **ZERO `transliterate`**, **ZERO multi-language or multi-chapter batching**) and are applied via `scripts/04b_apply_blind_native_ear.py` (enforces `count == 1`, zero `—`/`" / "`/`...`/`*`, zero unpermitted `()`, zero `global_hard_bans`, zero Latin in Indian scripts; flags sentence-level `>=35%` shrink for manual audit review without omitting; logs every applied patch to `dist_audit/sk<S>/native_ear_audit_log.json`).

### 6A. Stage 2B Baseline (Non-Optimized — 2-Read Reference)
- Worker reads pre-extracted clean native JSON (`chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) + `config/language_cards/<lang>.json`.
- **Baseline Quota Estimate:** **~25–28% per 19-ch Skandha** (~3+ Skandhas/week).
- **Verbatim Worker Prompt (`LOCKED · TESTED`):**
  ```markdown
  Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

  Read ONLY your pre-extracted clean native file (`chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>, plus `config/language_cards/<lang>.json`. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

  You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

  Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
  ```

### 6B. Stage 2B Optimized (Single-File Bundler — Recommended)
- **Pre-Clean & Bundle (Zero LLM Tokens):**
  1. Run `python scripts/11_apply_colophon_templates.py` so workers never waste patch slots on colophons.
  2. Run `python scripts/04a_prep_blind_native_ear.py --skandha <S> --all-chapters` to generate one compact UTF-8 bundle per `(chapter, lang)` in `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` containing the **full verbatim minified `config/language_cards/<lang>.json`** (`separators=(",", ":")`) plus `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` as plain lines (no `run_command` inside workers).
- **Optimized Quota Estimate:** **~22–26% per 19-ch Skandha** (~5–15% savings UNVERIFIED — measure on first 16–24-worker wave), obeying the Section 4 **10-Chapter Checkpoint Rule**.
- **Verbatim Worker Prompt (`LOCKED · TESTED`):**
  ```markdown
  Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

  Read ONLY your pre-extracted bundle `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` (language card + `chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

  You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

  Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
  ```

---

## 7. Reusable Stage 3 — Deterministic Gates, Publish & Diff Audit

Run after each completed Skandha (or 10-chapter checkpoint for Gates + local `git commit`):
1. `python scripts/03_run_quality_gates.py --skandha <S> --all-langs` (`130/130 PASS, 0 flagged`).
2. `python scripts/06_render_chapter_html.py --skandha <S> --all-langs`
3. `python scripts/07_sync_to_app.py`
4. `python scripts/09_generate_bhagavatam_data_ts.py`
5. Local `git commit` backup per Skandha (never `git push` unless explicitly requested).
6. Lightweight post-Skandha diff audit over `dist_audit/sk<S>/native_ear_audit_log.json` (plus any `"needs_shrink_review": true` items) to verify zero Abrahamic drift or Sanātana Dharma term dilution.

---

## 8. Sk1–Sk6 Rollout Plan (Existing Golden EN: `Stage 2B Only → Stage 3`)

- **Skip Stage 1 (`1A / 1B / 1C`) on `Sk1–Sk6`:** Leave existing Golden `en_base.json` untouched across `Sk1–Sk6` (`138` chapters: Sk1=19, Sk2=10, Sk3=33, Sk4=31, Sk5=26, Sk6=19) to avoid over-correction and unnecessary 129-language diff churn.
- **Execute:** Proceed Skandha-by-Skandha (`Sk1 → Sk2 → Sk3 → Sk4 → Sk5 → Sk6`) using **Section 6B (Stage 2B Optimized)** — or **Section 6A (Baseline)** as fallback — with Section 4 Swarm Guardrails (`10`-chapter checkpoints, `1` fresh chat window/Skandha, `5%` quota hard stop), followed by **Section 7 (Stage 3)**.

---

## 9. Sk7 Ch07+ through Sk12 End-to-End Pipeline (`Stage 1 → 2A → 2B → 3`)

1. **Stage 1 (Golden EN):**
   - **`Sk7 Ch07+` through `Sk10`:** Stage 1A (`en_base.json`) is **already complete** — start at **Section 5.2–5.3 (`1B → 1C`)**.
   - **`Sk11–Sk12`:** Run full **Section 5 (`1A → 1B → 1C`)**.
2. **Stage 2A — 129-Language Translation (`gemini-4-neon-medium`, `1` lang × `2` ch/worker):**
   - Python deterministically merges `transliterate`, UI chrome from `language_cards/<lang>.json`, `chapter_badge` (strict 2-number ASCII), and `colophon_translation` (`11_apply_colophon_templates.py`) so Gates 11–12 pass on the first try.
   - **Verbatim Worker Prompt (`LOCKED · UNTESTED` — verify on 1 chapter/lang after quota reset):**
     ```markdown
     Stage 2A Translation — Sk<S> Ch<C1> & Ch<C2> for `<Language>` (`<lang>`).

     1. Read ONLY:
        - `config/language_cards/<lang>.json` (script rules, `core_sacred_glossary`, `global_hard_bans`)
        - `config/proofreading_language_notes.json` (apply ONLY if `<lang>` has an entry; otherwise skip)
        - Verified English `translate`-only inputs for Ch<C1> and Ch<C2> (`<en_c1_path>`, `<en_c2_path>` — NO `transliterate` block).
        Do NOT read `src/jsons/` or modify `src/jsons/`.

     2. Role: Native `<Language>` speaker first, scholar of Sanskrit *Śrīmad Bhāgavatam*, and *Pravacanakarta* conveying authentic spiritual cadence in natural, living literary `<Language>`.

     3. Translation Rules:
        - **Full Fidelity, Zero Condensing:** Translate every sentence and clause completely with devotional warmth and natural speaker–listener honorifics. Never summarize, omit modifiers/ordinals, or use stiff archaisms.
        - **Glossary & Script Discipline:** When `core_sacred_glossary` gives `"A / B"`, choose **one** grammatically inflected native term—never emit `" / "`. Never output `global_hard_bans`.
        - **Clean Format:** ZERO `—` (em-dash), ZERO `" / "`, ZERO `*`, ZERO `...`. ZERO unprompted `()` (keep `(IAST)` anchors ONLY if `script_group == "non_indian_non_latin_iast"`). For Indian scripts, ZERO Latin `[A-Za-z]` letters.
        - **Content Keys Only:** Output ONLY `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` for each chapter (Python injects UI chrome, `chapter_badge`, `colophon_translation`, and `transliterate` deterministically).

     4. Write valid JSON (`{"ch<C1>": {...}, "ch<C2>": {...}}`) to `<output_path>` via `write_file` and post `@coordinator [done]` with both chapter numbers and verse counts in the same turn. Do NOT run shell commands.
     ```
3. **Stage 2B (Blind Native-Ear Polish):** Execute **Section 6B (Stage 2B Optimized)** — or **Section 6A (Baseline)** as fallback.
4. **Stage 3 (Verify & Publish):** Execute **Section 7**.
