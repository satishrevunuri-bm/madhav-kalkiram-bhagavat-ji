# -*- coding: utf-8 -*-
"""
build_master_language_remediations.py
Builds the unified, highly calibrated config/language_remediations.json
covering all 130 official languages from languages.json, enriching rules from
languages-rule-book.json with Chapter 1 empirical audit findings.
"""

import json
from pathlib import Path

CONFIG_DIR = Path("madhav-kalkiram-bhagavat-ji/config")
LANGUAGES_FILE = CONFIG_DIR / "languages.json"
RULEBOOK_FILE = CONFIG_DIR / "languages-rule-book.json"
OUTPUT_FILE = CONFIG_DIR / "language_remediations.json"

with open(LANGUAGES_FILE, "r", encoding="utf-8") as f:
    langs_data = json.load(f)

official_langs = {x["code"]: x["name"] for x in langs_data} if isinstance(langs_data, list) else langs_data

with open(RULEBOOK_FILE, "r", encoding="utf-8") as f:
    rulebook = json.load(f)

# Master remediations dictionary
remediations = {}

# Script purity note to append for all Indic / non-Latin scripts
INDIC_SCRIPT_PURITY_NOTE = "\n- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)' or '(Śrī Kṛṣṇa)') into translation fields. Keep Sanskrit names purely in native script."

