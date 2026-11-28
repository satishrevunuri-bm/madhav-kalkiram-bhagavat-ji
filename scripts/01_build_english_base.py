# -*- coding: utf-8 -*-
"""
Generates the pristine, authoritative Gold Standard English Base JSON
for Srimad Bhagavata Mahapurana: Skandha 1, Chapter 1 (Verses 1-23).
Free of third-party copyrighted commentary, faithful to Sanskrit grammar and traditional Vaishnava acharyas.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
OUTPUT_DIR = BASE_DIR / "src" / "jsons" / "sk1" / "ch01"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHAPTER_DATA = {
    "meta": {
        "skandha_num": 1,
        "chapter_num": 1,
        "total_verses": 23,
        "canto_name_sanskrit": "प्रथमः स्कन्धः",
        "chapter_name_sanskrit": "अथ प्रथमोऽध्यायः - शौनकादीनां प्रश्नः",
        "chapter_title_en": "Questions by the Sages",
        "prev_chapter_url": "",
        "next_chapter_url": "sb_1_2"
    },
    "translate": {
        "canto_badge": "Canto 1 · Creation (Adhikāra-līlā)",
        "chapter_badge": "Chapter 1 · 23 Shlokas",
        "canto_title": "Canto 1: Creation",
        "chapter_title": "Chapter 1: Questions by the Sages",
        "chapter_overview_label": "Chapter Overview",
        "chapter_intro": "In the sacred and transcendent forest of Naimiṣāraṇya, revered sages headed by Kulapati Śaunaka perform a thousand-year sacrifice for universal welfare. Greeting the venerable Śrīla Sūta Gosvāmī with profound esteem, they put forth six fundamental philosophical questions concerning the ultimate destiny of humanity, the essence of all revealed scriptures, the supreme purpose of Śrī Kṛṣṇa's transcendental advent, and the eternal shelter of Dharma upon the Lord's return to His supreme realm.",
        "view_mode_label": "View:",
        "mode_all_btn": "All",
        "mode_shloka_btn": "📿 Shlokas",
        "mode_meaning_btn": "📖 Meaning",
        "verses_label": "Verses:",
        "shloka_prefix": "Shloka",
        "synonyms_label": "Word Meanings",
        "translation_label": "Translation",
        "prev_chapter_btn": "Previous Chapter",
        "next_chapter_btn": "Next Chapter",
        "contents_btn": "All Chapters",
        "back_to_top_btn": "Back to Top",
        "colophon_sanskrit": "॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां प्रथमस्कन्धे प्रथमोऽध्यायः ॥",
        "colophon_translation": "Thus ends the First Chapter of the First Canto of the glorious Śrīmad Bhāgavata Mahāpurāṇa, entitled \"Questions by the Sages.\"",
        
        # --- VERSE 1 ---
        "v1_synonyms": "om—O Supreme Absolute; namaḥ—reverent prostrations and humble surrender; bhagavate—unto Bhagavān, the All-Loving Supreme Lord; vāsudevāya—unto Śrī Vāsudeva (Śrī Kṛṣṇa, the indwelling Soul of all creation); janma-ādi—creation, sustenance, and dissolution; asya—of this cosmic universe; yataḥ—from whom; anvayāt—directly (as the conscious source); itarataḥ—indirectly (through cosmic principles); ca—and; artheṣu—in all manifest reality; abhijñaḥ—ever omniscient and cognizant; svarāṭ—fully self-effulgent and independent; tene—revealed; brahma—the sacred Vedic wisdom; hṛdā—through the heart; yaḥ—who; ādi-kavaye—unto Brahmā; muhyanti—are confounded; yat—concerning whom; sūrayaḥ—great seers and celestial beings; tejaḥ-vāri-mṛdām—of fire (light), water, and earth; yathā—just as; vinimayaḥ—mutual superimposition and illusion (as a mirage over desert sands, or a polished crystal floor mistaken for water); yatra—wherein; tri-sargaḥ—the threefold cosmic creation of the material modes; amṛṣā—appears real, though transient; dhāmnā—by His transcendental abode and divine glory; svena—His own; sadā—eternally; nirasta-kuhakam—forever dispelling all illusion; satyam param—the Supreme Truth (Sākṣāt Parabrahma); dhīmahi—we meditate upon.",
        "v1_translation": "Oṁ. With profound reverence and devotion, we offer our humble obeisances unto Bhagavān Śrī Vāsudeva. We meditate upon that Supreme, Transcendent Truth—the primeval source from whom originates the creation, sustenance, and dissolution of this manifested universe. He is directly and indirectly cognizant of all that exists, ever self-effulgent and completely independent. It is He who, through the heart, revealed the sacred Vedic wisdom unto Brahmā—a mystery that confounds even the wisest seers and celestial beings. Just as light, water, and earth give rise to mutual illusions—such as a mirage of water shimmering over desert sands, or a polished crystal floor mistaken for water—so too does this threefold material creation appear real only by His divine presence and reality. Eternally established in His self-effulgent transcendental abode, forever dispelling all cosmic illusion—upon that Supreme Truth (Sākṣāt Parabrahma), we meditate.",

        # --- VERSE 2 ---
        "v2_synonyms": "dharmaḥ—pure spiritual dharma; projjhita—completely rejected and cast aside; kaitavaḥ—motivated by deceit, worldly ambition, or desire for liberation; atra—herein (in this scripture); paramaḥ—the supreme and unalloyed; nirmatsarāṇām—of those entirely devoid of envy; satām—of noble, pure-hearted souls; vedyam—understandable and knowable; vāstavam—real and eternal; atra—here; vastu—the Supreme Substance; śivadam—bestowing supreme auspiciousness and grace; tāpa-traya-unmūlanam—uprooting the threefold miseries of existence; śrīmad-bhāgavate—in the glorious Śrīmad Bhāgavata Mahāpurāṇa; mahā-muni-kṛte—compiled by the venerable Maharṣi Vedavyāsa; kim vā—what need is there; paraiḥ—with other scriptures; īśvaraḥ—the Supreme Lord; sadyaḥ—at once; hṛdi—within the heart; avarudhyate—becomes lovingly bound and realized; atra—herein; kṛtibhiḥ—by pious and devout souls; śuśrūṣubhiḥ—by those eager to hear with reverence; tat-kṣaṇāt—that very moment.",
        "v2_translation": "Completely casting aside all selfish, deceptive, and reward-seeking motives, this glorious Śrīmad-Bhāgavatam proclaims the supreme, spotless spiritual Dharma. This eternal truth is meant for pure-hearted, saintly souls who are completely free from envy. Herein is revealed the ultimate Reality that bestows absolute auspiciousness and permanently uproots the threefold miseries of material existence. Compiled by the venerable Maharṣi Vedavyāsa in the zenith of his spiritual realization, what need is there for any other scripture? The very moment an earnest soul hears this divine message with loving reverence, the Supreme Lord becomes affectionately bound and realized within the heart.",

        # --- VERSE 3 ---
        "v3_synonyms": "nigama-kalpa-taroḥ—of the desire-tree of all Vedic wisdom; galitam phalam—the fully ripened, sweet fruit; śuka-mukhāt—from the holy lips of the liberated sage Śrī Śukadeva; amṛta-drava-saṁyutam—saturated with the nectarean fluid of immortality and divine love; pibata—drink deeply and relish; bhāgavatam—the ambrosia of the Bhāgavatam; rasam—the quintessence of spiritual emotion; ālayam—till liberation, or unceasingly; muhuḥ—again and again; aho—O!; rasikāḥ—connoisseurs of divine nectar; bhuvi—on this earth; bhāvukāḥ—thoughtful and devoted souls.",
        "v3_translation": "O connoisseurs of divine nectar, O thoughtful and devoted souls on earth, drink deeply and unceasingly of the sweet ambrosia of Śrīmad-Bhāgavatam! It is the fully ripened fruit fallen from the wish-yielding tree of the Vedas. Having flowed from the sacred lips of the exalted sage Śrī Śukadeva, it has become imbued with an even greater transcendental sweetness, overflowing with the immortal elixir of pure love for Bhagavān.",

        # --- VERSE 4 ---
        "v4_synonyms": "naimiṣe—in the sacred forest of Naimiṣāraṇya; animiṣa-kṣetre—in that sanctified realm ever dear to the sleeplessly watchful Lord Viṣṇu; ṛṣayaḥ—venerable sages; śaunaka-ādayaḥ—headed by Kulapati Śaunaka; satram—a grand sacrificial rite; svargāya lokāya—for the spiritual welfare and elevation of all worlds; sahasra-samam—lasting for a thousand years; āsata—undertook and performed.",
        "v4_translation": "Once, in the sacred forest of Naimiṣāraṇya—a sanctified realm ever dear to the sleeplessly watchful Lord Viṣṇu—great sages headed by Kulapati Śaunaka assembled to perform a grand sacrifice lasting a thousand years, dedicated to the spiritual welfare and elevation of all worlds.",

        # --- VERSE 5 ---
        "v5_synonyms": "te—they (the sages); ekadā—one morning; tu—then; munayaḥ—the sages; prātaḥ—at dawn; huta-huta-agnayaḥ—having reverently completed their offerings into the sacred sacrificial fires; sat-kṛtam—warmly and reverently honored; sūtam—Śrīla Sūta Gosvāmī; āsīnam—seated comfortably upon an elevated seat of honor; papracchuḥ—inquired; idam—this; ādarāt—with profound reverence and humility.",
        "v5_translation": "One morning, having reverently completed their offerings into the sacred sacrificial fires, the sages offered an elevated seat of honor to the learned Śrīla Sūta Gosvāmī and, with hearts full of humility and respect, addressed him with deep reverence.",

        # --- VERSE 6 ---
        "v6_synonyms": "ṛṣayaḥ ūcuḥ—the venerable sages said; tvayā—by you; khalu—indeed; purāṇāni—all the ancient sacred Purāṇas; sa-itihāsāni—along with the divine epics and histories; ca—and; anagha—O sinless and pure one; ākhyātāni—faithfully expounded; api—also; adhītāni—studied and lived diligently; dharma-śāstrāṇi—the eternal codes of righteous conduct; yāni—which; uta—furthermore.",
        "v6_translation": "The sages said: O sinless and revered Sūta, you have faithfully studied, lived, and expounded all the sacred Purāṇas, the ancient epics, and the eternal codes of Dharma.",

        # --- VERSE 7 ---
        "v7_synonyms": "yāni—which; veda-vidām—of those versed in the sacred Vedic lore; śreṣṭhaḥ—the foremost; bhagavān—the venerable; bādarāyaṇaḥ—Maharṣi Vedavyāsa; anye—others; ca—and; munayaḥ—enlightened sages; sūta—O Sūta; parāvara-vidaḥ—those who comprehend both the visible world and the highest spiritual Reality; viduḥ—understand.",
        "v7_translation": "You are fully conversant with all that is known by the foremost among Vedic seers, the venerable Maharṣi Bādarāyaṇa Vyāsa, as well as the deep wisdom of other enlightened sages who know both the visible world and the highest spiritual Reality.",

        # --- VERSE 8 ---
        "v8_synonyms": "vettha—you know; tvam—you; saumya—O gentle and gracious sage; tat sarvam—all those profound truths; tattvataḥ—truly, in their innermost essence; tat-anugrahāt—by the grace and blessings of your preceptors; brūyuḥ—they naturally impart; snigdhasya—unto an affectionate, sincere, and pure-hearted; śiṣyasya—disciple; guravaḥ—loving spiritual preceptors; guhyam—confidential and secret realizations; api—even; uta—indeed.",
        "v8_translation": "O gentle and gracious sage, you truly know the innermost essence of all these profound truths through the blessings of your preceptors. For loving spiritual masters naturally reveal even their most guarded and confidential realizations to a devoted and pure-hearted disciple.",

        # --- VERSE 9 ---
        "v9_synonyms": "tatra tatra—in each of those sacred scriptures; añjasā—clearly and conclusively; āyuṣman—O blessed with long life; bhavatā—by your good self; yat—which; viniścitam—ascertained with certainty; puṁsām—for all mankind; ekāntataḥ—the absolute, unconditional; śreyaḥ—supreme spiritual good; tat—that; naḥ—unto us; śaṁsitum arhasi—you ought kindly to reveal.",
        "v9_translation": "Therefore, O venerable one blessed with long life, we earnestly pray that you clearly reveal unto us that which you have ascertained with certainty to be the ultimate, unconditional good (śreyas) for the soul of mankind.",

        # --- VERSE 10 ---
        "v10_synonyms": "prāyeṇa—mostly; alpa-āyuṣaḥ—short of lifespan; sabhya—O noble sage; kalau—in this iron age of Kali; asmin—in this; yuge—age; janāḥ—people; mandāḥ—sluggish and unaspiring toward spiritual life; sumanda-matayaḥ—misguided and confused in intellect; manda-bhāgyāḥ—spiritually unfortunate; hi—certainly; upadrutāḥ—constantly afflicted by anxieties and disturbances.",
        "v10_translation": "O noble sage, in this current age of Kali, human beings are blessed with only a short lifespan. People are naturally restless, sluggish toward spiritual life, easily misguided, unfortunate, and constantly tormented by anxieties and afflictions.",

        # --- VERSE 11 ---
        "v11_synonyms": "bhūrīṇi—innumerable; bhūri-karmāṇi—prescribing manifold duties; śrotavyāni—to be studied and heard; vibhāgaśaḥ—by systematic division; ataḥ—therefore; sādho—O virtuous and saintly sage; atra—in these teachings; yat—which; sāram—the pure essence; samuddhṛtya—extracting; manīṣayā—by your illumined wisdom; brūhi—please speak; bhadrāya—for the auspicious welfare; bhūtānām—of all living beings; yena—by which; ātmā—the soul; samprasīdati—becomes completely serene, joyous, and fulfilled.",
        "v11_translation": "The scriptures are vast and prescribe manifold duties that are difficult to comprehend and practice. Therefore, O virtuous soul, please extract by your illumined wisdom the very essence of all teachings for the auspicious welfare of all beings, so that the soul may find complete peace and fulfillment.",

        # --- VERSE 12 ---
        "v12_synonyms": "sūta—O Sūta; jānāsi—you know; bhadram te—may all auspicious blessings be unto you; bhagavān—the Supreme Lord; sātvatām patiḥ—the Lord and protector of the devotees; devakyām—in the womb of mother Devakī; vasudevasya—from Vasudeva; jātaḥ—appeared; yasya—of whom; cikīrṣayā—with the divine purpose to accomplish.",
        "v12_translation": "O Sūta, all auspicious blessings upon you! You surely know the divine purpose for which Bhagavān Śrī Kṛṣṇa, the Lord and protector of the devotees, appeared from Vasudeva in the womb of mother Devakī.",

        # --- VERSE 13 ---
        "v13_synonyms": "tat—that; naḥ—unto us; śuśrūṣamāṇānām—who are intensely eager to listen; arhasi—you ought; aṅga—O beloved sage; anuvarṇitum—to describe sequentially; yasya—whose; avatāraḥ—divine descent and incarnation; bhūtānām—of all beings; kṣemāya—for the spiritual protection and prosperity; ca—and; bhavāya—for the upliftment and liberation; ca—also.",
        "v13_translation": "We are intensely eager to hear of this. Therefore, beloved sage, kindly narrate unto us the glories of His divine descent, which occurs solely for the protection, spiritual upliftment, and ultimate liberation of all living beings.",

        # --- VERSE 14 ---
        "v14_synonyms": "āpannaḥ—fallen into; saṁsṛtim—the ocean of birth and death; ghorām—dreadful and terrifying; yat-nāma—whose holy name; vivaśaḥ—even helplessly or involuntarily; gṛṇan—uttering or chanting; tataḥ—from that; sadyaḥ—instantly; vimucyeta—becomes delivered and liberated; yat—of whom; bibheti—trembles in fear; svayam—personally; bhayam—fear itself.",
        "v14_translation": "A soul entangled in the terrifying ocean of birth and death is immediately delivered if he even helplessly chants the holy name of the Lord—for fear itself trembles in fear of Him.",

        # --- VERSE 15 ---
        "v15_synonyms": "yat-pāda-saṁśrayāḥ—those who have taken complete shelter at whose lotus feet; sūta—O Sūta; munayaḥ—saintly devotees and sages; praśama-ayanāḥ—abiding in sublime spiritual peace; sadyaḥ—immediately; punanti—purify; upaspṛṣṭāḥ—simply by their holy touch or presence; svardhunī-āpaḥ—the sacred waters of the heavenly celestial river (Gaṅgā); anusevayā—only after continuous bathing and service.",
        "v15_translation": "O Sūta, saintly devotees who have taken complete refuge at the lotus feet of the Lord purify the heart the very moment one comes into their presence, whereas the sacred waters of the celestial Gaṅgā purify only after prolonged bathing and service.",

        # --- VERSE 16 ---
        "v16_synonyms": "kaḥ—who; vā—indeed; bhagavataḥ—of the Supreme Lord; tasya—of Him; puṇya-śloka-īḍya-karmaṇaḥ—whose divine deeds are praised in holy hymns by saintly devotees; śuddhi-kāmaḥ—one yearning for spiritual purity; na śṛṇuyāt—would ever tire of hearing; yaśaḥ—the sanctifying fame; kali-mala-apaham—which eradicates all impurities of the age of Kali.",
        "v16_translation": "Who that truly yearns for spiritual purity would ever tire of hearing the sanctifying glories of the Supreme Lord, whose deeds are celebrated by the most saintly souls and whose holy renown washes away all impurities of the age of Kali?",

        # --- VERSE 17 ---
        "v17_synonyms": "tasya—His; karmāṇi—divine activities and pastimes; udārāṇi—magnanimous and noble; parigītāni—sung with love; sūribhiḥ—by enlightened seers; brūhi—please narrate; naḥ—unto us; śraddadhānānām—who listen with faithful and devoted hearts; līlayā—by His divine sportive will; dadhataḥ—manifesting; kalāḥ—His divine avataras and plenary forms.",
        "v17_translation": "His noble and magnanimous deeds are ever sung with love by enlightened seers. Please narrate them unto us, who listen with faithful and receptive hearts, describing how the Lord manifests His divine avataras.",

        # --- VERSE 18 ---
        "v18_synonyms": "atha—now; ākhyāhi—recount; hareḥ—of Lord Śrī Hari; dhīman—O wise and discerning sage; avatāra-kathāḥ—the accounts of the transcendental avataras; śubhāḥ—all-auspicious; līlāḥ—the divine pastimes; vidadhataḥ—performing; svairam—at His supreme independent will; īśvarasya—of the Supreme Sovereign; ātma-māyayā—by His own spiritual and divine potency.",
        "v18_translation": "Therefore, O wise sage, recount unto us the all-auspicious pastimes of Lord Śrī Hari's transcendental incarnations, through which the Supreme Lord enacts His divine play by His own spiritual potency.",

        # --- VERSE 19 ---
        "v19_synonyms": "vayam—we; tu—indeed; na vitṛpyāmaḥ—can never feel satiated; uttama-śloka-vikrame—in hearing the heroic and wondrous pastimes of the Lord praised by choice divine hymns; yat—which; śṛṇvatām—for those who continuously listen; rasa-jñānām—who appreciate spiritual nectar; svādu svādu—tasting sweeter and sweeter; pade pade—at every succeeding step.",
        "v19_translation": "We can never feel satiated listening to the sublime, wondrous pastimes of the Lord, who is glorified by the highest divine hymns. For those who possess an appetite for spiritual nectar, every word tastes sweeter and fresher at every step!",

        # --- VERSE 20 ---
        "v20_synonyms": "kṛtavān—performed; atha—then; karmāṇi—deeds; saha rāmeṇa—along with Lord Balarāma; keśavaḥ—Lord Keśava (Śrī Kṛṣṇa); ati-martyāni—transcending all mortal capability; bhagavān—the Supreme Lord; gūḍhaḥ—concealing His divinity; kapaṭa-mānuṣaḥ—disguised in a human-like form.",
        "v20_translation": "Concealing His supreme divinity and moving among us disguised as a human being, Lord Keśava, accompanied by Lord Balarāma, performed miraculous deeds far transcending all mortal powers.",

        # --- VERSE 21 ---
        "v21_synonyms": "kalim—the age of Kali; āgatam—arrived; ājñāya—knowing well; kṣetre—in this sacred sanctuary; asmin—in this; vaiṣṇave—sacred to Lord Viṣṇu; vayam—we; āsīnāḥ—seated together; dīrgha-satreṇa—in this extended sacrificial ceremony; kathāyām—in discussions of the divine pastimes; sa-kṣaṇāḥ—blessed with the leisure and golden opportunity; hareḥ—of Lord Śrī Hari.",
        "v21_translation": "Aware that the dark age of Kali has arrived, we have gathered here in this sacred sanctuary of Lord Viṣṇu for this extended sacrifice, counting ourselves blessed with this precious time to immerse our hearts in the divine glories of Śrī Hari.",

        # --- VERSE 22 ---
        "v22_synonyms": "tvam—you; naḥ—unto us; sandarśitaḥ—brought into our sight; dhātrā—by divine Providence; dustaram—most difficult to cross; nistitīrṣatām—desiring to overcome; kalim—the age of Kali; sattva-haram—which robs humanity of its goodness, virtue, and spiritual light; puṁsām—of mankind; karṇa-dhāraḥ—an expert helmsman / captain; iva—like; arṇavam—the vast and perilous ocean.",
        "v22_translation": "We believe that Providence has brought you to us like an expert helmsman to guide those of us who yearn to cross the perilous, turbulent ocean of Kali, an age that robs humanity of its goodness, virtue, and spiritual light.",

        # --- VERSE 23 ---
        "v23_synonyms": "brūhi—tell us; yoga-īśvare—when the Supreme Master of all yoga; kṛṣṇe—Śrī Kṛṣṇa; brahmaṇye—the protector of divine wisdom and piety; dharma-varmaṇi—the divine shield of Dharma; svām kāṣṭhām—unto His own eternal abode; adhunā—now; apete—having departed; dharmaḥ—righteousness and Dharma; kam—whose; śaraṇam—shelter; gataḥ—has gone.",
        "v23_translation": "Pray tell us, O wise one: now that Śrī Kṛṣṇa, the Supreme Master of all yoga and the divine shield of Dharma, has returned to His own eternal abode, unto whose shelter have the principles of Dharma now taken refuge?"
    },
    "transliterate": {
        "v1_sanskrit": "जन्माद्यस्य यतोऽन्वयादितरतश्चार्थेष्वभिज्ञः स्वराट्\nतेने ब्रह्म हृदा य आदिकवये मुह्यन्ति यत् सूरयः ।\nतेजोवारिमृदां यथा विनिमयो यत्र त्रिसर्गोऽमृषा\nधाम्ना स्वेन सदा निरस्तकुहकं सत्यं परं धीमहि ॥ १ ॥",
        "v1_iast": "oṁ namo bhagavate vāsudevāya\njanmādy asya yato 'nvayād itarataś cārtheṣv abhijñaḥ svarāṭ\ntene brahma hṛdā ya ādi-kavaye muhyanti yat sūrayaḥ\ntejo-vāri-mṛdāṁ yathā vinimayo yatra tri-sargo 'mṛṣā\ndhāmnā svena sadā nirasta-kuhakaṁ satyaṁ paraṁ dhīmahi (1)",

        "v2_sanskrit": "धर्मः प्रोज्झितकैतवोऽत्र परमो निर्मत्सराणां सतां\nवेद्यं वास्तवमत्र वस्तु शिवदं तापत्रयोन्मूलनम् ।\nश्रीमद्भागवते महामुनिकृते किं वा परैरीश्वरः\nसद्यो हृद्यवरुध्यतेऽत्र कृतिभिः शुश्रूषोभिस्तत्क्षणात् ॥ २ ॥",
        "v2_iast": "dharmaḥ projjhita-kaitavo 'tra paramo nirmatsarāṇāṁ satāṁ\nvedyaṁ vāstavam atra vastu śivadaṁ tāpa-trayonmūlanam\nśrīmad-bhāgavate mahā-muni-kṛte kiṁ vā parair īśvaraḥ\nsadyo hṛdy avarudhyate 'tra kṛtibhiḥ śuśrūṣubhis tat-kṣaṇāt (2)",

        "v3_sanskrit": "निगमकल्पतरोर्गलितं फलं शुकमुखादमृतद्रवसंयुतम् ।\nपिबत भागवतं रसमालयं मुहुरहो रसिका भुवि भावुकाः ॥ ३ ॥",
        "v3_iast": "nigama-kalpa-taror galitaṁ phalaṁ\nśuka-mukhād amṛta-drava-saṁyutam\npibata bhāgavataṁ rasam ālayam\nmuhur aho rasikā bhuvi bhāvukāḥ (3)",

        "v4_sanskrit": "नैमिषेऽनिमिषक्षेत्रे ऋषयः शौनकादयः ।\nसत्रं स्वर्गाय लोकाय सहस्रसममासत ॥ ४ ॥",
        "v4_iast": "naimiṣe 'nimiṣa-kṣetre\nṛṣayaḥ śaunakādayaḥ\nsatraṁ svargāya lokāya\nsahasra-samam āsata (4)",

        "v5_sanskrit": "त एकदा तु मुनयः प्रातर्हुतहुताग्नयः ।\nसत्कृतं सूतमासीनं पप्रच्छुरिदमादरात् ॥ ५ ॥",
        "v5_iast": "ta ekadā tu munayaḥ\nprātar huta-hutāgnayaḥ\nsat-kṛtaṁ sūtam āsīnaṁ\npapracchur idam ādarāt (5)",

        "v6_sanskrit": "ऋषय ऊचुः\nत्वया खलु पुराणानि सेतिहासानि चानघ ।\nआख्यातान्यप्यधीतानि धर्मशास्त्राणि यान्युत ॥ ६ ॥",
        "v6_iast": "ṛṣaya ūcuḥ\ntvayā khalu purāṇāni\nsetihāsāni cānagha\nākhyātāny apy adhītāni\ndharma-śāstrāṇi yāny uta (6)",

        "v7_sanskrit": "यानि वेदविदां श्रेष्ठो भगवान् बादरायणः ।\nअन्ये च मुनयः सूत परावरविदो विदुः ॥ ७ ॥",
        "v7_iast": "yāni veda-vidāṁ śreṣṭho\nbhagavān bādarāyaṇaḥ\nanye ca munayaḥ sūta\nparāvara-vido viduḥ (7)",

        "v8_sanskrit": "वेत्थ त्वं सौम्य तत् सर्वं तत्त्वतस्तदनुग्रहात् ।\nब्रूयुः स्निग्धस्य शिष्यस्य गुरवो गुह्यमप्युत ॥ ८ ॥",
        "v8_iast": "vettha tvaṁ saumya tat sarvaṁ\ntattvatas tad-anugrahāt\nbrūyuḥ snigdhasya śiṣyasya\nguravo guhyam apy uta (8)",

        "v9_sanskrit": "तत्र तत्राञ्जसायुष्मन् भवता यद्विनिश्चितम् ।\nपुंसामेकान्ततः श्रेयस्तन्नः शंसितुमर्हसि ॥ ९ ॥",
        "v9_iast": "tatra tatrāñjasāyuṣman\nbhavatā yad viniścitam\npuṁsām ekāntataḥ śreyas\ntan naḥ śaṁsitum arhasi (9)",

        "v10_sanskrit": "प्रायेणाल्पायुषः सभ्य कलावस्मिन् युगे जनाः ।\nमन्दाः सुमन्दमतयो मन्दभाग्या ह्युपद्रुताः ॥ १० ॥",
        "v10_iast": "prāyeṇālpāyuṣaḥ sabhya\nkalāv asmin yuge janāḥ\nmandāḥ sumanda-matayo\nmanda-bhāgyā hy upadrutāḥ (10)",

        "v11_sanskrit": "भूरीणि भूरिकर्माणि श्रोतव्यानि विभागशः ।\nअतः साधोऽत्र यत्सारं समुद्धृत्य मनीषया ।\nब्रूहि भद्राय भूतानां येनात्मा सम्प्रसीदति ॥ ११ ॥",
        "v11_iast": "bhūrīṇi bhūri-karmāṇi\nśrotavyāni vibhāgaśaḥ\nataḥ sādho 'tra yat sāraṁ\nsamuddhṛtya manīṣayā\nbrūhi bhadrāya bhūtānāṁ\nyenātmā samprasīdati (11)",

        "v12_sanskrit": "सूत जानासि भद्रं ते भगवान् सात्वतां पतिः ।\nदेवक्यां वसुदेवस्य जातो यस्य चिकीर्षया ॥ १२ ॥",
        "v12_iast": "sūta jānāsi bhadraṁ te\nbhagavān sātvatāṁ patiḥ\ndevakyāṁ vasudevasya\njāto yasya cikīrṣayā (12)",

        "v13_sanskrit": "तन्नः शुश्रूषमाणानामर्हस्यङ्गासुवर्णितुम् ।\nयस्यावतारो भूतानां क्षेमाय च भवाय च ॥ १३ ॥",
        "v13_iast": "tan naḥ śuśrūṣamāṇānām\narhasy aṅgānuvarṇitum\nyasyāvatāro bhūtānāṁ\nkṣemāya ca bhavāya ca (13)",

        "v14_sanskrit": "आपन्नः संसृतिं घोरां यन्नाम विवशो गृणन् ।\nततः सद्यो विमुच्येत यद्बिभेति स्वयं भयम् ॥ १४ ॥",
        "v14_iast": "āpannaḥ saṁsṛtiṁ ghorāṁ\nyan-nāma vivaśo gṛṇan\ntataḥ sadyo vimucyeta\nyad bibheti svayaṁ bhayam (14)",

        "v15_sanskrit": "यत्पादसंश्रयाः सूत मुनयः प्रशमायनाः ।\nसद्यः पुनन्त्युपस्पृष्टाः स्वर्धुन्यापोऽनुसेवया ॥ १५ ॥",
        "v15_iast": "yat-pāda-saṁśrayāḥ sūta\nmunayaḥ praśamāyanāḥ\nsadyaḥ punanty upaspṛṣṭāḥ\nsvardhuny-āpo 'nusevayā (15)",

        "v16_sanskrit": "को वा भगवतस्तस्य पुण्यश्लोकेड्यकर्मणः ।\nशुद्धिकामो न शृणुयाद् यशः कलिमलापहम् ॥ १६ ॥",
        "v16_iast": "ko vā bhagavatas tasya\npuṇya-ślokeḍya-karmaṇaḥ\nśuddhi-kāmo na śṛṇuyād\nyaśaḥ kali-malāpaham (16)",

        "v17_sanskrit": "तस्य कर्माण्युदाराणि परिगीतानि सूरिभिः ।\nब्रूहि नः श्रद्दधानानां लीलया दधतः कलाः ॥ १७ ॥",
        "v17_iast": "tasya karmāṇy udārāṇi\nparigītāni sūribhiḥ\nbrūhi naḥ śraddadhānānāṁ\nlīlayā dadhataḥ kalāḥ (17)",

        "v18_sanskrit": "अथाख्याहि हरेर्धीमन्नवतारकथाः शुभाः ।\nलीला विदधतः स्वैरमीश्वरस्यात्ममायया ॥ १८ ॥",
        "v18_iast": "athākhyāhi harer dhīmann\navatāra-kathāḥ śubhāḥ\nlīlā vidadhataḥ svairam\nīśvarasyātma-māyayā (18)",

        "v19_sanskrit": "वयं तु न वितृप्याम उत्तमश्लोकविक्रमे ।\nयच्छृण्वतां रसज्ञानां स्वादु स्वादु पदे पदे ॥ १९ ॥",
        "v19_iast": "vayaṁ tu na vitṛpyāma\nuttama-śloka-vikrame\nyac-chṛṇvatāṁ rasa-jñānāṁ\nsvādu svādu pade pade (19)",

        "v20_sanskrit": "कृतवानथ कर्माणि सह रामेण केशवः ।\nअतिमर्त्यानि भगवान् गूढः कपटमानुषः ॥ २० ॥",
        "v20_iast": "kṛtavān atha karmāṇi\nsaha rāmeṇa keśavaḥ\nati-martyāni bhagavān\ngūḍhaḥ kapaṭa-mānuṣaḥ (20)",

        "v21_sanskrit": "कलिमागतमाज्ञाय क्षेत्रेऽस्मिन् वैष्णवे वयम् ।\nआसीना दीर्घसत्रेण कथायां सक्षणा हरेः ॥ २१ ॥",
        "v21_iast": "kalim āgatam ājñāya\nkṣetre 'smin vaiṣṇave vayam\nāsīnā dīrgha-satreṇa\nkathāyāṁ sa-kṣaṇā hareḥ (21)",

        "v22_sanskrit": "त्वं नः सन्दर्शितो धात्रा दुस्तरं निस्तितीर्षताम् ।\nकलिं सत्त्वहरं पुंसां कर्णधार इवार्णवम् ॥ २२ ॥",
        "v22_iast": "tvaṁ naḥ sandarśito dhātrā\ndustaraṁ nistitīrṣatām\nkaliṁ sattva-haraṁ puṁsāṁ\nkarṇa-dhāra ivārṇavam (22)",

        "v23_sanskrit": "ब्रूहि योगेश्वरे कृष्णे ब्रह्मण्ये धर्मवर्मणि ।\nस्वां काष्ठामधुनापेते धर्मः कं शरणं गतः ॥ २३ ॥",
        "v23_iast": "brūhi yogeśvare kṛṣṇe\nbrahmaṇye dharma-varmaṇi\nsvāṁ kāṣṭhām adhunāpete\ndharmaḥ kaṁ śaraṇaṁ gataḥ (23)"
    }
}

out_file = OUTPUT_DIR / "en_base.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(CHAPTER_DATA, f, ensure_ascii=False, indent=2)

print(f"[SUCCESS] Wrote {len(CHAPTER_DATA['translate'])} translated entries to: {out_file}")
