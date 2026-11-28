import os
import time
import json
import logging
import concurrent.futures
from pathlib import Path
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(threadName)s: %(message)s')
logger = logging.getLogger(__name__)

import argparse

SCRIPT_DIR = Path(__file__).parent.resolve()
PROJECT_ROOT = SCRIPT_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"
JSONS_ROOT = SRC_DIR / "jsons"

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(SCRIPT_DIR / "gcp_vertexai_key.json")
client = genai.Client(vertexai=True, project="gcv1-505014", location="us-central1")
MODEL_ID = "gemini-2.5-flash"
MAX_WORKERS = 5

safety_settings = [
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
    types.SafetySetting(category=types.HarmCategory.HARM_CATEGORY_HARASSMENT, threshold=types.HarmBlockThreshold.BLOCK_NONE),
]

LANGUAGES = [
    # --- Existing Languages (Both Native and IAST) ---
    {"code": "af", "name": "Afrikaans"},
    {"code": "af-iast", "name": "Afrikaans with IAST Transliteration"},
    {"code": "sq", "name": "Albanian"},
    {"code": "sq-iast", "name": "Albanian with IAST Transliteration"},
    {"code": "hy", "name": "Armenian"},
    {"code": "hy-iast", "name": "Armenian with IAST Transliteration"},
    {"code": "az", "name": "Azerbaijani"},
    {"code": "az-iast", "name": "Azerbaijani with IAST Transliteration"},
    {"code": "eu", "name": "Basque"},
    {"code": "eu-iast", "name": "Basque with IAST Transliteration"},
    {"code": "be", "name": "Belarusian"},
    {"code": "be-iast", "name": "Belarusian with IAST Transliteration"},
    {"code": "bs", "name": "Bosnian"},
    {"code": "bs-iast", "name": "Bosnian with IAST Transliteration"},
    {"code": "bg", "name": "Bulgarian"},
    {"code": "bg-iast", "name": "Bulgarian with IAST Transliteration"},
    {"code": "ca", "name": "Catalan"},
    {"code": "ca-iast", "name": "Catalan with IAST Transliteration"},
    {"code": "hr", "name": "Croatian"},
    {"code": "hr-iast", "name": "Croatian with IAST Transliteration"},
    {"code": "cs", "name": "Czech"},
    {"code": "cs-iast", "name": "Czech with IAST Transliteration"},
    {"code": "da", "name": "Danish"},
    {"code": "da-iast", "name": "Danish with IAST Transliteration"},
    {"code": "nl", "name": "Dutch"},
    {"code": "nl-iast", "name": "Dutch with IAST Transliteration"},
    {"code": "en", "name": "English"},
    {"code": "en-iast", "name": "English with IAST Transliteration"},
    {"code": "et", "name": "Estonian"},
    {"code": "et-iast", "name": "Estonian with IAST Transliteration"},
    {"code": "fil", "name": "Filipino"},
    {"code": "fil-iast", "name": "Filipino with IAST Transliteration"},
    {"code": "fi", "name": "Finnish"},
    {"code": "fi-iast", "name": "Finnish with IAST Transliteration"},
    {"code": "fr", "name": "French"},
    {"code": "fr-iast", "name": "French with IAST Transliteration"},
    {"code": "gl", "name": "Galician"},
    {"code": "gl-iast", "name": "Galician with IAST Transliteration"},
    {"code": "ka", "name": "Georgian"},
    {"code": "ka-iast", "name": "Georgian with IAST Transliteration"},
    {"code": "de", "name": "German"},
    {"code": "de-iast", "name": "German with IAST Transliteration"},
    {"code": "el", "name": "Greek"},
    {"code": "el-iast", "name": "Greek with IAST Transliteration"},
    {"code": "ht", "name": "Haitian Creole"},
    {"code": "ht-iast", "name": "Haitian Creole with IAST Transliteration"},
    {"code": "hu", "name": "Hungarian"},
    {"code": "hu-iast", "name": "Hungarian with IAST Transliteration"},
    {"code": "is", "name": "Icelandic"},
    {"code": "is-iast", "name": "Icelandic with IAST Transliteration"},
    {"code": "ig", "name": "Igbo"},
    {"code": "ig-iast", "name": "Igbo with IAST Transliteration"},
    {"code": "id", "name": "Indonesian"},
    {"code": "id-iast", "name": "Indonesian with IAST Transliteration"},
    {"code": "it", "name": "Italian"},
    {"code": "it-iast", "name": "Italian with IAST Transliteration"},
    {"code": "jv", "name": "Javanese"},
    {"code": "jv-iast", "name": "Javanese with IAST Transliteration"},
    {"code": "kk", "name": "Kazakh"},
    {"code": "kk-iast", "name": "Kazakh with IAST Transliteration"},
    {"code": "ky", "name": "Kyrgyz"},
    {"code": "ky-iast", "name": "Kyrgyz with IAST Transliteration"},
    {"code": "lv", "name": "Latvian"},
    {"code": "lv-iast", "name": "Latvian with IAST Transliteration"},
    {"code": "lt", "name": "Lithuanian"},
    {"code": "lt-iast", "name": "Lithuanian with IAST Transliteration"},
    {"code": "mk", "name": "Macedonian"},
    {"code": "mk-iast", "name": "Macedonian with IAST Transliteration"},
    {"code": "ms", "name": "Malay"},
    {"code": "ms-iast", "name": "Malay with IAST Transliteration"},
    {"code": "mt", "name": "Maltese"},
    {"code": "mt-iast", "name": "Maltese with IAST Transliteration"},
    {"code": "mi", "name": "Maori"},
    {"code": "mi-iast", "name": "Maori with IAST Transliteration"},
    {"code": "no", "name": "Norwegian"},
    {"code": "no-iast", "name": "Norwegian with IAST Transliteration"},
    {"code": "pl", "name": "Polish"},
    {"code": "pl-iast", "name": "Polish with IAST Transliteration"},
    {"code": "pt", "name": "Portuguese"},
    {"code": "pt-iast", "name": "Portuguese with IAST Transliteration"},
    {"code": "ro", "name": "Romanian"},
    {"code": "ro-iast", "name": "Romanian with IAST Transliteration"},
    {"code": "ru", "name": "Russian"},
    {"code": "ru-iast", "name": "Russian with IAST Transliteration"},
    {"code": "sm", "name": "Samoan"},
    {"code": "sm-iast", "name": "Samoan with IAST Transliteration"},
    {"code": "sr", "name": "Serbian"},
    {"code": "sr-iast", "name": "Serbian with IAST Transliteration"},
    {"code": "sk", "name": "Slovak"},
    {"code": "sk-iast", "name": "Slovak with IAST Transliteration"},
    {"code": "sl", "name": "Slovenian"},
    {"code": "sl-iast", "name": "Slovenian with IAST Transliteration"},
    {"code": "so", "name": "Somali"},
    {"code": "so-iast", "name": "Somali with IAST Transliteration"},
    {"code": "es", "name": "Spanish"},
    {"code": "es-iast", "name": "Spanish with IAST Transliteration"},
    {"code": "su", "name": "Sundanese"},
    {"code": "su-iast", "name": "Sundanese with IAST Transliteration"},
    {"code": "sw", "name": "Swahili"},
    {"code": "sw-iast", "name": "Swahili with IAST Transliteration"},
    {"code": "sv", "name": "Swedish"},
    {"code": "sv-iast", "name": "Swedish with IAST Transliteration"},
    {"code": "tr", "name": "Turkish"},
    {"code": "tr-iast", "name": "Turkish with IAST Transliteration"},
    {"code": "uk", "name": "Ukrainian"},
    {"code": "uk-iast", "name": "Ukrainian with IAST Transliteration"},
    {"code": "uz", "name": "Uzbek"},
    {"code": "uz-iast", "name": "Uzbek with IAST Transliteration"},
    {"code": "vi", "name": "Vietnamese"},
    {"code": "vi-iast", "name": "Vietnamese with IAST Transliteration"},
    {"code": "cy", "name": "Welsh"},
    {"code": "cy-iast", "name": "Welsh with IAST Transliteration"},
    {"code": "yo", "name": "Yoruba"},
    {"code": "yo-iast", "name": "Yoruba with IAST Transliteration"},
    {"code": "zu", "name": "Zulu"},
    {"code": "zu-iast", "name": "Zulu with IAST Transliteration"},

    # --- Newly Added Languages (IAST Only) ---
    {"code": "am-iast", "name": "Amharic with IAST Transliteration"},
    {"code": "ar-iast", "name": "Arabic with IAST Transliteration"},
    {"code": "ceb-iast", "name": "Cebuano with IAST Transliteration"},
    {"code": "co-iast", "name": "Corsican with IAST Transliteration"},
    {"code": "eo-iast", "name": "Esperanto with IAST Transliteration"},
    {"code": "fa-iast", "name": "Persian with IAST Transliteration"},
    {"code": "fy-iast", "name": "Frisian with IAST Transliteration"},
    {"code": "ga-iast", "name": "Irish with IAST Transliteration"},
    {"code": "gd-iast", "name": "Scots Gaelic with IAST Transliteration"},
    {"code": "ha-iast", "name": "Hausa with IAST Transliteration"},
    {"code": "haw-iast", "name": "Hawaiian with IAST Transliteration"},
    {"code": "he-iast", "name": "Hebrew with IAST Transliteration"},
    {"code": "hmn-iast", "name": "Hmong with IAST Transliteration"},
    {"code": "ja-iast", "name": "Japanese with IAST Transliteration"},
    {"code": "ko-iast", "name": "Korean with IAST Transliteration"},
    {"code": "ku-iast", "name": "Kurdish with IAST Transliteration"},
    {"code": "la-iast", "name": "Latin with IAST Transliteration"},
    {"code": "lb-iast", "name": "Luxembourgish with IAST Transliteration"},
    {"code": "lo-iast", "name": "Lao with IAST Transliteration"},
    {"code": "mg-iast", "name": "Malagasy with IAST Transliteration"},
    {"code": "mn-iast", "name": "Mongolian with IAST Transliteration"},
    {"code": "my-iast", "name": "Myanmar (Burmese) with IAST Transliteration"},
    {"code": "ny-iast", "name": "Chichewa with IAST Transliteration"},
    {"code": "ps-iast", "name": "Pashto with IAST Transliteration"},
    {"code": "si-iast", "name": "Sinhala with IAST Transliteration"},
    {"code": "sn-iast", "name": "Shona with IAST Transliteration"},
    {"code": "st-iast", "name": "Sesotho with IAST Transliteration"},
    {"code": "tg-iast", "name": "Tajik with IAST Transliteration"},
    {"code": "th-iast", "name": "Thai with IAST Transliteration"},
    {"code": "xh-iast", "name": "Xhosa with IAST Transliteration"},
    {"code": "yi-iast", "name": "Yiddish with IAST Transliteration"},
    {"code": "zh-cn-iast", "name": "Chinese (Simplified) with IAST Transliteration"},
    {"code": "zh-tw-iast", "name": "Chinese (Traditional) with IAST Transliteration"}
]

