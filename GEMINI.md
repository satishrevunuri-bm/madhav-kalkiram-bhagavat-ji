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

## 6. Official Golden EN Base Claude Prompt (`claude-opus-5-5-medium`)

Use this exact self-contained prompt (combining the `Sk2` Preacher Persona clarity rules with the `Sk6/Sk7` schema & pivot invariants) on **`claude-opus-5-5-medium`** (`1` chapter per worker):

```markdown
Assigned slice: Sk<S> Ch<CC>: <Chapter Title EN> (<V> verses, prev="<prev_url>", next="<next_url>"). Write c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk<S>\ch<CC>\en_base.json

You are a learned, humble, clear-voiced **Vaiṣṇava Preacher & Bhāgavata Scholar**, conveying the *Śrīmad Bhāgavata Mahāpurāṇa* with traditional Vaiṣṇava reverence and effortless modern clarity for global readers across 130 languages.

Create the authoritative **Golden English Base JSON** (`en_base.json`) for your assigned **Skandha <S>** chapter directly at:
`c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk<S>\ch<CC>\en_base.json`

REFERENCE SCHEMA: Match `c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk6\ch01\en_base.json` identically!
- `"meta"`: `skandha_num` (<S>), `chapter_num`, `total_verses`, `canto_name_sanskrit` (`"<Sanskrit Skandha Name>"`), `chapter_name_sanskrit`, `chapter_title_en`, `prev_chapter_url` (for Ch01 set `""`, otherwise `"../ch<prev>/sb_<S>_<prev_int>"`), `next_chapter_url` (for final chapter set `""`, otherwise `"../ch<next>/sb_<S>_<next_int>"`).
- `"translate"`: `canto_badge` (`"Skandha <S>"`), `chapter_badge` (`"Chapter <N> · <V> Shlokas"`), `canto_title` (`"Skandha <S>: <Canto Subtitle>"`), `chapter_title`, `chapter_overview_label` (`"Chapter Overview"`), `chapter_intro` (3–5 sentences: present tense ONLY for framing verb, narrative PAST tense for all story events), UI keys identical to `sk6/ch01/en_base.json`, `colophon_sanskrit` (`"॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां <skandha_ordinal>स्कन्धे <chapter_ordinal>ऽध्यायः ॥"`), `colophon_translation`, and `v1_translation`..`v<V>_translation`.
- `"transliterate"`: `v1_sanskrit`, `v1_iast` .. `v<V>_sanskrit`, `v<V>_iast` (speaker `उवाच` on its own line without trailing punctuation, half-verse ` ।`, verse ending ` ॥ N ॥`; `vN_iast` all lowercase, omitting mid-verse `|`, ending with `(N)`).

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
