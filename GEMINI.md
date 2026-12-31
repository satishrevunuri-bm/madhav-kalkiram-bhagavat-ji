# Śrīmad Bhāgavatam Translation & Localization Rules

These invariants apply to all Skandhas, chapters, Language Cards (`config/language_cards/*.json`), English base files, and 129-language translations in `madhav-kalkiram-bhagavat-ji/`.

---

## 1. English-Pivot Dharmic & Audit Principles (For Stage `1A / 1B / 1C`)

- **Follow Authentic Context (Śrīdhara Svāmī, Gītā Press, BBT):** Match the Sanskrit speaker–listener mood and devotional *rasa*. Routine didactic imperatives from a guru or narrator (`śṛṇu / nibodha`) read naturally as `"Hear attentively..."`, whereas genuine compassion or entreaty may naturally use `"please..."`. Preserve subtle devotional *rasa* nuances (such as *dṛḍha-māna* → `"composure and loving pride"`, not arrogant `"fixed pride"`).
- **Reserve *Viśvarūpa* strictly for the Lord's Universal Form:** Never use *Viśvarūpa* for the physical universe (*Viśva* / external visible universe) or the primeval/Supreme *Puruṣa*. Prefer `"this vast external universe"`, `"visible universe"`, or `"primeval Puruṣa form"`.
- **Causal Waters (`Kāraṇa-jala`):** Translate cosmic causal waters as `"causal waters of creation"` (or natural *Kāraṇa-jala* / *Pralaya-jala*), avoiding awkward literal *"world-waters"*.
- **Superimposition (`Adhyāropa`):** For illusion/false appearance placed upon the Supreme or *Ātmā*, convey philosophical superimposition (*Adhyāropa*)—never courtroom accusation/blaming wording.
- **Divine Opulence (`Aiśvarya`):** Render the Lord's *ṣaḍ-aiśvarya* as *Divine opulence / splendor / majesty*, never ordinary monetary *"wealth / money"*. **Never** add `"wealth"` to `global_hard_bans` (keep `Aiśvarya` concept-scoped).
- **Incarnation Agency (SOV Grammar Safety):** When Bhagavān assumes an incarnation (e.g., Emperor Pṛthu), write `"assumed the form of [Name]"` in English—never phrasing that reverses in SOV languages into *"accepted [Name]"* as a separate person.
- **Deluge Preservation:** For Matsya preserving Manu on deluge waters, prefer *"safely protected amid the vast deluge waters"*, not *"ferried across to another shore"*.
- **Sages & Enumerations:** Clarify bare `"Kumāras"` as `"the four Sanakādi Kumāra sages"`. Keep plural sage and Manu enumerations consistent.
- **Natural Deity & Non-Supreme Vocatives (`-deva / -devī`) & English `"Lord"` vs. `Bhagavān`:** Reserve `Bhagavān` for the Supreme Lord and canonical scriptural titles (e.g., `Bhagavān Vedavyāsa`, `Bhagavān Śrī Kṛṣṇa` — never blindly replace `Bhagavān Vedavyāsa` with `"Lord Vedavyāsa"`). In English (`en_base.json`), standard Vaiṣṇava forms (`Lord Kṛṣṇa`, `Lord Viṣṇu`, `Lord Hari`, `Lord Nārāyaṇa`, `Lord Brahmā`, `Lord Śiva`, `the Supreme Lord`) are valid and natural — do not strip them. When Sanskrit addresses a deity or personified principle (e.g., Dharma, Indra, Agni, Vāyu, Kāla, Mṛtyu, Lakṣmī), prefer natural gender-appropriate forms (`Dharmadeva`, `Indradeva`, `Agnideva`, `Lakṣmīdevī`) — do **not** tack on extra reverential adjectives like `"worshipful"` unless the Sanskrit itself carries one in that context (and keep male deities clearly masculine in phrasing). For sages addressed as `bhagavan`, use context-appropriate natural vocatives (e.g., `"O sage"`, `"O Nārada"`, `"O revered sage"` when reverential in context).
- **130-Language Pivot Clarity & Propagation:** Prefer universally clear Dharmic/natural English over Western mythological names (`Kāmadeva`, not `Cupid`), ambiguous raw homographs (`Indian kino trees`, not `āsana trees`), or literal calques that mislead downstream translators. Whenever a doctrinal or semantic issue stems from `en_base.json`, fix `en_base.json` first and propagate across all 129 other languages.

---

## 2. Universal Output Hygiene, Non-Condensing & Swarm Guardrails

- **Universal Non-Condensing / Surgical Preservation:** Never condense, summarize, or compress verses into telegraphic headlines. Keep complete devotional verb clauses and closing cadences intact. Sentence-level `>=35%` shrink in Stage 2B is flagged for manual audit review (applied, not omitted).
- **Zero Slash-Separated Glossary Leaks (`" / "`):** When passing Language Card entries (such as `"A / B"`), choose **one** grammatically inflected native phrase and **never** leave `" / "` in prose.
- **Zero Unprompted Parenthetical Glosses (`Gate 3b`):** When `en_base.json` has zero parentheses `()` in a field, **never** insert inline parentheticals (only keep first-mention `(IAST)` anchors in `non_indian_non_latin_iast` scripts when matching card rules).
- **Clean Format & Ban Safety:** ZERO em-dashes (`—`), ZERO asterisks (`*`), ZERO ellipses (`...`), ZERO `global_hard_bans` per each language's own card, ZERO English reference leaks (`Gate 2`), and ZERO Latin `[A-Za-z]` letters in Indian-script prose.
- **Swarm Operational Guardrails:**
  - Hard-stop launching new waves at **5% remaining weekly quota** (reserve buffer before ~3% 429 throttling).
  - Always `kill` finished workers immediately; we can run up to **`130` parallel subagents** simultaneously (e.g., all `129` workers in Stage 2B, or 1 worker per single-language bundle in Stage S / Global waves). For Stage S / multi-chapter waves, assign **strictly ONE language per worker thread** and **1 single-language bundle per worker** (**3–4 chapters, up to 5** / `~150–180` verses max per bundle for quality) — **never** combine multiple languages into one worker thread. If any `429` errors occur (including auto-rotation onto an exhausted third-party model like Claude), switch affected workers back to the active Gemini model or reduce wave size proportionally until waves run cleanly.
  - **Pipelined Chapter Execution (`Kill → Launch → Apply/Gate`):** Once all `129` workers for `Ch<N>` post `[done]`, immediately `kill` the finished `ch<NN>-w1` group (`swarm(action="kill", name="ch<NN>-w1")`), check quota (`> 5%`), and **immediately launch the `Ch<N+1>` `129`-worker wave first**; then run `04b_apply_blind_native_ear.py`, `03_run_quality_gates.py`, and any deterministic Gate 6 fixes for `Ch<N>` in parallel while `Ch<N+1>` workers are running.
  - **Verified Throughput (`Sk4 Ch15–Ch29`):** `129` simultaneous `gemini-4-neon-medium` workers achieved **0 `429` errors** across all `15` waves (`1,935` runs) at **~2.5–3.5 min/chapter** wall-clock time (~15 chapters per full 5-hour quota window).
  - **15-Chapter Checkpoint Rule (Stage 2B):** Pause every **15 chapters** (once all active workers finish and are `kill`ed), `kill` the swarm `monitor` (`swarm(action="kill", name="monitor")`) whenever a swarm job finishes or pauses so it does not keep firing on a timer, run `04b_apply_blind_native_ear.py` + `03_run_quality_gates.py`, make a **local `git commit`**, and wait for `/compact` (or open a fresh `/swarm` chat window) before resuming. Use **1 fresh chat window per Skandha**.