def get_unified_prompt(target_language: str) -> str:
    # Determine if this is an IAST file based on the target_language string
    if "IAST" in target_language:
        iast_note = "CRITICAL: This is an IAST file. The output MUST BE 100% PURE IAST (Standard Latin characters with diacritical marks). DO NOT include the native script. DO NOT put mixed scripts in parentheses."
    else:
        iast_note = f"CRITICAL: Phonetically TRANSLITERATE the text into the pure native script of {target_language}. DO NOT include English/Latin characters or parenthetical Romanizations."

    return f"""
        You are an expert translator, Vedic scholar, and HTML formatter specializing in Sanatan Dharma texts.
        You are provided with a JSON object containing two sections: "translate" and "transliterate". 
        Your task is to process this JSON into **{target_language}** with absolute precision.

        ### 1. TRANSLATE SECTION RULES:
        - Translate the text values into the native language and script of {target_language}.
        - Maintain the reverent and spiritual tone of the original text.
        - CRITICAL SCRIPT RULE: Use ONLY the pure native script of the target language. You MUST NOT append Romanized, Latin, or English transliterations in parentheses (e.g., NEVER output "NativeText (Romanized)").

        ### 2. TRANSLITERATE SECTION RULES:
        - Phonetically TRANSLITERATE the Sanskrit/Odia text into the script of {target_language}. 
        - DO NOT translate the meaning of the words in this section, only their sounds.
        - {iast_note}

        ### 3. STRICT HTML & FORMATTING GUARDRAILS:
        - The input contains HTML tags (e.g., `<b>`, `<span>`, `<br>`, `<br/>`). You MUST preserve these tags exactly as they appear.
        - DO NOT translate or alter HTML attributes or CSS classes. For example, if the input is `<span class="bg-yellow-200 px-1 rounded">Vishnum</span>`, the output must retain `<span class="bg-yellow-200 px-1 rounded">` perfectly intact, altering only the word "Vishnum" according to the section rules.
        - Preserve all Devanagari Dandas (`।` and `॥`) exactly as they are. Do not replace them with standard periods.
        - Preserve all brackets and mathematical symbols exactly (e.g., `] * 3 times` should only translate the word "times").
        - ALWAYS use standard Western digits (0-9) for all numbers.

        ### 4. OUTPUT FORMAT:
        - Return ONLY a valid JSON object.
        - The JSON must maintain the EXACT same nested structure, keeping the top-level keys "translate" and "transliterate", and all sub-keys identical to the input.
    """

