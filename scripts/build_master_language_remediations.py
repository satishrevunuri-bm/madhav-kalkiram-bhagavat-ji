# -*- coding: utf-8 -*-
"""
build_master_language_remediations.py
Compiles the authoritative, human-readable `config/language_remediations.json`
covering all 130 official languages from `languages.json`.

Organized into 3 Master Review Groups:
1. "indian_languages" (38 languages):
   Strict Native Script Purity (100% native script, ZERO Roman Latin IAST parentheses).
2. "non_indian_non_latin_languages" (25 languages):
   Native Phonetics + Mandatory Parenthetical Roman IAST across BOTH chapter intro AND all verses.
3. "latin_languages" (67 languages):
   Direct Natural IAST Integration (e.g. 'Śrī Kṛṣṇa', 'Naimiṣāraṇya', no duplicate parentheses).
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
CONFIG_DIR = BASE_DIR / "config"
LANGUAGES_FILE = CONFIG_DIR / "languages.json"
RULEBOOK_FILE = CONFIG_DIR / "languages-rule-book.json"
OUTPUT_FILE = CONFIG_DIR / "language_remediations.json"

with open(LANGUAGES_FILE, "r", encoding="utf-8") as f:
    langs_data = json.load(f)

official_langs = langs_data if isinstance(langs_data, dict) else {x["code"]: x.get("name", x["code"]) for x in langs_data}

with open(RULEBOOK_FILE, "r", encoding="utf-8") as f:
    rulebook = json.load(f)

# Group 1: 38 Indian & Subcontinental Languages
INDIAN_CODES = {
    "hi", "sa", "ta", "te", "kn", "ml", "bn", "or", "gu", "mr", "pa", "as",
    "bho", "mai", "awa", "raj", "bgc", "bra", "gbm", "hne", "kfy", "mag",
    "mwr", "new", "tcy", "doi", "ks-deva", "sd-deva", "kok", "brx", "mni",
    "si", "ne", "sat", "bo", "ks", "sd", "ur"
}

# Group 2: 25 Non-Indian, Non-Latin World Languages
NON_INDIAN_NON_LATIN = {
    # Cyrillic (10)
    "ru", "uk", "be", "bg", "sr", "mk", "kk", "ky", "tg", "mn",
    # Perso-Arabic (4)
    "ar", "fa", "ckb", "ps",
    # Hebrew / Yiddish (2)
    "he", "yi",
    # East / Southeast Asian (6)
    "zh", "ja", "ko", "th", "lo", "my",
    # Caucasian (2)
    "ka", "hy",
    # African Non-Latin (1)
    "am"
}

# Group 3: 67 Latin-Script World Languages
all_codes = set(official_langs.keys())
LATIN_CODES = all_codes - INDIAN_CODES - NON_INDIAN_NON_LATIN

INDIAN_SCRIPT_PURITY_NOTE = "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
NON_INDIAN_NON_LATIN_NOTE = "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into native script, AND ALWAYS append the standard Roman IAST in parentheses across BOTH chapter intro and all verse translations (e.g. '(Naimiṣāraṇya)', '(Bhagavān Śrī Vāsudeva)', '(Brahmā)', '(Dharma)'). Native readers need the IAST in parentheses to know the authentic Sanskrit pronunciation."
LATIN_SCRIPT_NOTE = "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation (e.g., 'Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses (avoid 'Kṛṣṇa (Kṛṣṇa)')."

EMPIRICAL_REMEDIATIONS = {
    # =========================================================================
    # GROUP 1: INDIAN & SUBCONTINENTAL (38 LANGUAGES)
    # =========================================================================
    "te": [
        "TELUGU LITERARY & THEOLOGICAL PRECISION:",
        "- Register Uniformity: Maintain a consistent elevated literary-devotional register using classical verb endings ('-ను', '-రి', '-దురు', e.g., 'ప్రకటించును', 'వెల్లడించును', 'నిర్దేశించును') across ALL verses. Do NOT mix in colloquial spoken endings ('-తుంది', '-తాయి').",
        "- Inquiries to Sūta: When the sages pose their questions, use 'ప్రశ్నలను విన్నవించిరి' or 'ప్రశ్నలను అడిగిరి' (NEVER stiff 'సమర్పించిరి').",
        "- Honorific Consistency: Address Śrīla Sūta Gosvāmī consistently in respectful plural ('మీరు', 'చెప్పండి', 'వివరించండి'), never switching to singular '-ము'.",
        "- Idiom & Philosophical Terms: Translate 'unconditional good' (ekāntataḥ śreyas) as 'నిరుపాధికమైన పరమ శ్రేయస్సు' (NEVER legalistic 'షరతులు లేని'). For 'tastes sweet', NEVER use active 'రుచి చూచును'; use 'మధురముగా ఆస్వాదించబడును'. Prefer natural Telugu compounds over English-calque 'మరియు' and repeated 'యొక్క'.",
        "- Sacred Guardrails: Use 'దివ్య గంగానది' for Gaṅgā (NEVER 'స్వర్గీయ'), 'సాక్షాత్ పరబ్రహ్మ' for 'Satyam Param' (NEVER 'వ్యక్తిగత'), consistent 1st-person plural in prayers, and avoid stiff 'స్వకీయ' or literal locative calques like 'సారాంశములో'.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "hi": [
        "HINDI LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'दिव्य लीलाएँ' (NEVER 'मनोरंजन' or 'खेल'), 'svarāṭ' as 'स्वयंप्रकाश एवं पूर्ण स्वतंत्र' (NEVER 'स्व-चमकदार'), and 'unconditional good' (ekāntataḥ śreyas) as 'निःश्रेयस एवं परम कल्याण' (NEVER legalistic 'बिना शर्त भलाई').",
        "- Divine Appearance: Supreme Lord's advent is 'दिव्य प्राकट्य' or 'अवतार' (NEVER mortal 'जन्म').",
        "- Avoid English Calques: Do NOT translate ironic 'blessed with a short lifespan' as 'अल्पायु का आशीर्वाद प्राप्त' (use 'अल्पायु ही प्राप्त है'). For 'tastes sweet', NEVER use active 'स्वाद चखता है' (use 'अत्यंत मधुर प्रतीत होता है').",
        "- Honorifics: Use respectful plural ('आप') when sages address Śrīla Sūta Gosvāmī.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "sa": [
        "CLASSICAL SANSKRIT PROSE PRECISION:",
        "- Write in dignified, grammatically pure Purāṇic Sanskrit prose (anvaya-aligned) matching the devotional tone of Śrīmad-Bhāgavatam.",
        "- Use exact Vibhakti case endings, authentic sandhi, and respectful plural ('भवन्तः') for Śrīla Sūta Gosvāmī.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "ta": [
        "TAMIL DEVOTIONAL & CLASSICAL REGISTER:",
        "- Register: Maintain a high literary devotional Tamil register (செந்தமிழ் பக்தி நடை). Avoid colloquial spoken suffixes.",
        "- Sacred Lexicon: Translate 'līlā' as 'தெய்வீக லீலைகள்' or 'திருவிளையாடல்கள்' (NEVER 'விளையாட்டு' = children's play), and 'svarāṭ' as 'சுயம்பிரகாசமானவரும் பூரண சுதந்திரமானவரும்'.",
        "- Ekāntataḥ Śreyas: Translate as 'பரம நன்மை' or 'நித்ய ஸ்ரேயஸ்' (NEVER legalistic 'நிபந்தனையற்ற நன்மை').",
        "- Avoid Irony Calques: Do NOT translate 'blessed with a short lifespan' as 'குறுகிய ஆயுளால் ஆசீர்வதிக்கப்பட்டவர்கள்' (use 'குறுகிய ஆயுளையே பெற்றுள்ளனர்').",
        "- Sūta Honorifics: Address Śrīla Sūta Gosvāmī consistently in respectful plural ('தாங்கள்', 'கூறுங்கள்', 'விளக்குங்கள்').",
        "- Tastes Sweet: For 'tastes sweet', use 'இனிமையாக ஆஸ்வாதிக்கப்படுகிறது' (NEVER active 'சுவை பார்க்கிறது').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "kn": [
        "KANNADA LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Register: Maintain classic literary Kannada prose throughout.",
        "- Sacred Lexicon: Translate 'līlā' as 'ದಿವ್ಯ ಲೀಲೆಗಳು' (NEVER 'ಆಟ' or 'ಮನರಂಜನೆ'), 'svarāṭ' as 'ಸ್ವಯಂಪ್ರಕಾಶಿತ ಮತ್ತು ಪೂರ್ಣ ಸ್ವತಂತ್ರ', and 'unconditional good' as 'ಪರಮ ಶ್ರೇಯಸ್ಸು' (NEVER legalistic 'ಷರತ್ತುರಹಿತ ಒಳ್ಳೆಯದು').",
        "- Honorifics: Address Śrīla Sūta Gosvāmī consistently in respectful plural ('ನೀವು', 'ತಿಳಿಸಿರಿ', 'ವಿವರಿಸಿರಿ').",
        "- Tastes Sweet: Use 'ಮಧುರವಾಗಿ ಆಸ್ವಾದಿಸಲ್ಪಡುತ್ತದೆ' (NEVER active 'ರುಚಿ ನೋಡುತ್ತದೆ').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "ml": [
        "MALAYALAM LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Grantha-Malayalam Register: Translate 'līlā' as 'ദിവ്യലീലകൾ' (NEVER 'വിനോദം' or 'കളി'), 'svarāṭ' as 'സ്വയംപ്രകാശിതനും പരിപൂർണ്ണ സ്വതന്ത്രനുമായ', and 'unconditional good' as 'പരമമായ ശ്രേയസ്സ്' or 'നിരുപാധികമായ പരമശ്രേയസ്സ്' (NEVER legalistic 'വ്യവസ്ഥകളില്ലാത്ത നന്മ').",
        "- Honorifics: Address Śrīla Sūta Gosvāmī in respectful plural ('അങ്ങ്', 'അരുളിച്ചെയ്താലും').",
        "- Avoid Calques: For 'tastes sweet', NEVER use active 'രുചിക്കുന്നു' (use 'മധുരതരമായി ആസ്വദിക്കപ്പെടുന്നു').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "bn": [
        "BENGALI LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Vaishnava Register: Translate 'līlā/pastimes' as 'দিব্য লীলাসমূহ' (NEVER 'বিনোদন' or 'খেলা'), 'svarāṭ' as 'স্বয়ংপ্রকাশ ও সম্পূর্ণ স্বাধীন', and 'unconditional good' as 'পরম মঙ্গল' or 'নিঃশ্রেয়স পরম কল্যাণ' (NEVER 'শর্তহীন ভালো').",
        "- Avoid Calques: Do NOT translate ironic 'blessed with a short lifespan' as 'স্বল্পায়ু লাভের আশীর্বাদপ্রাপ্ত' (use 'স্বল্পায়ু মাত্র লাভ করেছে').",
        "- Honorifics: Address Śrīla Sūta Gosvāmī in high-honorific ('আপনি', 'বর্ণনা করুন').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "or": [
        "ODIA LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Classical Register: Follow the sacred Jagannatha-Das devotional tradition. Translate 'līlā' as 'ଦିବ୍ୟ ଲୀଳା' (NEVER 'ଖେଳ' or 'ମନୋରଞ୍ଜନ'), 'svarāṭ' as 'ସ୍ୱୟଂପ୍ରକାଶିତ ଓ ସମ୍ପୂର୍ଣ୍ଣ ସ୍ୱତନ୍ତ୍ର', and 'unconditional good' as 'ପରମ ଶ୍ରେୟସ' (NEVER 'ବିନା ସର୍ତ୍ତରେ ଭଲ').",
        "- Avoid Calques: Do NOT translate 'blessed with a short life' as 'ଅଳ୍ପାୟୁର ବରଦାନ' (use 'କେବଳ ଅଳ୍ପ ଆୟୁ ପ୍ରାପ୍ତ'). Address Śrīla Sūta Gosvāmī as 'ଆପଣ'.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "gu": [
        "GUJARATI LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Devotional Register: Translate 'līlā' as 'દિવ્ય લીલાઓ' (NEVER 'રમત' or 'મનોરંજન'), 'svarāṭ' as 'સ્વયંપ્રકાશિત અને પૂર્ણ સ્વતંત્ર', and 'unconditional good' as 'પરમ શ્રેય' (NEVER 'શરત વિનાનું સારું').",
        "- Avoid Calques & Numerals: Do NOT write 'ટૂંકા આયુષ્યનું વરદાન' for short lifespan (use 'અલ્પ આયુષ્ય જ ધરાવે છે'). Address Śrīla Sūta Gosvāmī as 'આપ'. Use standard Western numerals (0-9) ONLY—NEVER Gujarati numerals (૦, ૧, ૨).",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "mr": [
        "MARATHI LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Grantha Register: Translate 'līlā/pastimes' as 'दिव्य लीला' (NEVER 'मनोरंजन' or 'खेळ'), 'svarāṭ' as 'स्वयंप्रकाशित व पूर्ण स्वतंत्र', and 'unconditional good' as 'परम कल्याण' or 'निःश्रेयस' (NEVER 'बिनशर्त चांगले').",
        "- Avoid Calques: Do NOT write 'अल्पायुष्याचे वरदान' for short lifespan (use 'अल्पायुषी असतात'). Address Śrīla Sūta Gosvāmī consistently in respectful plural ('आपण').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "pa": [
        "PUNJABI (GURMUKHI) LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Scriptural Register: Translate 'līlā' as 'ਦਿਵਯ ਲੀਲਾਵਾਂ' (NEVER 'ਖੇਲ' or 'ਮਨੋਰੰਜਨ'), 'svarāṭ' as 'ਸਵੈ-ਪ੍ਰਕਾਸ਼ਮਾਨ ਅਤੇ ਪੂਰਨ ਸੁਤੰਤਰ', and 'unconditional good' as 'ਪਰਮ ਕਲਿਆਣ'. Address Śrīla Sūta Gosvāmī respectfully as 'ਤੁਸੀਂ'.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "as": [
        "ASSAMESE ORTHOGRAPHY & THEOLOGICAL PRECISION:",
        "- Script Orthography: Strictly use authentic Assamese 'ৰ' and 'ৱ'—NEVER substitute Bengali 'র' or 'ব'.",
        "- Elevated Bhāgavata Register: Translate 'līlā' as 'দিব্য লীলা' (never 'মনোৰঞ্জন'), 'svarāṭ' as 'স্বয়ংপ্ৰকাশ আৰু সম্পূৰ্ণ স্বাধীন', and 'unconditional good' as 'পৰম মংগল'. Output 100% pure Assamese script.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "kfy": [
        "AUTHENTIC KUMAONI LANGUAGE FIDELITY:",
        "- Output exclusively in authentic Kumaoni (कुमाऊँनी), NOT standard Khari Boli Hindi!",
        "- Use authentic Kumaoni postpositions, pronouns, and verb endings ('छ', 'छन', 'छौ', 'भै', 'बटि', 'लिजी', 'हैबे', 'हुनो') across titles, intros, and verses.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "gbm": [
        "AUTHENTIC GARHWALI LANGUAGE FIDELITY:",
        "- Output exclusively in authentic Garhwali (गढ़वाली), NOT standard Hindi!",
        "- Use authentic Garhwali postpositions ('कु', 'की', 'मा', 'बटि', 'खातिर') and verb forms ('छ', 'छन', 'बोलिन', 'करदा छन').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "doi": [
        "AUTHENTIC DOGRI LANGUAGE FIDELITY:",
        "- Output exclusively in authentic Dogri (डोगरी) in Devanagari, NOT standard Hindi! Use authentic Dogri postpositions ('दा', 'दी', 'च', 'शा', 'आस्तै') and verb forms ('ऐ', 'न', 'आखेआ', 'करदे न').",
        "- Impurities (mala): Translate 'impurities' as 'अशुद्धियें' (NEVER 'मल्लें' which means wrestlers!).",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "sat": [
        "SANTALI (OL CHIKI) VOCABULARY & THEOLOGICAL ACCURACY:",
        "- Translate 'heart' (hṛdā) accurately as 'ᱦᱤᱨᱫᱚᱭ' (hirday) or 'ᱢᱚᱱ' (mon), NEVER as 'ᱦᱚᱲᱢᱚ' (hormo/body).",
        "- Translate 'bathing' in sacred Gaṅgā using authentic bathing terms ('ᱩᱢᱩᱜ' / 'ᱫᱷᱚᱨᱚᱱ' / 'ᱱᱷᱟᱜᱟᱣ'), NEVER 'ᱦᱟଁᱥᱟ' (hãsa/laughing).",
        "- For lotus feet, use 'ᱯᱚᱫᱽᱢᱚ ᱡᱟᱸᱜᱟ'. Do NOT use English loanwords like 'ᱪᱮᱯᱴᱟᱨ' (Chapter); use 'ᱚᱫᱷᱭᱟᱭ' or 'ᱦᱟᱹᱴᱤᱧ'.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "mni": [
        "MANIPURI (MEITEI MAYEK / BENGALI SCRIPT) THEOLOGICAL & VOCABULARY ACCURACY:",
        "- Translate 'svarāṭ' as fully independent and sovereign ('মতম পুম্বদা মশানা মপু ওইবা' / 'ইনিং-তম্বা'), NEVER as 'মীয়ামগী মফমদা লৈবা'.",
        "- Womb of Devakī: Translate as 'গর্ভদা' (NEVER 'পোত্থোকতা' = product of Devakī).",
        "- Sacred Bathing: For sacred bathing in Holy Gaṅgā, use proper bathing terms ('গঙ্গাগী ঈশিংদা কুপ্না লু-নাঞ্চবা'). Avoid overusing 'অমাং-অতা লৈতবা'.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "bo": [
        "TIBETAN (བོད་ཡིག) THEOLOGICAL & SCRIPTURAL PRECISION:",
        "- Divine Title: Translate 'Bhagavān' as 'བཅོམ་ལྡན་འདས་' (NEVER 'དེ་བཞིན་གཤེགས་པ་' which specifically means Tathāgata).",
        "- Sacred Lexicon: Translate 'Vedas' as 'དམ་པའི་རིག་བྱེད་'. Translate 'līlā/pastimes' as 'རྣམ་པར་རོལ་པ་' or 'དམ་པའི་མཛད་པ་' (NEVER 'འཕྲུལ་འཁོར' which means machine/mechanism).",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "si": [
        "SINHALA LITERARY & THEOLOGICAL PRECISION:",
        "- Use elevated classical Sinhala ('භගවාන් ශ්රී කෘෂ්ණ', 'පරම සත්යය') while faithfully preserving personal Vedic theism (Bhakti) and eternal soul concepts.",
        "- Sacred Lexicon & Calques: Translate 'līlā' as 'දිව්යමය ලීලාවන්' (never casual 'සෙල්ලම්'), 'sages/ṛṣis' as 'මහා ඍෂිවරුන්' (never Buddhist monks 'භික්ෂූන්'), and 'blessed with a short lifespan' as 'කෙටි ආයු කාලයක් පමණක් ඇත' (avoid blessing calque). Output 100% pure Sinhala script.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "ne": [
        "NEPALI LITERARY & THEOLOGICAL PRECISION:",
        "- Elevated Sādhu Register: Translate 'līlā/pastimes' as 'दिव्य लीलाहरू' (NEVER 'मनोरञ्जन' or 'खेल'), 'svarāṭ' as 'स्वयंप्रकाशित र पूर्ण स्वतन्त्र', and 'unconditional good' as 'परम कल्याण' (NEVER 'बिना शर्त भलाइ').",
        "- Honorifics: Address Śrīla Sūta Gosvāmī in high-honorific ('तपाईं' / 'हजुर'), avoid ironic 'अल्पायुको आशीर्वाद', and output pure Devanagari.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "ur": [
        "URDU LITERARY & VEDIC PRECISION:",
        "- Write in elevated literary Urdu while preserving authentic Vedic terms ('بھگوان', 'دھرم', 'لیلا', 'یگیہ') without Islamicizing concepts.",
        "- Translate 'līlā' as 'الٰہی لیلا' or 'مقدس اعمال' (NEVER 'تفریح' or 'کھیل'), and 'sages' as 'داناؤں' or 'حکماء' (NEVER 'انبیاء').",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses (like '(Naimiṣāraṇya)', '(Śrī Kṛṣṇa)', '(Dharma)', '(Sākṣāt Parabrahma)') into translation fields. Keep Sanskrit names purely in native script."
    ],
    "ks": [
        "AUTHENTIC KASHMIRI (PERSO-ARABIC) FIDELITY:",
        "- Output exclusively in authentic Kashmiri (کٲشُر) using standard Kashmiri Perso-Arabic orthography, NOT Urdu! Transcribe Sanskrit words accurately into Kashmiri script and preserve Vedic devotional terminology.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses into translation fields."
    ],
    "sd": [
        "AUTHENTIC SINDHI (PERSO-ARABIC) FIDELITY:",
        "- Output exclusively in authentic Sindhi (سنڌي) using standard Sindhi Perso-Arabic script, NOT Urdu! Preserve Vedic philosophical terminology ('ڀڳوان', 'ڌرم', 'ليلا') without Islamicizing concepts.",
        "- SCRIPT PURITY: Output 100% in native script. NEVER insert Roman Latin IAST parentheses into translation fields."
    ],

    # =========================================================================
    # GROUP 2: NON-INDIAN, NON-LATIN WORLD LANGUAGES (25 LANGUAGES)
    # =========================================================================
    "ar": [
        "ARABIC (FUṢḤĀ) LITERARY & VEDIC THEOLOGICAL PRECISION:",
        "- Obeisances (namaḥ): Use 'نقدم انحناءاتنا المتواضعة' or 'نرفع سجداتنا الخاشعة' (avoid redundant 'نقدم نحن...' and casual 'تحياتنا').",
        "- Auspiciousness (śivadam): Use 'الخير المطلق' or 'البركة المطلقة' (NOT mundane 'السعادة المطلقة').",
        "- Sages / Ṛṣis: Translate as 'الحكماء' or 'العارفون' (NEVER 'الأنبياء' = prophets).",
        "- Divine Pastimes: Translate 'līlā' as 'الألعاب الإلهية' or 'الفعال القدسية' (NEVER casual 'تسلية' = amusement or 'لهو').",
        "- Clean Prose & Parentheses: Do NOT leak synonym parentheses like '(الضوء)' into translations.",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into Arabic script, AND ALWAYS append the standard Roman IAST in parentheses across BOTH chapter intro and all verse translations (e.g. 'نيميشارانيا (Naimiṣāraṇya)', 'بهاغافان شري فاسوديفا (Bhagavān Śrī Vāsudeva)', 'براهما (Brahmā)', 'الدارما (Dharma)'). Native readers need the IAST in parentheses to know the authentic Sanskrit pronunciation. Maintain clean bidirectional RTL/LTR alignment without reversed brackets."
    ],
    "ru": [
        "RUSSIAN LITERARY & GRAMMATICAL PRECISION:",
        "- 'Impurities' (mala): Translate as 'скверна' (e.g., 'всю скверну века Кали'), NEVER as 'нечистоты' (which means sewage/physical waste).",
        "- No Stress Marks: NEVER insert combining acute accent marks or macrons (like 'Га́нги') into Cyrillic words.",
        "- Natural Russian Idiom: Avoid English calques like 'пейте глубоко' (use 'вкушайте' or 'упивайтесь') and ensure accurate verb-preposition government (e.g., 'у кого нашли прибежище' or 'под чьим покровительством укрылись', NEVER 'под чьё нашли прибежище').",
        "- Maintain traditional reverential capitalization for Divine pronouns ('Он', 'Его', 'Своей') and use standard Russian Vaishnava terms ('лилы', 'шлоки', 'Песнь').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into Cyrillic, AND ALWAYS append the standard Roman IAST in parentheses across BOTH chapter intro and all verse translations (e.g. 'Наимишаранья (Naimiṣāraṇya)', 'Бхагаван Шри Васудева (Bhagavān Śrī Vāsudeva)', 'Брахма (Brahmā)', 'Дхарма (Dharma)')."
    ],
    "be": [
        "BELARUSIAN LITERARY & GRAMMATICAL PRECISION:",
        "- Sacred Lexicon: Translate 'impurities' (mala) as 'скверна' (NEVER 'забруджванні' = environmental pollution, or 'нечыстоты'). Translate 'yajna/sacrifice' consistently as 'ахвярапрынашэнне' (NEVER standalone 'ахвяра', which means victim). Translate 'līlā/pastimes' as 'боскія дзеі' or 'боскія лілы' (NEVER casual 'забавы' = amusements), and 'seers' as 'празорцы'.",
        "- Authentic Belarusian Grammar: Avoid Russian-style passive participles in '-емы' (use 'запаветныя/патаемныя', NOT 'ахоўваемыя'). Ensure accurate verb-preposition government (e.g., 'у кім знайшлі прытулак' or 'пад чыю апеку перайшлі', NEVER broken 'пад чый прытулак знайшлі'), assimilate 'з шляху' to 'са шляху', and never leave dangling participles.",
        "- Clean Prose: Never insert parenthetical synonym hedges like 'разважаем (медытуем)', and replace English-calque 'піце глыбока' with 'смакуйце' or 'упівайцеся'.",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into Belarusian Cyrillic, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. '(Naimiṣāraṇya)', '(Bhagavān Śrī Vāsudeva)')."
    ],
    "uk": [
        "UKRAINIAN LITERARY & GRAMMATICAL PRECISION:",
        "- 'Impurities' (mala): Translate as 'скверна' (e.g., 'усю скверну віку Калі'), NEVER as 'нечистоти' (which means sewage/physical waste).",
        "- Orthography & Lexicon: NEVER insert combining stress marks into Cyrillic words. Use reverential capitalization for Divine pronouns ('Він', 'Його', 'Своєї'), translate 'līlā' as 'божественні ліли' or 'священні діяння' (never casual 'ігри'), and 'seers' as 'провидці' (not 'пророки').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names into Ukrainian Cyrillic, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'Наимішаранья (Naimiṣāraṇya)', 'Бгаґаван Шрі Васудева (Bhagavān Śrī Vāsudeva)', 'Дхарма (Dharma)')."
    ],
    "bg": [
        "BULGARIAN LITERARY & GRAMMATICAL PRECISION:",
        "- Cyrillic Orthography: NEVER place combining macrons or stress marks (like 'Бхагава̄н') on Cyrillic letters; write 'Бхагаван'.",
        "- Vedic Lexicon: Translate 'Supreme Lord' consistently as 'Върховният Господ' / 'Върховния Господ' (not 'Бог'), 'seers' (ṛṣis) as 'провидци' (NEVER Abrahamic 'пророци'), 'advent' as 'явяване' (not 'идване'), and 'auspiciousness/welfare' as 'благо' (avoid pleonastic 'благоприятното благополучие').",
        "- Avoid Literal English Calques: Do NOT translate ironic 'blessed with a short lifespan' as 'благословени с кратък живот' (use 'имат само кратък живот'), and translate 'thoughtful souls' as 'вглъбени' or 'мъдри' (NEVER 'задушевни'). Enforce neuter agreement on 'жертвоприношение' ('хилядогодишно').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names into Bulgarian Cyrillic, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'Наимишараня (Naimiṣāraṇya)', 'Бхагаван Шри Васудева (Bhagavān Śrī Vāsudeva)')."
    ],
    "ja": [
        "JAPANESE LITERARY & VEDIC PRECISION:",
        "- Register & Style: Use dignified, elevated literary Japanese ('〜である' or reverential '〜でいらっしゃる' for the Supreme Lord) consistently.",
        "- Vedic Terminology: Translate 'līlā/pastimes' as '神聖な遊戯（リーラー）' or '聖なる御業' (NEVER casual '遊び' or '趣味' alone), 'sages/ṛṣis' as '聖仙' or '賢者' (NEVER Buddhist monks '僧侶'), and 'svarāṭ' as '自照し完全に独立した存在'.",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Render Sanskrit names in Katakana, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verse translations (e.g. 'ナイミシャーラニヤ（Naimiṣāraṇya）', 'バガヴァーン（Bhagavān）', 'シュリー・ヴァースデーヴァ（Śrī Vāsudeva）', 'ブラフマー（Brahmā）', 'ダルマ（Dharma）')."
    ],
    "ko": [
        "KOREAN LITERARY & THEOLOGICAL PRECISION:",
        "- Honorifics & Register: Use formal reverential Korean ('-습니다/-ㅂ니다') consistently across all verses.",
        "- Vedic Terminology: Translate 'Supreme Lord' as '지존하신 주님' or '바가반' (NEVER Protestant '하나님'), 'līlā/pastimes' as '신성한 유희(릴라)' or '거룩한 행적' (NEVER casual '놀이' or '취미'), and 'sages/ṛṣis' as '위대한 현자들' or '성현들' (NEVER Buddhist monks '승려').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names into Hangul, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. '나이미샤란야 (Naimiṣāraṇya)', '바가반 슈리 바수데바 (Bhagavān Śrī Vāsudeva)', '브라흐마 (Brahmā)', '다르마 (Dharma)')."
    ],
    "th": [
        "THAI ROYAL/SACRED REGISTER & NUMERAL PRECISION:",
        "- Sacred Register: Use elevated royal/sacred Thai pronouns and verbs ('พระผู้มีพระภาคเจ้า', 'พระองค์', 'ทรง') for the Supreme Lord.",
        "- Vedic Lexicon & Numerals: Translate 'līlā/pastimes' as 'พระลีลาอันศักดิ์สิทธิ์' (NEVER 'งานอดิเรก' or 'การเล่น'), 'sages/ṛṣis' as 'พระฤๅษี' or 'มหาฤๅษี' (NEVER Buddhist monks 'พระสงฆ์'), and use standard Western numerals (0-9) ONLY—NEVER Thai numerals (๑, ๒, ๓).",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names into Thai script, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'นิมิษารัณยะ (Naimiṣāraṇya)', 'พระภควาน ศรีวาสุเทพ (Bhagavān Śrī Vāsudeva)', 'พระพรหม (Brahmā)', 'ธรรมะ (Dharma)')."
    ],
    "zh": [
        "SIMPLIFIED CHINESE (简体中文) STRICT GUARDRAILS:",
        "- Script Purity: Output 100% Simplified Chinese characters ONLY. NEVER mix in Traditional Chinese characters.",
        "- Spacing: NEVER insert ASCII spaces between Chinese characters.",
        "- Vedic Terminology: Maintain consistent phonetic transliterations (音译) paired with accurate Vedic philosophical terms rather than Buddhist/Daoist false friends.",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names into Chinese characters, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verse translations (e.g. '尼密沙 (Naimiṣāraṇya)', '薄伽梵 室利 瓦苏戴瓦 (Bhagavān Śrī Vāsudeva)', '梵天 (Brahmā)', '正法 (Dharma)')."
    ],
    "fa": [
        "PERSIAN (FĀRSĪ) LITERARY & THEOLOGICAL PRECISION:",
        "- Sages: Translate 'sages/seers' as 'حکیمان' or 'فرزانگان' (NEVER 'پیامبران').",
        "- Divine Pastimes: Translate 'līlā' as 'اعمال الهی' or 'بازی‌های الهی' (NEVER 'سرگرمی' = hobby).",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit terms phonetically into Persian script, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'نائیمیشارانیا (Naimiṣāraṇya)', 'بهاگاوات شری واسودوا (Bhagavān Śrī Vāsudeva)', 'دارما (Dharma)'). Maintain clean RTL alignment."
    ],
    "ckb": [
        "KURDISH SORANI (سۆرانی) LITERARY & THEOLOGICAL PRECISION:",
        "- Sages Title: Translate 'wise sages/ṛṣis' as 'حەکیمەکان' or 'دانا مەزنەکان' (NEVER 'موقەدەسەکان' which means sacred relics!).",
        "- Theological Terms: Translate 'elixir/nectar' as 'شەرابە نەمرییەکەی' or 'ئەكسیر' (NEVER raw Latin 'elixir').",
        "- Avoid Irony Calques: Translate 'blessed with a short life' as 'خاوەنی تەمەنێکی کورتن' (remove 'موبارەککراو').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit terms phonetically into Sorani script, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'نەیمیشارانیا (Naimiṣāraṇya)')."
    ],
    "he": [
        "HEBREW LITERARY & THEOLOGICAL PRECISION:",
        "- Pastimes (līlās): Translate as 'מעשי הקודש' or 'מעשי השעשועים' (NEVER 'הלילות' which means nights!).",
        "- Divine Title: Translate 'Supreme Lord' as 'האדון העליון' or 'בהגוואן' (NEVER Rabbinic 'ה׳' or 'אלוקים').",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into Hebrew script, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. 'נאימישאראניה (Naimiṣāraṇya)', 'בהגוואן שרי ואסודווה (Bhagavān Śrī Vāsudeva)', 'בראהמה (Brahmā)', 'דהרמה (Dharma)')."
    ],
    "yi": [
        "YIDDISH LITERARY, GRAMMATICAL & JSON SAFETY:",
        "- 'Supreme Lord' (Bhagavān / Īśvara): Translate consistently as 'העכסטער האַר' (dative/accusative 'העכסטן האַר'), NEVER as 'ג-ט'.",
        "- 'Age / Yuga': Translate as 'צײַטאַלטער' (masculine—inflect adjectives accordingly, e.g., dative 'פֿינצטערן צײַטאַלטער'), NOT 'צײַט'.",
        "- 'Selfish': Translate as 'עגאָיסטישע', NEVER 'זעלבסטזיכערע' (which means self-confident). Enforce feminine agreement on 'פֿאַרערונג' ('טיפֿער פֿאַרערונג').",
        "- Authentic Lexicon & Safety: Use authentic Yiddish nouns ('באָדן' for floor, NEVER English 'פֿלאָר'). Do NOT use Hebrew geresh (׳) or gershayim (״) inside JSON strings.",
        "- MANDATORY IAST ON SANSKRIT PROPER NOUNS: Transcribe Sanskrit names phonetically into Yiddish, AND ALWAYS append standard Roman IAST in parentheses across BOTH chapter intro and all verses (e.g. '(Naimiṣāraṇya)', '(Bhagavān Śrī Vāsudeva)')."
    ],

    # =========================================================================
    # GROUP 3: LATIN-SCRIPT WORLD LANGUAGES (67 LANGUAGES)
    # =========================================================================
    "es": [
        "SPANISH LITERARY & GRAMMATICAL PRECISION:",
        "- Avoid English Calques: Translate 'all-auspicious' as 'sumamente auspiciosos' or 'plenamente auspiciosos' (NEVER 'todos auspiciosos'). Translate 'eager to hear' as 'anhelamos escuchar' or 'ávidos por escuchar' (NOT 'ansiosos'). Avoid trailing 'Misma' for 'Itself' (use 'en Sí misma' or omit).",
        "- No Repetition: Do not repeat 'reverencia' twice in one sentence (use 'ofrecemos nuestras humildes postraciones'). Use IAST 'līlā' or 'pasatiempos divinos', NEVER English 'leela'.",
        "- Grammatical Gender: 'Gaṅgā' is feminine—use 'de la celestial Gaṅgā' (not masculine 'del').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses (avoid 'Kṛṣṇa (Kṛṣṇa)')."
    ],
    "fr": [
        "FRENCH LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'jeux divins' or 'divertissements transcendants' (NEVER mundane 'passe-temps' = hobby), 'svarāṭ' as 'souverain et pleinement indépendant', and 'Satyam Param' as 'la Vérité Suprême'.",
        "- Avoid Calques: Do NOT translate 'blessed with a short lifespan' as 'bénis d'une courte vie' (use 'n'ont qu'une courte durée de vie'). Use respectful plural for Śrīla Sūta Gosvāmī ('vous').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses."
    ],
    "de": [
        "GERMAN LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'göttliche Taten' or 'transzendente Spiele' (NEVER 'Zeitvertreib' = hobby), 'Satyam Param' as 'die Höchste Wahrheit', and 'ekāntataḥ śreyas' as 'das höchste, bedingungslose Wohl'.",
        "- Avoid Calques: Do NOT translate ironic 'blessed with a short lifespan' as 'mit einem kurzen Leben gesegnet' (use 'haben nur eine kurze Lebensdauer').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses."
    ],
    "it": [
        "ITALIAN LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'passatempi divini' or 'giochi divini' (NEVER mundane 'hobby'), 'Satyam Param' as 'la Verità Suprema', and 'svarāṭ' as 'supremamente indipendente e auto-illuminato'.",
        "- Avoid Calques: Translate 'blessed with a short lifespan' as 'hanno solo una breve vita' (NEVER 'benedetti con una breve vita').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses."
    ],
    "pt": [
        "PORTUGUESE LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'passatempos divinos' or 'jogos divinos' (NEVER 'passatempo' = hobby), 'Satyam Param' as 'a Verdade Suprema', and 'svarāṭ' as 'plenamente independente e autoiluminado'.",
        "- Avoid Calques: Translate 'blessed with a short lifespan' as 'têm apenas uma vida breve' (NEVER 'abençoados com uma vida curta').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses."
    ],
    "nl": [
        "DUTCH LITERARY & THEOLOGICAL PRECISION:",
        "- Sacred Lexicon: Translate 'līlā/pastimes' as 'goddelijke bezigheden' or 'goddelijke spelen' (NEVER 'tijdverdrijf' = pastime/hobby), 'Satyam Param' as 'de Allerhoogste Waarheid'.",
        "- Avoid Calques: Translate 'blessed with a short lifespan' as 'hebben slechts een korte levensduur' (NEVER 'gezegend met een kort leven').",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation ('Śrī Kṛṣṇa', 'Naimiṣāraṇya', 'Śrīla Sūta Gosvāmī', 'Dharma') without redundant duplicate parentheses."
    ],
    "pl": [
        "POLISH LITERARY & THEOLOGICAL PRECISION:",
        "- 'Impurities' (mala): Translate as 'skaza' or 'duchowe zanieczyszczenia' (NEVER 'nieczystości', which implies physical waste/sewage).",
        "- Sacred Lexicon: Translate 'līlā' as 'boskie rozrywki' or 'święte czyny' (never 'hobby'), and 'seers' as 'mędrcy' or 'widzący'.",
        "- IAST INTEGRATION: Weave standard Roman IAST names directly into the translation without redundant duplicate parentheses."
    ],
    "lv": [
        "LATVIAN GRAMMATICAL & ORTHOGRAPHIC PRECISION:",
        "- Latvianize & Inflect All Sanskrit Nouns: Never leave raw IAST diacritics (like 'Gaṅgā' or 'Vēdavyāsa') in prose. Adapt to Latvian orthography and inflect properly across all cases (e.g., dative 'Brahmam', genitive 'Gangas', 'Vēdavjāsas').",
        "- Gender Agreement: 'Paklanīšanās' (obeisance) is feminine—use 'savas pazemīgās paklanīšanās' or 'pazemīgi paklanāmies', NEVER masculine 'savus pazemīgos'.",
        "- Idiom & Clarity: Use 'ko notur par ūdeni' (mistaken for water, not 'sajauc ar'), avoid redundant 'bailes dreb bailēs' (use 'pašas bailes dreb Viņa priekšā'), and translate 'līlā' as 'dievišķās spēles' or 'dievišķie darbi' (never 'rotaļa')."
    ],
    "lt": [
        "LITHUANIAN GRAMMATICAL & ORTHOGRAPHIC PRECISION:",
        "- Adapt and inflect all Sanskrit proper nouns properly across Lithuanian cases ('Krišnos', 'Vasudevai', 'Brahmai', 'Gangos')—never leave raw IAST diacritics in prose.",
        "- Translate 'līlā' as 'dieviškieji žaidimai' or 'šventi darbai' (never 'pramogos')."
    ],
    "et": [
        "ESTONIAN LITERARY & THEOLOGICAL PRECISION:",
        "- Maintain elevated classical Estonian scriptural prose with accurate Finno-Ugric case endings on Sanskrit names (e.g., 'Brahmale', 'Gangese').",
        "- Avoid Western/Abrahamic phrasing calques; render Vedic metaphysics with philosophical clarity."
    ],
    "eu": [
        "BASQUE THEOLOGICAL & GRAMMATICAL PRECISION:",
        "- 'Disciple' (śiṣya): Translate as 'dizipulu' or 'ikasle', NEVER as 'diziplina' (which means discipline/order).",
        "- 'Afflictions': Translate as 'atsekabe' or 'nahigabe', NEVER as 'afekzio' (affection).",
        "- 'Līlā' / 'Divine Pastimes': Do NOT use mundane words like 'denborapasa' (hobby) or 'jolas' (game/play). Use 'ekintza jainkotiarrak' (divine deeds/acts) or 'līlā jainkotiarrak'.",
        "- 'Providence' (dhātrā): Prefer 'Jainkozko antolamenduak' (Divine arrangement) over Western Christian 'Probidentziak'.",
        "- Idiom & Syntax: Do not use transitive 'dastatu' for 'tastes sweet' (use 'zapore gozoagoa du'). Place descriptive adjectives after nouns ('egoitza transzendental auto-distiratsuan', 'urrezko koroa') and use locative cases for meditation ('Goi Egia horretan meditatzen dugu')."
    ],
    "lb": [
        "LUXEMBOURGISH LITERARY & THEOLOGICAL PRECISION:",
        "- Sages: Translate 'sage/seer' as 'Weisen' (NEVER 'Salbei' which is the cooking herb sage!).",
        "- Divine Pastimes: Translate 'līlā' as 'gëttlech Doten' or 'helleg Spiller' (never 'Zäitverdreif')."
    ],
    "ro": [
        "ROMANIAN LITERARY & THEOLOGICAL PRECISION:",
        "- Self-Effulgent (svarāṭ): Translate as 'auto-strălucitor' or 'pe deplin independent' (NEVER 'auto-efervescent' which means fizzy soda!).",
        "- Divine Pastimes: Translate 'līlā' as 'jocuri divine' or 'fapte sfinte' (never 'hobby' or 'amuzament')."
    ],
    "sw": [
        "SWAHILI (KISWAHILI) BANTU GRAMMAR & THEOLOGICAL PRECISION:",
        "- Vedic Sages: Translate 'sages/ṛṣis' as 'Wenye Hekima' or 'Wataalamu wa Kiroho' (NEVER Abrahamic 'Manabii' = prophets!).",
        "- Divine Pastimes: Translate 'līlā' as 'matendo matakatifu' or 'līlā ya kiungu' (NEVER casual 'michezo' = sports/games)."
    ],
    "ku-Latn": [
        "KURDISH KURMANJI (LATIN) LITERARY & THEOLOGICAL PRECISION:",
        "- Transcendental: Translate 'transcendental' as 'der-cîhanî' (NEVER raw English 'transendental').",
        "- Providence: Translate 'Providence' as 'Qedera Xwedayî' or 'Parastina Xwedê'.",
        "- Sages: Translate 'seers/ṛṣis' as 'bînerên zana' or 'rîşî'."
    ],
    "af": [
        "AFRIKAANS LITERARY & THEOLOGICAL PRECISION:",
        "- V2 Word Order: In subordinate clause constructions with 'het', ensure proper verb-second ordering ('Nadat dit ... gevloei het, het dit ... verkry').",
        "- Theological Terms: Translate 'līlā' as 'goddelike spel' or 'goddelike dade' (NEVER 'tydverdryf' or 'stokperdjie').",
        "- Avoid Irony Calques: Translate 'blessed with a short lifespan' as 'toegedeel met slegs 'n kort lewensduur' or 'het slegs 'n kort lewe' (NOT 'geseënd').",
        "- Idiom: Use 'Vertel ons asseblief' for 'Pray tell us'."
    ],
    "tl": [
        "TAGALOG / FILIPINO LITERARY & THEOLOGICAL PRECISION:",
        "- Write in elevated literary Filipino/Tagalog (avoid Taglish code-switching and English loanwords like 'Probidensya'—use 'Banal na Kalooban' for Providence).",
        "- Sacred Lexicon & Calques: Translate 'līlā/pastimes' as 'mga banal na gawain' or 'divinong līlā' (NEVER 'libangan' = hobby or 'laro' = game), 'sages' as 'mga pantas', and 'blessed with a short lifespan' as 'mayroon lamang maikling buhay' (NEVER 'pinagpala')."
    ],
    "fil": [
        "FILIPINO LITERARY & THEOLOGICAL PRECISION:",
        "- Write in elevated literary Filipino/Tagalog (avoid Taglish code-switching and English loanwords like 'Probidensya'—use 'Banal na Kalooban' for Providence).",
        "- Sacred Lexicon & Calques: Translate 'līlā/pastimes' as 'mga banal na gawain' or 'divinong līlā' (NEVER 'libangan' = hobby or 'laro' = game), 'sages' as 'mga pantas', and 'blessed with a short lifespan' as 'mayroon lamang maikling buhay' (NEVER 'pinagpala')."
    ],
    "lus": [
        "MIZO THEOLOGICAL & LITERARY PRECISION:",
        "- Cosmic Illusion: Translate 'cosmic illusion' as 'mithmuh dawt' or 'khawvel dawt' (NEVER simple lies).",
        "- Divine Abode: Translate 'transcendental abode' as 'chenna hmun thianghlim' or 'pâwnlam chenna hmun'.",
        "- Lifespan & Purity: Translate 'blessed with a short lifespan' as 'dam chhung tawi te chauh an nei' (avoid blessing calque), and avoid raw English loanwords."
    ],
    "vi": [
        "VIETNAMESE LITERARY & THEOLOGICAL PRECISION:",
        "- 'Līlā' / 'Divine Pastimes': NEVER translate as 'thú tiêu khiển' (casual hobby/amusement). Use 'những hành trạng thiêng liêng' or 'những hoạt động thiêng liêng'.",
        "- 'Sages' (ṛṣis): Translate as 'các bậc hiền triết' or 'các vị thánh hiền' (NEVER Buddhist monks 'nhà sư' or 'tăng lữ').",
        "- 'Thoughtful' (bhāvukāḥ): Translate as 'sâu sắc' or 'trầm tư' (profound/contemplative), NEVER 'chu đáo' (socially considerate/hospitable).",
        "- 'Threefold' (tri-sargaḥ): Translate as 'ba loại' or 'ba phương diện' (three types/modes), NEVER 'ba lần' (three times).",
        "- Avoid Literal Irony Calques: Do NOT translate ironic English 'blessed with a short lifespan' as 'được ban phước với tuổi thọ ngắn ngủi'; write 'chỉ có tuổi thọ ngắn ngủi'. Maintain elevated Sino-Vietnamese scriptural register."
    ]
}

def get_processed_lines(code: str, name: str) -> list:
    if code == "en":
        return ["ENGLISH GOLD STANDARD SOURCE REFERENCE."]

    if code in EMPIRICAL_REMEDIATIONS:
        lines = list(EMPIRICAL_REMEDIATIONS[code])
    else:
        rule_key = code
        if code == "zh":
            rule_key = "zh-CN"
        elif code == "ckb":
            rule_key = "ku-arab"
        elif code == "ku-Latn":
            rule_key = "ku"
        elif code == "fil":
            rule_key = "tl"

        raw_text = rulebook.get(rule_key, "").strip()
        if raw_text:
            lines = [l.strip() for l in raw_text.split("\n") if l.strip()]
        else:
            lines = [
                f"{name.upper()} SACRED LITERARY PRECISION:",
                f"- Produce an elevated, grammatically flawless translation in {name}.",
                "- Translate 'līlā' as sacred divine pastimes/acts (NEVER as casual sports or games).",
                "- Render Vedic ṛṣis as sages/seers, never Abrahamic prophets."
            ]

    # Enforce Group Directives
    if code in INDIAN_CODES:
        has_purity = any("SCRIPT PURITY" in line or "native script" in line.lower() for line in lines)
        if not has_purity:
            lines.append(INDIAN_SCRIPT_PURITY_NOTE)
    elif code in NON_INDIAN_NON_LATIN:
        has_iast = any("MANDATORY IAST" in line or "IAST INTEGRATION" in line for line in lines)
        if not has_iast:
            lines.append(NON_INDIAN_NON_LATIN_NOTE)
    else:
        has_iast = any("IAST INTEGRATION" in line or "Roman IAST" in line for line in lines)
        if not has_iast:
            lines.append(LATIN_SCRIPT_NOTE)

    return lines

# Build the 3 Master Groups
indian_group = {}
non_indian_non_latin_group = {}
latin_group = {}

for code, name in sorted(official_langs.items()):
    lines = get_processed_lines(code, name)
    if code in INDIAN_CODES:
        indian_group[code] = lines
    elif code in NON_INDIAN_NON_LATIN:
        non_indian_non_latin_group[code] = lines
    else:
        latin_group[code] = lines

print(f"Group 1: indian_languages count = {len(indian_group)} (Expected: 38)")
print(f"Group 2: non_indian_non_latin_languages count = {len(non_indian_non_latin_group)} (Expected: 25)")
print(f"Group 3: latin_languages count = {len(latin_group)} (Expected: 67)")

assert len(indian_group) == 38, f"Expected 38, got {len(indian_group)}"
assert len(non_indian_non_latin_group) == 25, f"Expected 25, got {len(non_indian_non_latin_group)}"
assert len(latin_group) == 67, f"Expected 67, got {len(latin_group)}"
assert len(indian_group) + len(non_indian_non_latin_group) + len(latin_group) == 130

master_grouped_remediations = {
    "indian_languages": indian_group,
    "non_indian_non_latin_languages": non_indian_non_latin_group,
    "latin_languages": latin_group
}

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(master_grouped_remediations, f, ensure_ascii=False, indent=2)

print(f"Successfully compiled and saved 3-group categorized config to: {OUTPUT_FILE}")