# 1. Process all official languages
for code, name in official_langs.items():
    if code == "en":
        remediations[code] = "ENGLISH GOLD STANDARD SOURCE REFERENCE."
        continue

    # Map aliases
    rule_key = code
    if code == "zh":
        rule_key = "zh-CN"
    elif code == "ckb":
        rule_key = "ku-arab"
    elif code == "ku-Latn":
        rule_key = "ku"

    base_rule = rulebook.get(rule_key, "")

    # Add custom enhancements for specific languages based on Chapter 1 empirical audit
    if code == "af":
        base_rule = (
            "AFRIKAANS LITERARY & THEOLOGICAL PRECISION:\n"
            "- V2 Word Order: In subordinate clause constructions with 'het', ensure proper verb-second ordering ('Nadat dit ... gevloei het, het dit ... verkry').\n"
            "- Theological Terms: Translate 'līlā' as 'goddelike spel' or 'goddelike dade' (NEVER 'tydverdryf' or 'stokperdjie').\n"
            "- Avoid Irony Calques: Translate 'blessed with a short lifespan' as 'toegedeel met slegs 'n kort lewensduur' or 'het slegs 'n kort lewe' (NOT 'geseënd').\n"
            "- Idiom: Use 'Vertel ons asseblief' for 'Pray tell us'."
        )
    elif code == "fil":
        base_rule = (
            "FILIPINO LITERARY & THEOLOGICAL PRECISION:\n"
            "- Avoid Irony Calques: Translate 'blessed with a short lifespan' as 'mayroon lamang maikling buhay' (NEVER 'pinagpala').\n"
            "- English Loanwords: Translate 'Providence' as 'Banal na Kalooban' (NEVER English 'Probidensya').\n"
            "- Sacred Deeds: Translate 'līlā' as 'mga banal na gawain' or 'mga banal na lila' (NEVER 'libangan')."
        )
    elif code == "ckb":
        base_rule = (
            "KURDISH SORANI (سۆرانی) LITERARY & THEOLOGICAL PRECISION:\n"
            "- Sages Title: Translate 'wise sages/ṛṣis' as 'حەکیمەکان' or 'دانا مەزنەکان' (NEVER 'موقەدەسەکان' which means sacred relics!).\n"
            "- Theological Terms: Translate 'elixir/nectar' as 'شەرابە نەمرییەکەی' or 'ئەكسیر' (NEVER raw Latin 'elixir').\n"
            "- Avoid Irony Calques: Translate 'blessed with a short life' as 'خاوەنی تەمەنێکی کورتن' (remove 'موبارەککراو')."
        )
    elif code == "ku-Latn":
        base_rule = (
            "KURDISH KURMANJI (LATIN) LITERARY & THEOLOGICAL PRECISION:\n"
            "- Transcendental: Translate 'transcendental' as 'der-cîhanî' (NEVER raw English 'transendental').\n"
            "- Providence: Translate 'Providence' as 'Qedera Xwedayî' or 'Parastina Xwedê'.\n"
            "- Sages: Translate 'seers/ṛṣis' as 'bînerên zana' or 'rîşî'."
        )
    elif code == "bo":
        base_rule = (
            "TIBETAN (བོད་ཡིག) THEOLOGICAL & SCRIPTURAL PRECISION:\n"
            "- Divine Title: Translate 'Bhagavān' as 'བཅོམ་ལྡན་འདས་' (NEVER 'དེ་བཞིན་གཤེགས་པ་' which specifically means Tathāgata).\n"
            "- Sacred Lexicon: Translate 'Vedas' as 'དམ་པའི་རིག་བྱེད་' (sacred knowledge, not secret). Translate 'līlā' as 'དམ་པའི་རྩེད་འཇོ་' or 'འཕྲུལ་འཁོར'.\n"
            "- Pure Tibetan: Do NOT insert Roman Latin IAST parentheses into translation fields."
        )
    elif code == "lus":
        base_rule = (
            "MIZO THEOLOGICAL & LITERARY PRECISION:\n"
            "- Cosmic Illusion: Translate 'cosmic illusion' as 'mithmuh dawt' or 'khawvel dawt' (NEVER simple lies).\n"
            "- Divine Abode: Translate 'transcendental abode' as 'chenna hmun thianghlim' or 'pâwnlam chenna hmun'.\n"
            "- Lifespan: Translate 'blessed with a short lifespan' as 'dam chhung tawi te chauh an nei' (avoid blessing calque)."
        )
    elif code == "te":
        # Keep our verified Telugu rule with the newly approved 'విన్నవించిరి'
        base_rule = (
            "TELUGU LITERARY & THEOLOGICAL PRECISION:\n"
            "- Register Uniformity: Maintain a consistent elevated literary-devotional register using classical verb endings "
            "('-ను', '-రి', '-దురు', e.g., 'ప్రకటించును', 'వెల్లడించును', 'నిర్దేశించును') across ALL verses. Do NOT mix in colloquial spoken endings ('-తుంది', '-తాయి').\n"
            "- Inquiries: When sages pose questions to the guru, use 'ప్రశ్నలను విన్నవించిరి' or 'ప్రశ్నలను అడిగిరి' (NEVER stiff 'సమర్పించిరి').\n"
            "- Honorific Consistency: Address Śrīla Sūta Gosvāmī consistently in respectful plural ('మీరు', 'చెప్పండి', 'వివరించండి').\n"
            "- Idiom & Terms: Translate 'unconditional good' (ekāntataḥ śreyas) as 'నిరుపాధికమైన పరమ శ్రేయస్సు' (NEVER legalistic 'షరతులు లేని'). "
            "For 'tastes sweet', use 'మధురముగా ఆస్వాదించబడును'.\n"
            "- Sacred Guardrails: Use 'దివ్య గంగానది' for Gaṅgā, 'సాక్షాత్ పరబ్రహ్మ' for 'Satyam Param' (NEVER 'వ్యక్తిగత')."
        )
    elif code == "lb":
        # Add the famous Salbei catch
        base_rule += "\n- Sages: Translate 'sage/seer' as 'Weise' (NEVER 'Salbei' which is the cooking herb sage!)."
    elif code == "doi":
        # Add the famous mallen catch
        base_rule += "\n- Impurities: Translate 'impurities' (mala) as 'अशुद्धियें' (NEVER 'मल्लें' which means wrestlers!)."
    elif code == "ro":
        # Add the auto-efervescent catch
        base_rule += "\n- Self-Effulgent (svarāṭ): Translate as 'auto-strălucitor' (NEVER 'auto-efervescent' which means fizzy soda!)."
    elif code == "he":
        # Add the leelas catch
        base_rule += "\n- Pastimes (līlās): Translate as 'מעשי השעשועים' or 'מעשי הקודש' (NEVER 'הלילות' which means nights!)."
    elif code == "sw":
        # Add the prophet catch
        base_rule += "\n- Vedic Sages: Translate 'sages/ṛṣis' as 'Wenye Hekima' (NEVER Abrahamic 'Manabii' = prophets!)."
    elif code == "mni":
        # Add the Devaki womb catch
        base_rule += "\n- Womb of Devakī: Translate as 'গর্ভদা' (NEVER 'পোত্থোকতা' = product of Devaki!)."

    # Enforce native script purity for all Indic/Brahmic/Arabic/Asian scripts
    non_latin_codes = {
        "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
        "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
        "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "bo", "kok", "brx", "mni",
        "si", "ne", "sat", "ur", "ks", "sd", "ar", "fa", "ckb", "ps", "he", "yi",
        "am", "my", "lo", "ka", "hy", "zh", "ja", "ko", "th"
    }
    if code in non_latin_codes:
        if "SCRIPT PURITY" not in base_rule and "pure" not in base_rule.lower():
            base_rule += INDIC_SCRIPT_PURITY_NOTE

    remediations[code] = base_rule.strip()

print(f"Total languages with tailored remediations: {len(remediations)}")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(remediations, f, ensure_ascii=False, indent=2)

print(f"Saved master language remediations to: {OUTPUT_FILE}")
