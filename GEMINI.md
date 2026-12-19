# Śrīmad Bhāgavatam Translation & Localization Rules

These invariants apply to all Skandhas, chapters, Language Cards (`config/language_cards/*.json`), English/Telugu base files, and cross-language propagation patches in `madhav-kalkiram-bhagavat-ji/`.

## 1. Dharmic & Philosophical Terminology Invariants

- **Reserve *Viśvarūpa* strictly for the Lord's Universal Form:** Never use *Viśvarūpa* (`విశ్వరూపము` / `विश्वरूप`) for the physical universe (*Viśva* / external visible universe) or the primeval/Supreme *Puruṣa*. Prefer `"this vast external universe"` / `"visible universe"` / `"primeval Puruṣa form"` in the English pivot so Sanskrit-rooted languages do not emit *Viśvarūpa*.
- **Causal Waters (`Kāraṇa-jala`):** Translate cosmic causal waters as `"causal waters of creation"` (or natural *Kāraṇa-jala* / *Pralaya-jala*), avoiding awkward literal *"world-waters"* (*Viśva-jala*).
- **Superimposition (`Adhyāropa`, Card Key #52):** For illusion/false appearance placed upon the Supreme or *Ātmā*, enforce philosophical *Adhyāropa* (`अध्यारोप` / `అధ్యారోపణ`)—never courtroom accusation/blaming words (`आरोप` / `ಆರೋಪ` / `ആരോപിക്കപ്പെട്ട`).
- **Divine Opulence (`Aiśvarya`, Card Key #51):** Render the Lord's *ṣaḍ-aiśvarya* as *Divine opulence / splendor / majesty*, never ordinary monetary *"wealth / money"*. **Never** add `"wealth"` to `global_hard_bans` (keep `Aiśvarya` concept-scoped).
- **Incarnation Agency (SOV Grammar Safety):** When Bhagavān assumes an incarnation (e.g., Emperor Pṛthu), write `"assumed the form of [Name]"` in English—never phrasing that reverses in SOV languages into *"accepted [Name]"* as a separate person.
- **Deluge Preservation:** For Matsya preserving Manu on deluge waters, prefer *"safely protected amid the vast deluge waters"*, not *"ferried across to another shore"*.
- **Sages & Enumerations:** Clarify bare `"Kumāras"` as `"the four Sanakādi Kumāra sages"`. Keep plural sage/Manu enumerations consistent (e.g., Telugu *Maharṣulu*, *Manuvulu*, not mixed *Maharṣulandaru*).

## 2. English-Pivot Generation & EN-Only Stage-1D Audit Principles

- **Follow Authentic Context (Śrīdhara Svāmī, Gītā Press, BBT):** Match the Sanskrit speaker–listener mood and devotional *rasa*. For example, routine didactic imperatives from a guru or narrator (`śṛṇu / nibodha`) read naturally as `"Hear attentively..."`, whereas genuine compassion or entreaty may naturally use `"please..."`. Preserve subtle devotional *rasa* nuances (such as *dṛḍha-māna* → `"composure and loving pride"`, not arrogant `"fixed pride"`).
- **Natural Deity & Non-Supreme Vocatives (`-deva / -devī`):** Reserve `Bhagavān` for the Supreme Lord. When Sanskrit addresses a deity or personified principle (e.g., Dharma, Indra, Agni, Vāyu, Kāla, Mṛtyu, Lakṣmī), prefer natural gender-appropriate forms (`Dharmadeva`, `Indradeva`, `Agnideva`, `Lakṣmīdevī`) — do **not** tack on extra reverential adjectives like `"worshipful"` unless the Sanskrit itself carries one in that context (and keep male deities clearly masculine in phrasing). For sages addressed as `bhagavan`, use context-appropriate natural vocatives (e.g., `"O sage"`, `"O Nārada"`, `"O revered sage"` when reverential in context).
- **130-Language Pivot Clarity:** Prefer universally clear Dharmic/natural English over Western mythological names (`Kāmadeva`, not `Cupid`), ambiguous raw homographs (`Indian kino trees`, not `āsana trees`), or literal calques that can mislead downstream translators.
- **English-Pivot Propagation Principle:** Whenever a doctrinal or semantic issue stems from `en_base.json` and propagates across languages, fix `en_base.json` first and run a targeted surgical propagation across all 129 other languages (including `te`) rather than hot-patching one language only.

## 3. Telugu (`te_base.json`) Parity + Human-Reader House Style

- Telugu follows the same **EN-Pivot Parity + Human-Reader Proofread** pipeline as the other 128 languages (free-hand natural devotional Telugu — **no** forced archaic Grānthika `-ఎను` verb chains).
- **4 Lean Telugu Principles** (synced with `config/proofreading_language_notes.json`):
  1. Respectful honorifics (`ఆయన / వారు / -ఆరు`) for the Lord, sages, devas, and noble kings — avoid casual `-ఆడు`.
  2. Natural gender-matched `-దేవుడు / -దేవా` for male deities (`ధర్మదేవుడు`, `ఇంద్రదేవా`, `మృత్యుదేవుడు`, `అగ్నిదేవుడు`) and `-దేవి / -దేవీ` for goddesses — avoid feminine `-దేవత` for male devas.
  3. Match speaker–listener mood for imperatives (`శ్రద్ధతో వినండి / ఆలకించండి` for routine narrator/guru instruction; reserve `దయచేసి` for genuine entreaty).
  4. Reserve `భగవాన్` for the Supreme Lord; for non-Supreme deities use natural `<Name>దేవా` / `<Name>దేవీ` (without adding extra `పూజ్యులైన` unless the Sanskrit context calls for it).
- **No bracketed explanatory glosses**, **no em-dashes (`—`)**, and **no hyphens** inside Indian-script Sanskrit compounds in Telugu prose.

## 4. Prompting & Output Cleanliness Guardrails

- **Zero slash-separated glossary leaks (`" / "`):** When passing Language Card entries (such as `"A / B"`) to a translation or patch LLM, instruct it to choose **one** grammatically inflected native phrase and **never** leave `" / "` alternatives in prose.
- **Zero unprompted parenthetical glosses (`Gate 3b`):** When `en_base.json` has zero parentheses `()` in a field, instruct the LLM **never** to insert inline parentheticals such as `(Adhyāropa)`, `(tattvas)`, `(22)`, `(Kumāra)`, or `(Kali-yuga)`.
- **Low-resource & ban safety:** Verify outputs do not copy English reference phrases verbatim (`Gate 2`) or emit `global_hard_bans` (such as `"Lord"`).
- **Vertex AI model & protected scripts:** Use exact Vertex AI model `gemini-3.1-flash-lite` (not `gemini-3.1-flash-lite-preview`) on project `gcv1-505014`, location `global`. When touching `mni`, keep pure Manipuri numerals (e.g., `কুন-নিগী` for 22, `মরি` for four—not Hindi `চার`) and `হী` for boat.

## 5. Official v2 "All-130-Flagship" Pipeline Architecture

- **Universal Non-Condensing / Surgical Preservation Rule (Applies to ALL Stages — `EN Trans`, `EN 1D`, `EN 1F`, `Lang Trans`, `Lang HR+FC`, `Lang Tiny 1F`):**
  - **Never condense, summarize, or compress** verses or merge crisp devotional sentences into shorter/telegraphic headlines.
  - **Surgical edits only:** Change *only* the exact phrase that has a factual, register, false-friend, or clarity issue — preserve the surrounding sentence structure, complete devotional verb clauses (e.g., `"We offer our respectful obeisances..."`, not clipped `"Obeisances to..."`), and the Sanskrit climax/closing cadence (e.g., *satyaṃ paraṃ dhīmahi* at the end of `Sk1 Ch01 v1`).
  - **`1F` Rejection Check:** Automatically reject or tweak any `1D` or `HR+FC` proposal that noticeably shortens, summarizes, or strips devotional warmth or closing lines.
- **Stage 1 (Golden English Pivot):**
  1. `EN (Trans)` — Generate `en_base.json` from Sanskrit/IAST (grounded in Śrīdhara Svāmī, Gītā Press, BBT, and Section 1–2 principles).
  2. `EN (1D)` — Fresh EN-only Fact-Checker & 130-Language Pivot Auditor outputs only flagged verses (surgical fixes only — zero condensing).
  3. `EN (1E)` — Zero-token Python word-level diff script.
  4. `EN (1F)` — Second-opinion triage (Fact & Readability 0–100 + Anti-Condensing check) on flagged EN cards only → Auto-Apply to `en_base.json`.
- **Stage 2 (All 129 Target Languages, including Telugu — 1 Language per Worker, Zero Micro-Rules):**
  1. `2A. Lang Trans` — **Native `<Language>` speaker first**, scholar of Sanskrit Śrīmad Bhāgavatam, and Pravacanakarta conveying authentic spiritual cadence. Reads **Golden `en_base.json` (`translate` ONLY — no Sanskrit block)** + `<lang>` Language Card + `proofreading_language_notes.json` (if present). Zero condensing, zero book-name bias (`BBT`/`Gītā Press`), zero grammar/honorific handcuffs.
  2. `2B. Lang Fact-Check (FC)` — Fresh **Sanskrit Śrīmad Bhāgavatam scholar first** (anchored in Śrīdhara Svāmī's traditional commentary), fluent native `<Language>` speaker, proficient in English. Audits Pass 2A draft strictly for factual/doctrinal accuracy against **Golden EN + Sanskrit/IAST** (surgical factual fixes only — never condenses or introduces heavy bookish compounds).
  3. `2C. Lang Human-Reader (HR)` — Fresh **Native `<Language>` speaker and daily reader of Sanskrit Śrīmad Bhāgavatam**, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Polishes Pass 2B output with a pure native ear against **Golden EN only** (no Sanskrit clutter), strictly preserving every fact, meaning, and full non-condensed devotional cadence.
- **Stage 3 (Verification & Publish):** `03_run_quality_gates.py --all-langs` (`130/130 PASS, 0 flagged`) → `06_render_chapter_html.py` → `07_sync_to_app.py` → `09_generate_bhagavatam_data_ts.py`.
- **Model Pinning:** Stage 1 Golden `en_base.json` generation runs strictly on `claude-opus-5-5-medium`; Stage 2 rollout / `HR+FC` / `1F` workers run on `gemini-4-neon-medium` (or `gemini-4-carbon-medium`).

## 6. Official Golden EN Base Claude Prompt (`claude-opus-5-5-medium` — Option B Canonical Sanskrit Merge)

Use this exact self-contained prompt on **`claude-opus-5-5-medium`** (`1` chapter per worker). Pre-built canonical Devanagari + IAST live in `src/sanskrit_raw/sk<S>/ch<CC>_transliterate.json` (generated via `scripts/00b_fetch_sanskrit_shlokas.py` + `indic_transliteration`). Claude writes **ONLY `"meta"` + `"translate"`** (~65% fewer output tokens, zero Sanskrit memory typos), and `scripts/01b_merge_claude_en.py` validates and merges `"transliterate"` into `src/jsons/sk<S>/ch<CC>/en_base.json`:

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

## 7. Surgical Quality-Upgrade Pipeline for Existing Chapters (`Stage 1A / 1B / 2 / 3`)

Never regenerate existing Claude Opus `en_base.json` chapters from scratch on non-Opus models. Instead, upgrade existing Skandhas (`Sk1–Sk6`, `Sk7 Ch01–06`) through exact-substring surgical JSON patches (`str.replace(target, replacement, 1)`):

1. **Stage 1A — English Pivot Audit (`gemini-4-carbon-medium`, `1` chapter/worker + Manual Coordinator Vetting):**
   - Audits `en_base.json` (`translate` against `transliterate` + Śrīdhara Svāmī context + Sections 1–2 invariants) for factual/speaker/number mismatches, unexplained commentary counts, doctrinal/word-sense pivot hazards (`Dharma` vs `"religion"`, `"supreme abode"` vs `"heavenly abode"`, `"slow in understanding"` vs `"misguided"`, `"wondrous deeds beyond human power"`, unprompted epithets), and formatting invariants.
   - **Coordinator Vetting Gate:** The Coordinator manually reviews every proposed `en_base.json` patch before applying, preserving Claude Opus's crisp 1–2 clause cadence untouched everywhere else.
2. **Stage 1B — Surgical EN-Diff Propagation (`gemini-4-neon-medium`, `24–32` parallel workers, `1` lang × `1` ch/worker):**
   - Passes ONLY changed keys (`{old_en, new_en, current_lang}`) + `<lang>.json` card (**zero Sanskrit/IAST block**). Updates only the changed phrase/sentence in each target language.
3. **Stage 2 — Thorough Native Spiritual Reader (`gemini-4-neon-medium`, `24–32` parallel workers, `1` lang × `1` ch/worker):**
   - Clear-voiced spiritual narrator & literary editor reads `translate` content keys ONLY (**zero Sanskrit/IAST block**) alongside `en_translate_only.json`, `<lang>.json`, and `proofreading_language_notes.json`.
   - Prompt must instruct: *"thoroughly check every single verse from start to finish and **flag every genuine issue**"* across: (a) pivot fidelity, colophon chapter numbers, & contextual word-sense; (b) dignified spiritual register & polite honorifics; (c) assimilated literary diction (eliminating raw unassimilated Sanskrit visarga/false-friend leaks & broken idioms); (d) script/orthography hygiene (preserving first-mention `(IAST)` anchors in `non_indian_non_latin_iast` scripts).
4. **Immediate Quality Gates & Web-App Publish:**
   - Run `scripts/03_run_quality_gates.py --skandha <S> --chapter <C> --all-langs` (`130/130 PASS, 0 flagged`), then immediately render & publish (`06_render_chapter_html.py` → `07_sync_to_app.py` → `09_generate_bhagavatam_data_ts.py`) without waiting for Stage 3.
5. **Stage 3 — Post-Skandha Automated Diff Legitimacy Audit:**
   - After the Skandha is published, run automated diff-legitimacy verification over logged applied patches (`applied_log.json`) to confirm zero accidental meaning regressions or condensations.

## 8. Locked Sk7–Sk12 Production Pipeline (`1A → 1B → 1C → 2A → 2B Blind Native-Ear → 3`)

Official end-to-end architecture for all new Skandhas (`Sk7 Ch07+` through `Sk12`) and for redoing Blind Native-Ear polish on `Sk1–Sk6`:

1. **Stage 1A — Golden English Generation (`claude-opus-5-5-medium`, `1` ch/worker):**
   - Generate `en_base.json` using Section 6 verbatim. Run zero-token Python schema/format verification (`meta`, verse count, zero `()`/`—`/`" / "`/`*`, valid 2-number ASCII `chapter_badge`).
   - **Never run a stylistic/native-ear rewrite on `en_base.json`** — preserve Claude Opus's spiritual English cadence intact.
2. **Stage 1B — Deep EN Fact-Check & 130-Language Pivot Pitfall Audit (`gemini-4-carbon-medium`, `1` ch/worker + Coordinator Vetting):**
   - Audits `en_base.json` (`translate` vs `transliterate` Sanskrit/IAST + Śrīdhara Svāmī / Gītā Press / BBT + Sections 1–2 invariants) for doctrinal/factual accuracy, speaker cues, numbers/ordinals, and 130-language pivot hazards.
   - Emits exact-substring surgical patches (`count == 1`, zero stylistic rewrites); Coordinator vets and applies.
3. **Stage 1C — Minor Fact Deviations Sweep (`gemini-4-neon-medium`, `1` ch/worker + Coordinator Vetting):**
   - Lightweight second-opinion factual sweep on `en_base.json` after Stage 1B to catch any remaining minor factual/number/speaker deviations via exact-substring surgical patches (zero stylistic rewrites).
   - **Verbatim Worker Prompt:**
     ```markdown
     Stage 1C Minor Fact Deviations Sweep — Sk<S> Ch<CC> `en_base.json`.

     1. Read `src/jsons/sk<S>/ch<CC>/en_base.json` (both `translate` and `transliterate` Sanskrit/IAST) and Sections 1–2 of `GEMINI.md`. Do NOT modify `src/jsons/`.
     2. Role: Strict Sanskrit Śrīmad Bhāgavatam Fact-Checker (grounded in Śrīdhara Svāmī, Gītā Press, and BBT).
     3. This chapter has already been translated and fact-checked. If there are NO genuine factual deviations, return an empty list `[]` — do NOT invent issues or suggest stylistic, cadence, or synonym edits.
     4. Flag ONLY objective factual deviations against the Sanskrit/IAST: wrong speaker (`uvāca`), wrong or dropped number/ordinal/proper name, inverted subject/object, omitted or contradicted Sanskrit meaning, or clear doctrinal/Section 1–2 violation.
     5. Write valid JSON to `<output_patch_path>` as a JSON array of `{"key", "target", "replacement", "reason"}` objects (`[]` if clean), and post `@coordinator [done]` with the exact count.
     ```
4. **Stage 2A — 129-Language Translation (`gemini-4-neon-medium`, `1` lang × `2` ch/worker):**
   - Each worker translates **1 language × 2 chapters** from verified `en_translate_only.json` (**NO `transliterate` block**) + `config/language_cards/<lang>.json` (+ `proofreading_language_notes.json` if present).
   - Inject deterministic UI chrome, `chapter_badge` (strict 2-number ASCII), and canonical `colophon_translation` (`config/colophon_templates.json` / `11_apply_colophon_templates.py`) via Python so Gates 11–12 pass on the first try.
5. **Stage 2B — Pure Blind Native-Ear Polish (`gemini-4-neon-medium`, `1` lang × `1` ch/worker, ALL 129 Non-EN Languages):**
   - **Strictly BLIND:** Fresh worker receives ONLY pre-extracted `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` for **1 language × 1 chapter** + `config/language_cards/<lang>.json` (**ZERO `en_base.json`**, **ZERO `transliterate`**, **ZERO cross-language or multi-chapter batching**).
   - **Validated Python Applier + Permanent Audit Log:** Exact-substring `count == 1`, zero `—`, zero `" / "`, zero unpermitted `()`, zero `global_hard_bans`, sentence-level `>=35%` shrink flagged for manual audit review (applied, not omitted). Log every applied patch to `dist_audit/sk<S>/native_ear_audit_log.json`.
   - **Verbatim Worker Prompt (Single Source of Truth):**
     ```markdown
     Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

     Read ONLY your pre-extracted clean native file (`chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>, plus `config/language_cards/<lang>.json`. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

     You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

     Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
     ```
6. **Stage 3 — Deterministic Gates 1–12, Publish, Backup & Post-Skandha Diff Audit:**
   - Run `scripts/03_run_quality_gates.py --skandha <S> --all-langs` (`130/130 PASS, 0 flagged`) → `06_render_chapter_html.py --skandha <S> --all-langs` → `07_sync_to_app.py` → `09_generate_bhagavatam_data_ts.py` → local `git commit` backup per Skandha.
   - After the Skandha finishes, run a lightweight diff-only audit over `dist_audit/sk<S>/native_ear_audit_log.json` to verify zero Abrahamic drift or Sanātana Dharma term dilution.
7. **Swarm Operational Guardrails:**
   - Hard stop launching new waves at **5% remaining weekly quota** (reserve buffer before ~3% 429 throttling).
   - Always `kill` finished workers immediately; keep concurrency at **16–24 active workers** on fresh quota (drop to **4–8** if any 429 occurs), and use **1 fresh chat window per Skandha**.
8. **TODO (Before Launching Sk7 Ch07+):**
   - Review and lock verbatim prompt templates for **Stage 1B** and **Stage 2A** (Stage 1A is locked in Section 6; Stage 1C in Section 8.3; Stage 2B in Section 8.5).

## 9. Locked Sk1–Sk6 Blind Native-Ear Polish Rollout Plan

- **Skip EN Fact-Check on Sk1–Sk6:** Leave existing Golden `en_base.json` untouched across `Sk1–Sk6` to avoid over-correction and unnecessary 129-language diff churn.
- **Scope & Granularity:** Run **Stage 2B Pure Blind Native-Ear Polish** (verbatim prompt & applier from Section 8.5) across **all 129 non-EN languages** for `Sk1–Sk6` (`138` chapters total: Sk1=19, Sk2=10, Sk3=33, Sk4=31, Sk5=26, Sk6=19).
- **Execution Order:** Proceed Skandha-by-Skandha (`Sk1 → Sk2 → Sk3 → Sk4 → Sk5 → Sk6`) with **1 fresh chat window per Skandha** and **16–24 active workers** on fresh quota (Section 8.7; drop to **4–8** if any 429 occurs, hard stop at **5% remaining quota**), publishing each Skandha immediately upon completion (Section 8.6), before transitioning into `Sk7 Ch07+` through `Sk12` (Section 8).

## 10. Optimized Stage 2B Execution Plan (Single-File Bundler, Optimization of Section 8.5)

*(Keeps Section 8 & Section 9 intact as the baseline reference. Implements the same `1 lang × 1 ch/worker` Blind Native-Ear logic from Section 8.5 with ~30–40% token/turn savings.)*

1. **Pre-Clean & Bundle (`scripts/04a_prep_blind_native_ear.py` — Zero LLM Tokens):**
   - Run `python scripts/11_apply_colophon_templates.py --skandha <S>` first so workers never waste patch slots on colophons.
   - Run `python scripts/04a_prep_blind_native_ear.py --skandha <S> --all-chapters` to generate one compact UTF-8 text bundle per `(chapter, lang)` in `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt`.
   - Each bundle contains the **full verbatim `config/language_cards/<lang>.json`** (minified via `separators=(",", ":")` with all keys, `core_sacred_glossary`, `global_hard_bans`, and `script_group` intact) plus `chapter_title`, `chapter_intro`, and `v1_translation..vN_translation` as plain lines (zero `en_base.json`, zero `transliterate`, zero verse-JSON escaping). **Quality parity with Section 8.5 is mandatory; never trim the language card.**
2. **2-Turn Worker Execution (`gemini-4-neon-medium`, `1 lang × 1 ch/worker`, `16–24` active workers):**
   - Worker performs **1 `read_file`** on `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` → **1 `write_file`** of `{"ch<CC>": [{"key", "target", "replacement", "reason"}]}` → `post_message` (`@coordinator [done]`).
   - **No worker shell validation** (`run_command` skipped inside workers; central applier handles all checks).
   - **Verbatim Optimized Worker Prompt (Single Source of Truth):**
     ```markdown
     Assigned slice: Sk<S> Ch<CC> for `<Language>` (`<lang>`).

     Read ONLY your pre-extracted bundle `dist_audit/sk<S>/blind_prep/ch<CC>/<lang>.txt` (language card + `chapter_title`, `chapter_intro`, `v1_translation..vN_translation`) for Ch<CC>. Do NOT read `en_base.json` or `src/jsons/`, and do NOT modify `src/jsons/`.

     You are a native `<Language>` speaker and daily reader of Śrīmad Bhāgavatam, fluent in everyday `<Language>`, conveying authentic spiritual cadence. Read every clause of every verse to the end and flag genuine native-ear defects (unnatural calques, awkward verb-noun pairings, stiff/bureaucratic wording, broken grammar, or honorific/deity-gender breaks) as exact-substring surgical patches (`count == 1`, ZERO `—`, ZERO `" / "`, ZERO unpermitted `()`, ZERO `global_hard_bans`), without rewriting clean verses, condensing (sentence-level <35% shrink), or replacing modern devotional phrasing with stiff archaisms.

     Write valid JSON to `<output_patch_path>` (`{"ch<CC>": [{"key", "target", "replacement", "reason"}]}`; keep `"reason"` concise at 3–6 words) and post `@coordinator [done]` with the patch count. Call `write_file` and `post_message` in the same turn.
     ```
3. **Central Guarded Apply & Audit Log (`scripts/04b_apply_blind_native_ear.py`):**
   - Run `python scripts/04b_apply_blind_native_ear.py --skandha <S> --patch-dir <dir>` to enforce `count == 1`, zero `—`/`" / "`/`...`/`*`, zero unpermitted `()`, zero `global_hard_bans`, and zero Latin in Indian scripts; flag any sentence-level `>=35%` shrink for manual audit review (applied, not omitted); apply patches to `src/jsons/`, and append every applied patch to `dist_audit/sk<S>/native_ear_audit_log.json`.
   - Finish with Section 8.6 (Gates 1–12 `130/130 PASS` → render → sync → `bhagavatam-languages.data.ts` → local `git commit` → diff audit).
4. **Execution Pacing & 10-Chapter Checkpoints:**
   - Baseline `1 lang × 1 ch` across 129 languages was **~25–28% per 19-ch Skandha** (~3+ Skandhas/week). Because the bundle keeps the full language card (zero quality drop), savings come only from fewer worker turns and no verse-JSON escaping: **estimated ~5–15% (UNVERIFIED, measure on first slices)**, i.e. **~22–26% per 19-ch Skandha, ~3–4 Skandhas/week**.
   - **10-Chapter Checkpoint Rule:** Pause every **10 chapters** (after all active workers finish and are `kill`ed), run `04b_apply_blind_native_ear.py` + `03_run_quality_gates.py` (`130/130 PASS`), make a **local `git commit`**, and wait for the user's `/compact` before resuming the next 10 chapters. Use a **fresh chat window per Skandha**.
   - Complete as much as possible per weekly quota, proceeding Skandha-by-Skandha and hard-stopping new waves at **5% remaining quota** (Section 8.7).

