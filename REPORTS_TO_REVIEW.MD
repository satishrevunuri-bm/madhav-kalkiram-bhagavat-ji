# Skandha 5 Publishing Readiness & Book-Print Parity Report (`REPORTS_TO_REVIEW.MD`)

> **Date:** 2026-12-30  
> **Scope:** Independent 3-auditor editorial sample of **Skandha 5** (`ch05` philosophical/Stage-2B-done, `ch18` devotional prayer/Stage-2B-done, `ch24` cosmology+devotion/Stage-2B-skipped) across **all 14 flagship pivots + 13 representative siblings** + Stage A1 baselines (`en`, `te`, `kn`).  
> **Purpose:** Reference log to revisit after Skandha 12 completion for final cross-Canto polish.

---

## Executive Summary

* **Online Publishing (14 Flagship Pivots):** **14 / 14 are Online Publish-Ready** (avg **91.6 / 100**).
* **Book-Print Parity (vs. EN/TE Gold Standard = 100%):**
  * **14 Pivots average ~89.2% parity** — **6 are Book-Print Ready today** (`ru, bn, es, hi, th, ta`), **4 are Near Book-Print** (`ja, de, mr, id`), and **4 need minor print copy-editing** (`tr, ar, zh, sw`).
  * **13 Siblings average ~82.9 Online / ~78.4% Print Parity** — an average **~9–11 pt gap** behind their pivots (**3** Near Book-Print, **5** Online-Ready with minor polish, **5** with specific missionary/lexical leaks worth revisiting post-Sk12).
* **Root Cause of Sibling Lag:** Siblings only receive targeted Stage G4 updates for verses flagged as `< 75` in their family's pivot (`17_prepare_global_family_bundles.py`), so sibling-specific defects (e.g., `vi` `Đức Chúa`, `yo` `àwọn ẹ̀mí èṣù`, `uz` `Rabbimiz`, `nl` `aanbiddelijke halfgod`, `fa` `کارهای ثمربخش`, `gu` `ઓફર કરી`) that occur on verses where the *pivot* scored ≥ 75 are never surfaced to Stage G4.

---

## Master 14-Family Parity Scorecard

*(Stage A1 Baselines: **`te` = 97 Online / 100% Print Parity** [Book-Print Ready]; `kn` = 89 Online / 88% Print Parity [Online Publish-Ready — Near Book-Print])*

| # | Family | Pivot | Online / Print % | Pivot Verdict | Sibling | Online / Print % | Sibling Verdict | Gap | `ch24` (No 2B) Drop? |
|---:|---|---|---:|---|---|---:|---|---:|---|
| 1 | Romance | `es` | **95 / 93%** | Book-Print Ready | `fr` | **92 / 88%** | Near Book-Print | 3–5 | `es`: minimal · `fr`: mild |
| 2 | Germanic / W&N Eur | `de` | **92 / 89%** | Near Book-Print | `nl` | **81 / 76%** | Needs Review | 11–13 | `de`: mild · `nl`: noticeable |
| 3 | Slavic / E Eur | `ru` | **96 / 95%** | Book-Print Ready | `pl` | **92 / 89%** | Near Book-Print | 4–6 | `ru`: none · `pl`: very slight |
| 4 | Arabic / Iranian | `ar` | **88 / 84%** | Minor Polish | `fa` | **82 / 78%** | Needs Review | 6 | Clear drop in both |
| 5 | Turkic / Mongolic | `tr` | **89 / 85%** | Minor Polish | `uz` | **79 / 74%** | Needs Review | 10–11 | `tr`: moderate · `uz`: severe |
| 6 | Austronesian | `id` | **91 / 88%** | Near Book-Print | `fil` | **79 / 72%** | Minor Polish | 12–16 | `id`: epithet drop · `fil`: mild |
| 7 | Mainland SE Asia | `th` | **94 / 92%** | Book-Print Ready | `vi` | **76 / 68%** | Needs Review | 18–24 | `th`: minimal · `vi`: sharp |
| 8 | Japanese & Korean | `ja` | **93 / 90%** | Near Book-Print | `ko` | **82 / 76%** | Minor Polish | 11–14 | `ja`: none · `ko`: clear drop |
| 9 | Chinese *(solo)* | `zh` | **89 / 84%** | Minor Polish | — | — | — | — | Prose steady; name drift |
| 10 | Sub-Saharan African | `sw` | **85 / 80%** | Minor Polish | `yo` | **75 / 67%** | Needs Review | 10–13 | `sw`: minimal · `yo`: clear drop |
| 11 | North Indo-Aryan | `hi` | **94 / 93%** | Book-Print Ready | `pa` | **82 / 80%** | Minor Polish | 12–13 | `hi`: none · `pa`: mild-mod |
| 12 | East Indian | `bn` | **95 / 94%** | Book-Print Ready | `or` | **86 / 85%** | Near Book-Print | 8–9 | `bn`: none · `or`: negligible |
| 13 | West Indian | `mr` | **90 / 89%** | Near Book-Print | `gu` | **84 / 82%** | Minor Polish | 6–7 | `mr`: none · `gu`: clear drop |
| 14 | South Dravidian | `ta` | **92 / 91%** | Book-Print Ready | `ml` | **85 / 83%** | Minor Polish | 7–8 | `ta`: none · `ml`: clear drop |