### Fast Execution Playbook (One-Shot Python Orchestrators + Parallel LLM Waves)

- **Root Cause of Slowdowns (Windows PowerShell Overhead):** On Windows, each `run_command` call pays a **~2–2.5 min sandbox/PowerShell startup overhead**, whereas Python itself executes in seconds (Sk1 `g_crit_w1` benchmarks: `23_apply_stage_s_hardening.py` `1.8s`, `741` quality gates `23.1s`, `S3` bundling `0.3s`, `21_sync_metrics_ledger.py` `4.8s`, `49` HTML renders `56.6s`, `07_sync_to_app.py` `6.8s`, both local `git commit`s `5.4s`). Spawning sequential helper LLM workers just to run shell commands compounds that overhead into 30–60+ minutes.
- **One-Shot `.py` Orchestrator Rule (Zero Helper Shell Workers):**
  - **NEVER** spawn LLM swarm workers (`wave-prep`, `apply-gate`, `s3-prep`, `sync-commit`) solely to run deterministic Python scripts or git commands.
  - Chain deterministic steps into **one** `.py` orchestrator script (`subprocess.run(..., check=True)`) so you pay Windows shell startup **once per wave** instead of once per step, printing one concise summary at the end:
    1. **Post-S2 Orchestrator:** `23_apply_stage_s_hardening.py --apply` → `03_run_quality_gates.py --check-only` → build `S3` input bundles (`25.2s` Python / `2m50s` wall-clock on Sk1 `g_crit_w1`).
    2. **Wave Finalizer Orchestrator:** `21_sync_metrics_ledger.py` → incremental `06_render_chapter_html.py --langs <modified_langs>` → `07_sync_to_app.py` → local `git commit` in both repos (`74.0s` Python / `3m32s` wall-clock on Sk1).
  - **CLI Flag Gotcha:** `03_run_quality_gates.py` uses `--chapter` (singular), not `--chapters`.
- **Reserve Swarm Workers Strictly for Parallel `read_file` → `write_file` LLM Work:**
  - Pure file-I/O workers run in parallel with zero shell overhead (Sk1 benchmarks: `11–45` `S2` workers in **`77–90s`**, `9–39` `S3` workers in **`60–110s`**).
  - Batch review at the end of a wave: print and inspect **one** consolidated wave summary instead of reviewing micro-steps one by one.
- **Incremental Rendering & Sync:** For targeted waves, pass `--langs <comma-separated modified langs>` to `06_render_chapter_html.py` (instead of `--all-langs`); `07_sync_to_app.py` automatically skips unchanged bundles.
- **Asymmetric Model Split for Speed + Blind-Spot Protection:** Use `gemini-helium-medium` for bulk `S2` fixing (`$1.50/$7.50` per 1M vs `Neon` `$3.00/$15.00` per 1M) and `gemini-helium-high` for small-payload `S1`/`S3` scoring (~3–5 verses/ch). On Sk1, `4,877` fixed verses + `531+` verified items consumed only **~1% weekly quota**.
- **Immediate Cleanup:** `kill` all finished workers and the `monitor` immediately upon wave completion or pause.

---

