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

## 2. English-Pivot Propagation Principle

- Whenever a doctrinal or semantic issue stems from `en_base.json` and propagates across languages, fix `en_base.json` first, apply manual curated edits to `te_base.json` (or user-curated files like `mni_base.json`), and run a targeted surgical propagation across the remaining languages rather than hot-patching one language only.

## 3. Telugu (`te_base.json`) House Style

- **No bracketed explanatory glosses** inside Telugu translations.
- **No em-dashes (`—`)** in Telugu prose and **no hyphens** inside Indian-script Sanskrit compounds.
- Preserve manually reviewed Telugu translations intact during global LLM propagation (`SKIP_CODES` must include `"en"` and `"te"`).

## 4. Prompting & Output Cleanliness Guardrails

- **Zero slash-separated glossary leaks (`" / "`):** When passing Language Card entries (such as `"A / B"`) to a translation or patch LLM, instruct it to choose **one** grammatically inflected native phrase and **never** leave `" / "` alternatives in prose.
- **Zero unprompted parenthetical glosses (`Gate 3b`):** When `en_base.json` has zero parentheses `()` in a field, instruct the LLM **never** to insert inline parentheticals such as `(Adhyāropa)`, `(tattvas)`, `(22)`, `(Kumāra)`, or `(Kali-yuga)`.
- **Low-resource & ban safety:** Verify outputs do not copy English reference phrases verbatim (`Gate 2`) or emit `global_hard_bans` (such as `"Lord"`).
- **Vertex AI model & protected scripts:** Use exact Vertex AI model `gemini-3.1-flash-lite` (not `gemini-3.1-flash-lite-preview`) on project `gcv1-505014`, location `global`. When touching `mni`, keep pure Manipuri numerals (e.g., `কুন-নিগী` for 22, `মরি` for four—not Hindi `চার`) and `হী` for boat.