def fetch_translation(lang: dict, base_data: dict, out_dir: Path):
    lang_code, lang_name = lang["code"], lang["name"]
    output_json = out_dir / f"{lang_code}_base.json"

    if output_json.exists():
        logger.info(f"Skipping {lang_name} - JSON already exists.")
        return

    logger.info(f"Fetching translation for: {lang_name}...")
    prompt = get_unified_prompt(lang_name)
    config = types.GenerateContentConfig(temperature=0.1, response_mime_type="application/json", safety_settings=safety_settings)
    
    # Send only translate and transliterate sections to the model
    payload_to_translate = {
        "translate": base_data.get("translate", {}),
        "transliterate": base_data.get("transliterate", {})
    }

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_ID, 
                contents=[prompt, json.dumps(payload_to_translate, ensure_ascii=False)], 
                config=config
            )
            response_json = json.loads(response.text)
            
            # Re-attach metadata
            final_output = {
                "meta": base_data.get("meta", {}),
                "translate": response_json.get("translate", {}),
                "transliterate": response_json.get("transliterate", base_data.get("transliterate", {}))
            }
            
            with open(output_json, "w", encoding="utf-8") as f:
                json.dump(final_output, f, ensure_ascii=False, indent=2)
            logger.info(f"Success! Saved {lang_code}_base.json")
            return
        except Exception as e:
            if attempt < 2:
                time.sleep(2 ** attempt)
            else:
                logger.error(f"Failed {lang_name}: {str(e)}")

def main():
    parser = argparse.ArgumentParser(description="Generate 130 language JSONs for a Bhagavatam Chapter")
    parser.add_argument("--skandha", type=int, default=1, help="Skandha number (1-12)")
    parser.add_argument("--chapter", type=int, default=1, help="Chapter number")
    args = parser.parse_args()

    ch_str = f"ch{args.chapter:02d}"
    chapter_dir = JSONS_ROOT / f"sk{args.skandha}" / ch_str
    en_base_file = chapter_dir / "en_base.json"

    if not en_base_file.exists():
        logger.error(f"English base file not found at: {en_base_file}")
        return

    with open(en_base_file, "r", encoding="utf-8") as f:
        base_data = json.load(f)
        
    logger.info(f"Loaded {en_base_file}. Starting parallel translation for {len(LANGUAGES)} languages...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(fetch_translation, lang, base_data, chapter_dir): lang for lang in LANGUAGES}
        for future in concurrent.futures.as_completed(futures):
            future.result()

if __name__ == "__main__":
    main()