## 3. Golden EN Creation (`Stage 1A → 1B → 1C`)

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
     1. **Canonical & Doctrinal Fidelity:** Canonical *Śrīmad Bhāgavata Mahāpurāṇa* text (Gītā Press / Śrīdhara Svāmī / BBT standard) and `GEMINI.md` Section 1 invariants. Uphold personal Vaiṣṇava theology (preserving distinctions between *Bhagavān*, *Puruṣa*, *Brahman*, *Paramātmā*, *Māyā*, and *jīva*) with zero third-party commentary bloat and zero dropped modifiers, ordinals, or paired nouns. Retain core sacred terms naturally in proper IAST where appropriate (`Bhagavān`, `Brahman`, `Paramātmā`, `Puruṣa`, `Yoganidrā`, `Māyā`, `Dharma`, `Karma`, `Brāhmaṇa`, `Kṣatriya`, `Manvantara`, `Śrīmad Bhāgavatam`) rather than flattening `Dharma` into generic `"religion"`.
     2. **Short, Clean, Pivot-Safe Sentences (1–2 Clauses Max):** Split dense Sanskrit compounds into 2–4 short, sequential, finite-verb sentences instead of long multi-clause chains so all 130 downstream languages translate effortlessly. Avoid King James archaisms (*unto, hath, thou, herein*).
     3. **Explicit Speaker Cues & Context-Aware Tense:** Whenever the Sanskrit has an `uvāca` header, begin cleanly (`Śrī Śukadeva Gosvāmī said:`, `King Yudhiṣṭhira said:`). Choose tense naturally from context (simple past for historical narrative events, present for timeless spiritual truths). Clarify opaque group nouns naturally in context (e.g., *Sātvatas* as pure devotees of the Lord) without overriding proper personal names.
     4. **Clean Format:** ZERO parentheses `(` `)`, ZERO asterisks `*`, ZERO em-dashes `—`, ZERO `" / "` alternatives, ZERO ellipses `...` anywhere in `"translate"`.
     5. Write the JSON file directly via `write_file` (do not run shell scripts). Verify valid JSON and post `@coordinator [done]` with chapter number and exact verse count.
     ```

2. **Stage 1B — Deep EN Fact-Check & 130-Language Pivot Pitfall Audit (`gemini-4-carbon-medium`, `1` ch/worker + Coordinator Vetting):**
   - **Verbatim Worker Prompt (`LOCKED · TESTED`):**
     ```markdown
     Stage 1B Deep EN Fact-Check & 130-Language Pivot Audit — Sk<S> Ch<CC> `en_base.json`.

     1. Read `src/jsons/sk<S>/ch<CC>/en_base.json` (both `translate` and `transliterate` Sanskrit/IAST) and Section 1 of `GEMINI.md`. Do NOT modify `src/jsons/`.
     2. Role: Strict Sanskrit Śrīmad Bhāgavatam Fact-Checker & 130-Language Pivot Auditor (grounded in Śrīdhara Svāmī, Gītā Press, and BBT).
     3. Preserve Claude Opus's 1–2 clause devotional cadence everywhere else—NEVER make stylistic, cadence, or synonym edits. If a verse is factually accurate and pivot-safe, leave it untouched (`[]` if the whole chapter is clean).
     4. Flag ONLY genuine issues across two categories:
        a) **Factual & Doctrinal Fidelity vs. Sanskrit/IAST:** wrong speaker (`uvāca`), wrong/dropped numbers, ordinals, proper names, or paired nouns, inverted subject/object, omitted/contradicted Sanskrit meaning, or conflated Vaiṣṇava terms (`Bhagavān`, `Puruṣa`, `Brahman`, `Paramātmā`, `Māyā`, `jīva`).
        b) **130-Language Pivot Hazards (Section 1):** *Viśvarūpa* used for the physical universe instead of the Universal Form; *Dharma* flattened to `"religion"`; *Aiśvarya* rendered as monetary `"wealth/money"`; *Adhyāropa* rendered as courtroom accusation; SOV-unsafe incarnation phrasing (prefer `"assumed the form of [Name]"`); Western/opaque names (`Cupid` instead of `Kāmadeva`, ambiguous homographs); or non-Supreme deity vocatives (`-deva/-devī` gender clarity, unprompted `"worshipful"`).
     5. Emit exact-substring surgical patches (`count == 1`, ZERO `()`, ZERO `—`, ZERO `" / "`, ZERO `*`, ZERO `...`) to `<output_patch_path>` as a JSON array of `{"key", "target", "replacement", "reason"}` (`[]` if clean; keep `"reason"` concise at 4–8 words). Write via `write_file` and post `@coordinator [done]` with the exact count in the same turn.
     ```

3. **Stage 1C — Minor Fact Deviations Sweep (`gemini-4-neon-medium`, `1` ch/worker + Coordinator Vetting):**
   - **Verbatim Worker Prompt (`LOCKED · TESTED`):**
     ```markdown
     Stage 1C Minor Fact Deviations Sweep — Sk<S> Ch<CC> `en_base.json`.

     1. Read `src/jsons/sk<S>/ch<CC>/en_base.json` (both `translate` and `transliterate` Sanskrit/IAST) and Section 1 of `GEMINI.md`. Do NOT modify `src/jsons/`.
     2. Role: Strict Sanskrit Śrīmad Bhāgavatam Fact-Checker (grounded in Śrīdhara Svāmī, Gītā Press, and BBT).
     3. This chapter has already been translated and fact-checked. If there are NO genuine factual deviations, return an empty list `[]` — do NOT invent issues or suggest stylistic, cadence, or synonym edits.
     4. Flag ONLY objective factual deviations against the Sanskrit/IAST: wrong speaker (`uvāca`), wrong or dropped number/ordinal/proper name, inverted subject/object, omitted or contradicted Sanskrit meaning, or clear doctrinal/Section 1 violation.
     5. Write valid JSON to `<output_patch_path>` as a JSON array of `{"key", "target", "replacement", "reason"}` objects (`[]` if clean), and post `@coordinator [done]` with the exact count.
     ```

---

## 4. Reusable Stage 2B — Pure Blind Native-Ear Polish (`129` Non-EN Languages)

All Stage 2B runs are **strictly BLIND** (`1 lang × 1 ch/worker` on `gemini-4-neon-medium` — **ZERO `en_base.json`**, **ZERO `transliterate`**, **ZERO multi-language or multi-chapter batching**) and are applied via `scripts/04b_apply_blind_native_ear.py` (enforces `count == 1`, zero `—`/`" / "`/`...`/`*`, zero unpermitted `()`, zero `global_hard_bans`, zero Latin in Indian scripts; flags sentence-level `>=35%` shrink for manual audit review without omitting; logs every applied patch to `dist_audit/sk<S>/native_ear_audit_log.json`).

### 4A. Stage 2B Baseline (Non-Optimized — 2-Read Reference)
- Worker reads pre-extracted clean native file (`chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) + `config/language_cards/<lang>.json`.
- **Baseline Quota Estimate:** **~25–28% per 19-ch Skandha** (~3+ Skandhas/week).
- **Verbatim Worker Prompt (`LOCKED · TESTED`):**
  ```markdown
  Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

  Read ONLY your pre-extracted clean native file (`chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>, plus `config/language_cards/<lang>.json`. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

  You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

  Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
  ```

### 4B. Stage 2B Optimized (Single-File Bundler — Recommended)
- **Pre-Clean & Bundle (Zero LLM Tokens):**
  1. Run `python scripts/11_apply_colophon_templates.py` so workers never waste patch slots on colophons.
  2. Run `python scripts/04a_prep_blind_native_ear.py --skandha <S> --all-chapters` to generate one compact UTF-8 bundle per `(chapter, lang)` in `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` containing the **full verbatim minified `config/language_cards/<lang>.json`** (`separators=(",", ":")`) plus `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` as plain lines (no `run_command` inside workers).
- **Verified Throughput & Quota:** **~2.5–3.5 min/chapter** with `129` simultaneous `gemini-4-neon-medium` workers and pipelined `04b`+`03` (~15 chapters per full 5-hour quota window), obeying the Section 2 **15-Chapter Checkpoint Rule**.
- **Verbatim Worker Prompt (`LOCKED · TESTED`):**
  ```markdown
  Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

  Read ONLY your pre-extracted bundle `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` (language card + `chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

  You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

  Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
  ```

---

## 5. Reusable Stage 3 — Deterministic Gates, Publish & Diff Audit

Run after each completed Skandha (or 15-chapter checkpoint for Gates + local `git commit`):
1. `python scripts/03_run_quality_gates.py --skandha <S> --all-chapters --all-langs` (`130/130 PASS, 0 flagged` per chapter).
2. `python scripts/06_render_chapter_html.py --skandha <S> --all-langs`
3. `python scripts/07_sync_to_app.py`
4. `python scripts/09_generate_bhagavatam_data_ts.py`
5. Local `git commit` backup per Skandha in **both** `madhav-kalkiram-bhagavat-ji/` and the web app (`../madhav-kalkiram-home/`, after `07_sync_to_app.py` and `09_generate_bhagavatam_data_ts.py`) — **never `git push` either repo** unless explicitly requested.
6. Post-Skandha targeted diff review over `dist_audit/sk<S>/native_ear_audit_log.json` (zero-token Python filter): review **only** `"needs_shrink_review": true` items (`sentence_shrink >= 35%`) and any patch where a `core_sacred_glossary` / `(IAST)` term in `old_substring` disappeared in `new_substring` (`global_hard_bans` / Abrahamic drift are already enforced deterministically by `04b` and `03`).

---

## 6. Sk1–Sk6 Rollout Plan (`Sk5+`: Retire Stage 2B → Direct `Stage A1 + Expanded Stage G`)

- **Skip Stage 1 (`1A / 1B / 1C`) on `Sk1–Sk6`:** Leave existing Golden `en_base.json` untouched across `Sk1–Sk6` (`138` chapters: Sk1=19, Sk2=10, Sk3=33, Sk4=31, Sk5=26, Sk6=19) except for surgical `Stage A1` Book-Print fixes.
- **Retire Stage 2B (`Sk5 Ch20+` and `Sk6–Sk12`):** Skip blind Stage 2B (which lacks a 4-axis scorecard and independent Gatekeeper and can introduce regressions). Proceed directly from `Stage 2A` → **Section 8 (`Stage A1` Automated EN/TE + `A1C` 128-Lang)** → **Section 8B (`Expanded Stage G1 → G5`, 14 Flagship Families: 10 Global + 4 Indian)** → **Section 5 (Stage 3)**. Stage 2B (Section 4) is retained as legacy/optional reference only.

---

## 7. Sk7 Ch07+ through Sk12 End-to-End Pipeline (`Stage 1 → 2A → 2B → 3`)

1. **Stage 1 (Golden EN):**
   - **`Sk7 Ch07+` through `Sk10`:** Stage 1A (`en_base.json`) is **already complete** — start at **Section 3.2–3.3 (`1B → 1C`)**.
   - **`Sk11–Sk12`:** Run full **Section 3 (`1A → 1B → 1C`)**.
2. **Stage 2A — 129-Language Translation (`gemini-4-neon-medium`, `1` lang × `2` ch/worker):**
   - Python deterministically merges `transliterate`, UI chrome from `language_cards/<lang>.json`, `chapter_badge` (strict 2-number ASCII), and `colophon_translation` (`11_apply_colophon_templates.py`) so Gates 11–12 pass on the first try.
   - **Verbatim Worker Prompt (`LOCKED · TESTED`):**
     ```markdown
     Stage 2A Translation — Sk<S> Ch<C1> & Ch<C2> for `<Language>` (`<lang>`).

     1. Read ONLY:
        - `config/language_cards/<lang>.json` (script rules, `core_sacred_glossary`, `global_hard_bans`)
        - `config/proofreading_language_notes.json` (apply ONLY if `<lang>` has an entry; otherwise skip)
        - Verified English `translate`-only inputs for Ch<C1> and Ch<C2> (`<en_c1_path>`, `<en_c2_path>` — NO `transliterate` block).
        Do NOT read `src/jsons/` or modify `src/jsons/`.

     2. Role: Native `<Language>` speaker first, scholar of Sanskrit *Śrīmad Bhāgavatam*, and *Pravacanakarta* conveying authentic spiritual cadence in clear, modern devotional `<Language>`.

     3. Translation Rules:
        - **Full Fidelity, Zero Condensing:** Translate every sentence and clause completely with devotional warmth and respectful honorifics for the Supreme Lord, sages, devas, and noble kings. Never summarize, omit modifiers/ordinals, or use stiff archaisms.
        - **Glossary & Script Discipline:** When `core_sacred_glossary` gives `"A / B"`, choose **one** grammatically inflected native term—never emit `" / "`. Never output `global_hard_bans`.
        - **Clean Format:** ZERO `—` (em-dash), ZERO `" / "`, ZERO `*`, ZERO `...`. ZERO unprompted `()` (keep `(IAST)` anchors ONLY if `script_group == "non_indian_non_latin_iast"`). For Indian scripts, ZERO Latin `[A-Za-z]` letters.
        - **Content Keys Only:** Output ONLY `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` for each chapter (Python injects UI chrome, `chapter_badge`, `colophon_translation`, and `transliterate` deterministically).

     4. Write valid JSON (`{"ch<C1>": {...}, "ch<C2>": {...}}`) to `<output_path>` via `write_file` and post `@coordinator [done]` with both chapter numbers and verse counts in the same turn. Do NOT run shell commands.
     ```
3. **Stage A1 + Expanded Stage G (Replaces Stage 2B):** Execute **Section 8 (`Stage A1` Automated)** followed by **Section 8B (`Stage G1 → G5`, 14 Flagship Families)** — skipping Stage 2B.
4. **Stage 3 (Verify & Publish):** Execute **Section 5**.

---

## 8. Post-Pipeline Audit — `Stage A1` (`A1B + A1A` → `Proposed-Fixer` → `Pass-2 Focused Gatekeeper` → `Auto-Apply EN/TE` → `Book-Print Auditor` → `Single Manual Review` → `A1C 128-Lang Rollout`)

- **Scope:** Standalone post-pipeline Book-Printing Edition audit run on finished Skandhas, separate from the main `Stage 1A → 1B → 1C → 2A → 2B → 3` pipeline (leaves `config/language_cards/*.json` and `config/proofreading_language_notes.json` untouched). Eliminates chapter-by-chapter review of ~1,000 raw Stage A1 items while preserving a **single mandatory human Book-Print review** (~2.5–3 items/chapter) before rolling out to all 128 languages in one wave.
  - **`Stage A1B` (Zero-Token Deterministic Python Watchlist):** Runs `python scripts/12_stage_a1b_watchlist.py --skandha <S>` across `en_base.json` and `te_base.json` for confirmed TE watchwords (`వేదయజ్ఞ`, `ప్రేమోన్మాద`, `ఆమరణ నిరాహార దీక్ష`, `నిరాహార దీక్ష`, `మర్మస్థాన`) and Sanskrit-context rules (`upaspṛś`/`spṛṣṭvā` + water → `ācamana`/`ఆచమన`, `prāyop` → `Prāyopaveśa`/`ప్రాయోపవేశ`, `vṛtti`/`indriya`/`manas` + `వ్యాపార`, `sātvata` + `సత్వగుణ`, `-maya` + `అనే`, `తనలో తాను ... అన్నారు` → `అనుకున్నారు`, bare `Puruṣa`/`పురుష`). Whenever manual review uncovers a new recurring pattern, add it here and re-sweep all finished Skandhas at 0 tokens. Output: `dist_audit/sk<S>/stage_a1/a1b_watchlist.json`.
  - **`Stage A1A` (Anchored 5-Axis *Pravacanakarta* Telugu Shloka Scorer — `Gemini Helium (High)`, `1` ch/worker, Read-Only):** Reads `src/jsons/sk<S>/ch<CC>/te_base.json` (both Telugu `translate` and Sanskrit/IAST `transliterate`; **ZERO** `en_base.json`) and scores every verse `0–100` on 5 axes (`noun_term`, `verb_choice`, `case_connector`, `readability`, `spiritual_language`) into 4 anchored bands (`must_change` `0–54`, `should_review` `55–74`, `minor` `75–89`, `publish` `90–100`, computed from `min` of all 5 axes) with a 3–8 word `note` whenever `min < 90`. Output: `dist_audit/sk<S>/stage_a1/scores/ch<CC>_te_scores.json`.
  - **`Stage A1-Fix` (Proposed-Fixer — `sk<S>-fix`, *Pravacanakarta* Register):** Generates `Old → New` proposed fixes (`EN+129` or `TE/IN`) for all flagged items (`min < 90` + A1B watchlist), elevating casual everyday spoken phrasing to dignified, warm, classical-modern *Pravacanakarta* devotional register without introducing clunky or obscure textbook words. **Do NOT add a "Plain Telugu" constraint to the fixer prompt** — preserve full minor-polish richness so the Pass-2 Gatekeeper filters out only heavy/forced words or slips.
  - **`Stage A1-Gate` (Pass-2 Focused Gatekeeper + Auto-Refiner — `Gemini Helium (High)`):** Diff-only audit of every proposed fix strictly on **4 triggers** (zero nitpicking; benchmarked at 88.2% auto-pass, 100% precision on Sk2 Ch07):
    1. **Heavy / Obscure Word Introduced:** Stiff, rare, or overly Sanskritized word a daily Telugu reader stumbles on (e.g., `అనుమాపక`, `త్వగింద్రియంతో`, `శ్రోత్రంతో`, `కండూతి`, `పంకాన్ని`, `జఘన`, `దోహనం`, `విన్యాసంతో`, `మోక్షార్థులు`, `లీలాగతులు`).
    2. **Meaning / Context Drift vs. Śloka:** Softened, over-translated, or shifted Sanskrit śloka meaning/context.
    3. **Unnatural Compound / Collocation:** Odd pairing (e.g., `చైతన్య హృదయం`, `అభయ శరణానికి`, `క్షేమాన్ని కాపాడే ధర్మంలో`).
    4. **Grammar / Honorific / Case Slip:** Wrong singular/plural honorific (`-లు` vs `-డు`), gender/number mismatch, or wrong vibhakti (`తొండంలో` vs `తొండంతో`).
    - **`PASS` (~88%)** → auto-approved.
    - **`FLAG` (~12%)** → **Auto-Refiner** rewrites ONLY flagged items using the Gatekeeper's exact objection (preserving the śloka fix while swapping heavy words for natural devotional Telugu; dropping pure nitpicks/drift).
  - **`Stage A1-AutoApply` (EN/TE Patch + Diff Queue):** Auto-applies all passing/refined fixes to `src/jsons/sk<S>/ch*/en_base.json` and `te_base.json`, verifies `03_run_quality_gates.py --skandha <S> --all-chapters --langs en,te --check-only` (`100% PASS`), and records pre-A1 → post-A1 deltas (`scope: all_128_non_en_te` or `spot_check_indian`) in `dist_audit/sk<S>/stage_a1/pending_129_stage_a1.json`.
  - **`Stage A1-BookPrint` (Book-Printing Edition Auditor — `Gemini Helium (High)`, `1` ch/worker + `1` dedicated `chapter_title`/`chapter_intro` auditor):** Audits the freshly polished Skandha as a **Book-Printing Edition** and compiles **ONE** consolidated audit/review sheet (`dist_audit/sk<S>/stage_a1/sk<S>_book_print_review.md`) containing **ONLY `must_change` + `should_review`** (~2.5–3 items/ch; `minor` pedantry omitted), prefilled with `- **Proposed Fix (EN+129 / TE/IN):** Old → New`. **Never edit `colophon_translation`** (canonical templates are enforced by Gate 12 / `11_apply_colophon_templates.py`), enforce only each language's own card `global_hard_bans` (never invent extra bans), and **never blindly swap authentic `Bhagavān` epithets** (such as `Bhagavān Vedavyāsa`) to `"Lord"`.
  - **`Stage A1-Manual` / Automated Mode (`Sk3+`):**
    - **Automated Mode (Default for `Sk3+`):** Auto-apply verified `A1-BookPrint` fixes (after a self-gatekeeper check on the 4 triggers + ban/Gate 6 rules, excluding `colophon_translation`) directly to `en_base.json` / `te_base.json`, preserve the full log in `dist_audit/sk<S>/stage_a1/sk<S>_book_print_review.md` for post-hoc human audit, and merge + deduplicate by `chXX:key` with `pending_129_stage_a1.json` (original pre-A1 `en_old` → final post-Book-Print `en_new`) into `dist_audit/sk<S>/stage_a1/pending_129_propagation.json` before `Stage A1C`.
    - **Manual Mode (Optional):** Pause for user review on `sk<S>_book_print_review.md` before applying and merging into `pending_129_propagation.json`.
  - **`Stage A1C` (Single-Wave 128-Lang Surgical Propagation + Stage 3):**
    1. **Bundle Prep (`0` tokens):** Run `python scripts/15_prepare_a1c_bundles.py --skandha <S> --include-gate9-bans` to build 128 compact single-file bundles in `dist_audit/sk<S>/stage_a1/propagation_in/<lang>.json` (language card minus UI chrome + all `mandatory_updates` + any per-language `gate9_ban_fixes` from `global_hard_bans`; `37` `indian_pure_native` languages also receive `optional_spot_checks` with EN + IAST + TE note).
    2. **128-Worker Single Wave (`gemini-4-neon-medium`, ~1–2% weekly quota, ~2–3 min):** Launch all `128` workers simultaneously in 2 sharded groups — `a1c-in` (`37` Indian langs) and `a1c-gl` (`91` global non-Indian langs). Each worker reads ONLY its `propagation_in/<lang>.json`, never reads/touches `src/jsons/`, and writes a flat `{"chXX:key": "updated text"}` patch JSON to `dist_audit/sk<S>/stage_a1/propagation_out/<lang>.json`. **CRITICAL rules in brief:** (a) Emit **every** key from `mandatory_updates` and `gate9_ban_fixes` (copy `"current"` unchanged if the target language already needs no edit — omitting a mandatory key causes `16_apply_a1c_patches.py` to reject the file); (b) For non-Latin scripts (`script_group == "non_indian_non_latin_iast"`), PRESERVE any existing `(IAST)` parenthetical anchor present in `current_text` (and add `(Bhagavān)` if `Bhagavān` is newly introduced); for Latin & Indian scripts, ZERO `()`.
    3. **Deterministic Validate, Merge & Stage 3 (`0` tokens):** Run `python scripts/16_apply_a1c_patches.py --skandha <S> --include-gate9-bans --apply` (uses Unicode combining-mark-aware word-boundary matching for `global_hard_bans`, formatting bans, and Indian Latin purity) → **Section 5 Stage 3** (`03_run_quality_gates.py --skandha <S> --all-chapters --all-langs`, `06_render_chapter_html.py --skandha <S> --all-langs`, `07_sync_to_app.py`, `09_generate_bhagavatam_data_ts.py`, local `git commit` in both repos).
    4. **Multi-Pass Support:** Both `15_prepare_a1c_bundles.py` and `16_apply_a1c_patches.py` support `--queue` and `--out-dir` (plus `--summary` on `16`) for secondary/follow-up passes.

### 8B. Flagship Global & Indian Track — Automated 15-Family Pivot & Sibling Pipeline (`Stage G1 → G5`, Zero Manual Review)

- **Scope:** Elevates **128 languages** (`91` non-Indian global + `37` non-Telugu Indian) to Book-Print quality (~75–95% `publish`, 0 `must_change`) without manual review or Stage 2B, using **15 Flagship Family Pivots** mapped in `config/global_pivot_families.json` (`14` Stage-G pivots + `1` Stage-A1 Telugu pivot `te` → **`114` siblings**; `en` and `te` are already scored/fixed in `Stage A1`, and `te` reuses its Stage A1A scorecards to drive `kn, tcy` in `Stage G4` with **zero G1–G3 cost**):
  - **10 Global Families (`10` pivots → `81` siblings, `track: "global"`):**
    1. **Romance (`es`):** `ca, co, eo, fr, gl, ht, it, la, pt, ro` (`11`)
    2. **Germanic & W/N Europe (`de`):** `af, cy, da, et, eu, fi, fy, ga, gd, hu, is, lb, nl, no, sv, yi` (`17`)
    3. **Slavic, Baltic & E Europe (`ru`):** `be, bg, bs, cs, el, hr, hy, ka, lt, lv, mk, pl, sk, sl, sq, sr, uk` (`18`)
    4. **Arabic, Semitic & Iranian (`ar`):** `am, ckb, fa, he, ku-Latn, mt, ps, tg` (`9`)
    5. **Turkic & Mongolic (`tr`):** `az, kk, ky, mn, uz` (`6`)
    6. **Austronesian / Nusantara (`id`):** `ceb, fil, haw, jv, mg, mi, ms, sm, su, tl` (`11`)
    7. **Mainland SE Asia (`th`):** `hmn, lo, lus, my, vi` (`6`)
    8. **Japanese & Korean (`ja`):** `ko` (`2`)
    9. **Chinese (`zh`):** standalone flagship (`1`)
    10. **Sub-Saharan African (`sw`):** `ha, ig, ny, sn, so, st, xh, yo, zu` (`10`)
  - **5 Indian Families (`4` Stage-G pivots + `1` Stage-A1 Telugu pivot → `33` siblings, `track: "indian"`):**
    11. **North & Central Indo-Aryan (`hi`):** `awa, bgc, bho, bra, doi, gbm, hne, kfy, ks, ks-deva, mag, mai, mwr, ne, pa, raj, sd, sd-deva, ur` (`20`)
    12. **East Indian & Himalayan (`bn`):** `as, bo, brx, mni, new, or, sat` (`8`)
    13. **West Indian, Konkan & Island (`mr`):** `gu, kok, sa, si` (`5`)
    14. **Tamil & Malayalam (`ta`):** `ml` (`2`)
    15. **Telugu, Kannada & Tulu (`te`, `pivot_source: "stage_a1"`):** `kn, tcy` (`3` — skips G1–G3; Stage G4 reuses `dist_audit/sk<S>/stage_a1/scores/ch<CC>_te_scores.json` + final `te_base.json` as `pivot_text`)
- **Automated 5-Stage Loop (run per Skandha after Stage A1C):**
  1. **`Stage G1` — Pivot 5-Axis *Pravacanakarta* Scorecard (`Gemini Helium (High)`):** Scores `chapter_title`, `chapter_intro`, and all verses `v1..vN` for the 14 pivots on 5 axes (`noun_term`, `verb_choice`, `case_connector`, `readability`, `spiritual_language`), explicitly NOT penalizing required Gate 6 `(IAST)` anchors on non-Latin global pivots (`ru, ar, th, ja, zh`), and enforcing pure native script (zero Latin, zero `()`) on Indian pivots (`hi, bn, mr, ta`). Output: `dist_audit/sk<S>/stage_g/scores/<pivot>_ch<CC>.json`.
  2. **`Stage G2` — Pivot Fixer + Self-Gatekeeper (`Gemini Helium (High)`):** Rewrites every `min < 90` item (`must_change` + `should_review` + `minor`) for each pivot, self-checks the 4 Gatekeeper triggers (`heavy_word`, `meaning_drift`, `unnatural_compound`, `grammar_honorific_slip`), preserves all existing `(IAST)` anchors on non-Latin global scripts, keeps Indian pivots 100% Latin-free & `()`-free, and obeys `global_hard_bans` + format bans. Output: `dist_audit/sk<S>/stage_g/fixed/<pivot>_ch<CC>.json`.
  3. **`Stage G3` — Independent Blind Book-Print Gatekeeper + Surgical Auto-Fix (`Gemini Helium (High)`):** Fresh blind auditor re-scores each pivot's fixed chapter and flags ONLY remaining `must_change` / `should_review` regressions (~0–3 items/ch); surgical auto-fixer resolves those items immediately, writes final verified pivot JSONs (`dist_audit/sk<S>/stage_g/final/<pivot>_ch<CC>.json`), AND saves structured gatekeeper findings to `dist_audit/sk<S>/stage_g/g3_audit/<pivot>_ch<CC>.json` (rolled up with G1 scorecards into `dist_audit/sk<S>/stage_g/sk<S>_global_audit_summary.md` for post-hoc audit).
  4. **`Stage G4` — Family Sibling Propagation (`spot_check_family`, 114 workers on `gemini-4-neon-medium`):** `scripts/17_prepare_global_family_bundles.py` applies the 14 verified Stage-G pivots and generates **114** compact sibling bundles (`dist_audit/sk<S>/stage_g/sibling_in/<lang>.json`; supports `--track all|global|indian`) containing high-impact (`min < 75`) pivot items (`en`, `pivot_note`, `current`, language card, plus `pivot_text` for `te` → `kn, tcy`). Each sibling worker emits patches ONLY where its text shares the same register drift, EN calque, or grammar/honorific slip (preserving `(IAST)` anchors on non-Latin global scripts; zero Latin & zero `()` on Indian scripts).
  5. **`Stage G5` — Validate, Merge & Stage 3 (`0` tokens):** `scripts/18_apply_global_sibling_patches.py --skandha <S> --apply` → `03_run_quality_gates.py --skandha <S> --all-chapters --all-langs` (`100% PASS`) → `06_render_chapter_html.py` → `07_sync_to_app.py` → `09_generate_bhagavatam_data_ts.py` → local `git commit` in both repos.
- **Large-Skandha Batching & Audit Preservation (`>15` chapters, e.g., `Sk5` 26 ch):**
  - Run **Phase A (`Stage A1` Automated EN/TE + `A1C` 128-lang)** first and make a local checkpoint commit before Phase B so all `en_base.json` fixes are baked in.
  - Batch **Phase B (`G1 → G2 → G3`, 14 pivots)** in **~7–9 chapter blocks (`98–126` workers/wave)** (e.g., `Ch01–Ch09`, `Ch10–Ch18`, `Ch19–Ch26` for `Sk5` = `126, 126, 112` workers/wave) with a local checkpoint commit after each block.
  - Split **Stage G4** (`114` sibling workers) into **2 chapter halves** (e.g., `Ch01–Ch13` and `Ch14–Ch26`) so each sibling bundle stays compact (`~30–120 KB`).
  - Always keep `scores/`, `g3_audit/`, `sk<S>_book_print_review.md`, and `sk<S>_global_audit_summary.md` on disk for later audit, and hard-stop cleanly at **5% remaining quota** at any block/stage boundary.
- **Verbatim `Stage A1A` Worker Prompt (`LOCKED · TESTED`):**
  ```markdown
  Stage A1A 5-Axis Pravacanakarta Anchored-Band Quality Scoring — Sk<S> Ch<CC> (0–100, Read-Only, ZERO Rewrites).

  1. Read `src/jsons/sk<S>/ch<CC>/te_base.json` (both `translate` Telugu and `transliterate` Sanskrit/IAST). Do NOT read `en_base.json` and do NOT modify `src/jsons/`.
  2. Persona: Discerning native Telugu speaker, Śrīmad Bhāgavatam scholar fluent in Telugu and Sanskrit, and traditional **Pravacanakarta** (spiritual discoursing scholar) who speaks in dignified, reverent, warm, classical-modern devotional Telugu — neither casual everyday spoken/colloquial phrasing nor obscure/stiff textbook Sanskritisms.
  3. Score EVERY verse (`v1`..`vN`) on 5 Telugu axes (`noun_term`, `verb_choice`, `case_connector`, `readability`, `spiritual_language`) using these **strict anchored bands** (spread scores across bands — do NOT compress defects into the 80s–90s):
     - **`90–100` (`publish`):** Clear, accurate, dignified, natural *Pravacanakarta* devotional Telugu.
     - **`75–89` (`minor`):** Mildly heavy phrasing or slight conversational flatness, acceptable online as-is.
     - **`55–74` (`should_review`):** Noticeable slip that makes a discerning Bhāgavatam reader pause — casual/colloquial spoken verb or flat conversational tone in a sacred discourse/stotra, bureaucratic/mundane wording, wrong/ambiguous postposition or vibhakti, weak/imprecise action verb, clumsy apposition/conjunction, or obscure/misleading compound.
     - **`0–54` (`must_change`):** Wrong/inverted Sanskrit meaning, jarring modern political/protest/commercial/crime-news/anatomical connotation, broken grammar/agency, or over-literal rendering of a Sanskrit ritual action.
  4. Axes:
     - `noun_term`: Telugu nouns, Sanskrit compounds, and accuracy vs śloka.
     - `verb_choice`: Telugu verbs, verb endings, tense consistency, and Sanskrit ritual/action verbs.
     - `case_connector`: Telugu vibhakti/postpositions, appositions, and conjunctions.
     - `readability`: smooth, natural devotional flow when read aloud in discourse.
     - `spiritual_language`: dignified *Pravacanakarta* devotional register, reverent cadence, honorific consistency for Bhagavān/sages/kings, and absence of casual everyday spoken verbs, flat conversational tone, or journalistic/bureaucratic phrasing (while staying clear and accessible, avoiding clunky/obscure words).
     - `band`: `"must_change"` if `min < 55`, `"should_review"` if `55 <= min < 75`, `"minor"` if `75 <= min < 90`, `"publish"` if `min >= 90` (where `min` is the lowest of all 5 axes).
     - `note`: `""` if `min >= 90`, otherwise a concise 3–8 word note naming the exact offending word/issue (NO verse rewrites).
  5. Write a JSON array of `{"v": 1, "noun_term": 96, "verb_choice": 95, "case_connector": 97, "readability": 96, "spiritual_language": 95, "band": "publish", "note": ""}` (one entry per verse `1..N`) to `dist_audit/sk<S>/stage_a1/scores/ch<CC>_te_scores.json` via `write_file`, and post `@coordinator [done]` with the chapter number and counts per band.
  ```

### 8C. Stage S — Reusable Sample Audit, Persistent Quality Ledger & Targeted Hardening (`Stage S1 → S3`, Model- & Quota-Agnostic)

- **Scope:** Reusable post-Stage-G quality audit and targeted hardening pass for sibling languages across all Skandhas (`Sk1–Sk12`). Designed to run anytime spare quota is available (Gemini 5-hour leftover, Gemini weekly leftover, or Claude weekly quota) without ever re-touching already-verified chapters.
- **Persistent Git-Tracked Quality Ledger (`metrics/sk<S>_ledger.json`):**
  - Maintained by `python scripts/21_sync_metrics_ledger.py --skandha <S>` (or `--all-skandhas`).
  - Backfills and locks `en`/`te` (`stage_a1_verified`) and all 14 Stage-G pivots (`stage_g3_verified`) automatically, and records per-chapter + per-śloka scores, `text_sha256` freshness hashes, and publish status for all 130 languages.
  - **Empirical *Bhakti Rasa* Publishability Rules:**
    - 🟢 **`book_print_ready` (`locked: true`):** `ch_avg >= 80` **AND** `ch_min >= 70` — locked; never re-processed unless `chapter_sha256` changes.
    - 🟡 **`publishable_polish`:** `75 <= ch_avg < 80` **AND** `ch_min >= 70` — safe on #1 Facts, #2 Respect/Honorifics, #3 Gender; optional lexical/register polish.
    - 🔴 **`non_publishable` (MUST FIX):** `ch_avg < 75` **OR** `ch_min < 70` (`Tier 1`: `ch_avg < 75`; `Tier 2`: `75–79` with `ch_min < 70`; `Tier 3`: `80+` with `ch_min < 70`).
- **3-Stage Loop (Asymmetric Model Split — Higher-Thinking Rater, Cost-Efficient Fixer):**
  1. **`Stage S1` — Top-10% Longest-Śloka 5-Axis Diagnostic Audit (`19_prepare_sample_audit.py` + `20_rollup_sample_audit.py`):** Samples the top 10% longest verses per chapter (rounded up, typically ~3–5 verses/ch) across all 128 non-EN/TE languages in 2 chapter halves (`H1` / `H2` on **`Gemini Helium (High)`** — small payload, deeper thinking catches subtle slips cheaply), then syncs results into `metrics/sk<S>_ledger.json` via `21_sync_metrics_ledger.py`.
  2. **`Stage S2` — Targeted Book-Print Hardening (`22_prepare_stage_s_hardening.py` + `23_apply_stage_s_hardening.py`):**
     - Bundles `non_publishable` chapters by `--group` (`regional-in`, `indian`, `global`, `all`) and `--tiers` (`1`, `2,3`, `1,2,3`), packing **strictly ONE language per worker** (~150–180 verses, typically **3–4 chapters, up to 5** for quality). Launch **1 worker per bundle (up to `130` parallel workers)** — never combine multiple languages or multiple bundles into one worker thread.
     - **Zero Cross-Language Contamination Design:** Passes verified `en_base.json` + Sanskrit `IAST` + current `<lang>_base.json` + Language Card + **5–6 exemplary verses from that SAME language's own best Skandha chapter** as Gold Anchor (**NEVER** passes sister-language pivots like `hi_base` to Devanagari siblings, and **NEVER** includes `colophon_translation`).
     - Workers (**`Gemini Helium (Medium)`**, `gemini-helium-medium`; if auto-rotated onto Claude on `429`, switch back to `gemini-helium-medium`) review *every* verse in each target chapter on the 5 Non-Negotiable Book-Print Checks (**#1 Devotional Facts, #2 Deity/Sage Honorifics, #3 Gender/Case Grammar, #4 Authentic Native Script/Orthography, #5 Sacred Devotional Register — zero secular/Urdu/bureaucratic leaks**) and emit a **sparse JSON patch** (`{"lang": "...", "chapters": {"chXX": {"chapter_title": "...", "chapter_intro": "...", "verses": {"v3_translation": "..."}}}}`) containing every verse that needs fixing.
     - `23_apply_stage_s_hardening.py --skandha <S> --wave <wave> --apply` validates hard bans, Indian Latin/paren purity, `(IAST)` anchor preservation, and colophon protection, applies patches to `src/jsons/`, logs to `dist_audit/sk<S>/stage_s/apply_log.json`, and is followed by `03_run_quality_gates.py --skandha <S> --all-chapters --all-langs --check-only`.
  3. **`Stage S3` — Targeted Post-Hardening Verification (`Gemini Helium (High)`):** Re-runs the Top-10% sample audit (~3–5 verses per targeted chapter) **only on hardened languages** using **`Gemini Helium (High)`** (higher thinking than the `S2` `gemini-helium-medium` fixer to prevent fixer/rater blind spots at minimal extra quota cost; optional cross-model `gemini-4-neon-medium` when weekly quota is comfortable) into `dist_audit/sk<S>/stage_s/verify_out/<lang>.json`, then runs `21_sync_metrics_ledger.py --skandha <S>` to verify lift to `85+` (`90+` overall) and lock verified chapters 🟢 `book_print_ready`, followed by Stage 3 rendering (`06`, `07`, `09`) and local `git commit` in both repos.