---

## Detailed Blemishes to Revisit Post-Sk12

### 1. Abrahamic / Missionary Lexical Leakage
* `vi`: `"Đức Chúa"` (Catholic "Lord") in `ch18`/`ch24` (clashing with `Đức Tối Cao` in `ch05`)
* `yo`: `"àwọn ẹ̀mí èṣù"` (missionary "spirits of Èṣù" for *asuras*) & `"ìdáǹdè"` (evangelical "redemption") in `ch24`
* `uz`: 4-way Lord epithet drift (`Hazrat` → `Oliy Rab` → `Parvardigor` → Islamic `"Rabbimiz"` = "Our Lord" in `ch24`)
* `zh`: `"上主"` (Christian "Lord") in `ch18 v12` (clashing with `至尊主`)
* `fil`: `"hindi nilikha"` (creationist framing in `ch05 intro`), `"mga demonyo"`, `"langit"`, untranslated `"demigod"` (`ch05 v18`)

### 2. Concrete Meaning / Register Slips
* `fa` (`ch18 v8`): `"کارهای ثمربخش"` = "productive/beneficial works" (inverts *kāmya-karma* / fruitive desires); `"فداییان"` for devotees (`ch05 intro`)
* `nl` (`ch05`): `"aanbiddelijke halfgod"` ("cute/adorable demigod") & `"goddelijke soberheid"` ("frugality" for *tapas*)
* `ko` (`ch18 v8`): `"어금니"` ("molars" instead of fangs `송곳니`); `ch24` speech-level clash (`-습니다` vs `-다`)
* `gu` (`ch24 v25`): English loanword `"ઓફર કરી"` ("offered")
* `ml` (`ch24 v25`): `"യഥാർത്ഥ താല്പര്യം"` ("preference" instead of `ഹിതം`/`ശ്രേയസ്സ്`) + honorific drop (`അവിടുന്ന്` → `അദ്ദേഹം`)
* `vi` (`ch24 v25`): `"đã ban tặng"` ("bestowed" instead of "offered") + `"khất thực ông"` (`ch24 v23`)
* `kn` (A1C reference): non-honorific singular masculine for Lord (`ಭಗವಂತನು ಬೋಧಿಸಿದನು`, `ಅವನು`) causing pronoun ambiguity in `ch24 v23`
* `sw`: English `-s` plurals (`"Devas wote"`, `"Asuras na nyoka"`)

### 3. Cross-Chapter Transliteration & Epithet Drift (Especially in `ch24` Where Stage 2B Was Skipped)
* `zh`: `苏卡戴瓦` → `苏卡德瓦`; `纳拉辛哈提婆` → `那罗辛哈德瓦主`
* `ar`: `نرسيمهاديفا` → `نريسمهاديفا` (transposed letters); `غوسوامي` → `غوسفامي`
* `ko`: `느리싱하데바` → `느리심하데바`
* `id`: `Śrī Bhagavān` (`ch18`) → `Tuhan` (`ch24`)
* `ja`: Polite `desu/masu` in `ch18 v12` vs plain literary `da/de aru` in `ch05`/`ch24`

### 4. Mechanical `"please"` ×3–4 Calques in Prayers (`ch18 v8`)
* Observed in `tr` (4× `lütfen`), `mr` (3× `कृपया`), `gu` (3× `કૃપા કરીને`), `pa` (3× `ਕਿਰਪਾ ਕਰਕੇ`), `de` (3× `bitte`), `fil` (3× `mangyaring`), `yo` (3× `jọ̀wọ́`).
* Gold benchmarks for native liturgical imperatives: `te`, `ru`, `hi`, `bn`, `ta`, `ja`, `ml`, `uz`.
