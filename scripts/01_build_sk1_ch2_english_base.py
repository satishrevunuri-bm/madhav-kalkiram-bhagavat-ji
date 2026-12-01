# -*- coding: utf-8 -*-
"""
Generates the pristine, authoritative Gold Standard English Base JSON
for Srimad Bhagavata Mahapurana: Skandha 1, Chapter 2 (Verses 1-34).
Title: Divinity and Divine Service
Free of third-party copyrighted commentary, faithful to Sanskrit grammar and traditional Vaishnava acharyas.
"""

import json
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent.resolve()
OUTPUT_DIR = BASE_DIR / "src" / "jsons" / "sk1" / "ch02"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHAPTER_DATA = {
    "meta": {
        "skandha_num": 1,
        "chapter_num": 2,
        "total_verses": 34,
        "canto_name_sanskrit": "प्रथमः स्कन्धः",
        "chapter_name_sanskrit": "अथ द्वितीयोऽध्यायः - भगवद्भक्तिमाहात्म्यम्",
        "chapter_title_en": "Divinity and Divine Service",
        "prev_chapter_url": "../ch01/sb_1_1",
        "next_chapter_url": "../ch03/sb_1_3"
    },
    "translate": {
        "canto_badge": "Canto 1 · Creation",
        "chapter_badge": "Chapter 2 · 34 Shlokas",
        "canto_title": "Canto 1: Creation",
        "chapter_title": "Chapter 2: Divinity and Divine Service",
        "chapter_overview_label": "Chapter Overview",
        "chapter_intro": "Śrīla Sūta Gosvāmī, deeply gratified by the profound inquiries of the Naimiṣāraṇya sages, first pays humble homage unto his spiritual preceptor, Śrīla Śukadeva Gosvāmī, and offers reverent prostrations unto Lord Śrī Kṛṣṇa, Nara-Nārāyaṇa Ṛṣi, Sarasvatī Devī, and Śrīla Vedavyāsa. He then reveals that the supreme dharma for all humanity is unmotivated, uninterrupted devotional service unto Bhagavān Śrī Kṛṣṇa (Adhokṣaja), which alone grants complete serenity to the soul. All duties devoid of attraction to the Lord are merely useless labor. Life's true purpose is inquiry into the non-dual Absolute Truth—realized as Brahman, Paramātmā, and Bhagavān. By constantly hearing the virtuous pastimes of Lord Śrī Kṛṣṇa, the Lord residing in the heart cleanses all material contamination, cuts the knots of worldly attachment, dispels all doubts, and culminates in transcendental knowledge, for all scriptures, sacrifices, yoga, and ultimate liberation lead unto Vāsudeva alone.",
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
        "colophon_sanskrit": "॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां प्रथमस्कन्धे द्वितीयोऽध्यायः ॥",
        "colophon_translation": "Thus ends the Second Chapter of the First Canto of the glorious Śrīmad Bhāgavata Mahāpurāṇa, entitled \"Divinity and Divine Service.\"",

        # --- VERSE 1 ---
        "v1_synonyms": "vyāsaḥ uvāca—Śrīla Vyāsadeva said; iti—thus; sampraśna—by the pertinent and auspicious questions; saṁhṛṣṭaḥ—deeply pleased and enlivened; viprāṇām—of the venerable sages; raumaharṣaṇiḥ—the son of Romaharṣaṇa, Śrīla Sūta Gosvāmī; pratipūjya—warmly honoring and appreciating; vacaḥ—the words; teṣām—their; pravaktum—to speak in reply; upacakrame—began.",
        "v1_translation": "Śrīla Vyāsadeva said: Greatly enlivened and delighted by the profound and auspicious inquiries of the noble sages of Naimiṣāraṇya, Śrīla Sūta Gosvāmī (the son of Romaharṣaṇa) warmly honored their words and prepared to deliver his reply.",

        # --- VERSE 2 ---
        "v2_synonyms": "sūtaḥ uvāca—Śrīla Sūta Gosvāmī said; yam—whom; pravrajantam—while leaving home to embrace the renounced life of a wanderer; anupetam—without having undergone formal Vedic initiation; apeta-kṛtyam—without having performed prescribed Vedic duties; dvaipāyanaḥ—his father, Maharṣi Kṛṣṇa Dvaipāyana Vyāsa; viraha-kātaraḥ—overwhelmed with grief in separation; ājuhāva—called out aloud; putra iti—crying 'O my son!'; tan-mayatayā—being permeated by his spiritual absorption; taravaḥ—the trees; abhineduḥ—resounded in response; tam—unto him; sarva-bhūta-hṛdayam—who dwells within the hearts of all living beings; munim—the great sage Śrī Śukadeva; ānataḥ asmi—I offer my humble prostrations.",
        "v2_translation": "Śrīla Sūta Gosvāmī said: Let me offer my humble prostrations unto the exalted sage Śrī Śukadeva Gosvāmī, who can enter the hearts of all living beings. When he walked away from home to embrace the renounced life of a wanderer—even before undergoing formal Vedic initiation and without performing prescribed Vedic duties—his father, Vyāsadeva, overwhelmed with grief at their separation, cried out aloud, 'O my beloved son!' Because the trees of the forest were permeated by Śukadeva's all-pervading spiritual consciousness, they echoed the father's call in response. Unto that great sage, who dwells in the hearts of all living beings, I bow down.",

        # --- VERSE 3 ---
        "v3_synonyms": "yaḥ—who; sva-anubhāvam—his own personal transcendental realization; akhila-śruti-sāram—the distilled essence of all Vedic scriptures; ekam—unique and peerless; adhyātma-dīpam—the radiant lamp of spiritual illumination; atititīrṣatām—for those longing to cross beyond; tamaḥ andham—the blinding darkness of material existence; saṁsāriṇām—for the conditioned souls wandering in worldly life; karuṇayā—out of boundless compassion; āha—spoke and revealed; purāṇa-guhyam—the most confidential of all Purāṇas; tam—unto him; vyāsa-sūnum—the exalted son of Vyāsa (Śrī Śukadeva); upayāmi—I take shelter of; gurum—the supreme spiritual preceptor; munīnām—of all sages.",
        "v3_translation": "Out of boundless compassion for conditioned souls struggling to cross the blinding darkness of material existence, he spoke this most confidential of all sacred texts—the radiant lamp of spiritual knowledge and the distilled essence of all Vedic wisdom, drawn from his own divine realization. Unto that supreme preceptor of all sages, Śrī Śukadeva, the glorious son of Vyāsa, I surrender and take eternal shelter.",

        # --- VERSE 4 ---
        "v4_synonyms": "nārāyaṇam—unto Bhagavān Śrī Nārāyaṇa; namaskṛtya—offering reverent obeisances; naram ca eva—and unto Nara; nara-uttamam—the foremost among humans, Nara-Nārāyaṇa Ṛṣi; devīm sarasvatīm—unto the goddess of divine learning and transcendental speech, Sarasvatī; vyāsam—unto the venerable author, Maharṣi Vedavyāsa; tataḥ—thereafter; jayam—the glorious scripture of spiritual triumph; udīrayet—one should chant and recite.",
        "v4_translation": "Before reciting this sacred Śrīmad-Bhāgavatam, which is the very path of spiritual triumph, one should first offer humble and reverent prostrations unto Bhagavān Śrī Nārāyaṇa, unto Nara-Nārāyaṇa Ṛṣi, the foremost of human beings, unto Devī Sarasvatī, the embodiment of transcendental learning, and unto the venerable author, Maharṣi Vedavyāsa.",

        # --- VERSE 5 ---
        "v5_synonyms": "munayaḥ—O venerable sages; sādhu—wonderfully and excellently; pṛṣṭaḥ aham—I have been questioned; bhavadbhiḥ—by your esteemed selves; loka-maṅgalam—all-auspicious and bestowing supreme spiritual benediction upon the entire world; yat—because; kṛtaḥ—made; kṛṣṇa-sampraśnaḥ—inquiries concerning Bhagavān Śrī Kṛṣṇa; yena—by which; ātmā—the inner self; suprasīdati—becomes thoroughly serene, joyous, and fulfilled.",
        "v5_translation": "O venerable sages! You have questioned me with great wisdom, for your inquiries concerning Bhagavān Śrī Kṛṣṇa bring supreme spiritual benediction to the entire world and bestow complete serenity and divine bliss upon the soul.",

        # --- VERSE 6 ---
        "v6_synonyms": "saḥ—that; vai—indeed; puṁsām—for all humanity; paraḥ dharmaḥ—the supreme spiritual duty; yataḥ—by which; bhaktiḥ—loving devotional service; adhokṣaje—unto the Supreme Lord, who is beyond the grasp of material senses (Adhokṣaja); ahaitukī—completely causeless and unmotivated by material gain; apratihatā—unbroken and uninterrupted by any material impediment; yayā—by which; ātmā—the soul; suprasīdati—is completely satisfied and filled with eternal divine bliss.",
        "v6_translation": "The supreme spiritual duty for all humanity is that by which one attains loving devotional service unto the transcendent Lord Adhokṣaja (Śrī Kṛṣṇa). Such devotional service must be causeless—free from selfish desires for material reward or liberation—and uninterrupted by any worldly circumstance. By such pure devotion alone is the soul completely satisfied and filled with eternal divine bliss.",

        # --- VERSE 7 ---
        "v7_synonyms": "vāsudeve—unto Śrī Vāsudeva (Bhagavān Śrī Kṛṣṇa); bhagavati—the Supreme Lord; bhakti-yogaḥ—the linking path of devotional service; prayojitaḥ—when earnestly applied and practiced; janayati—spontaneously awakens; āśu—very swiftly; vairāgyam—detachment from mundane existence; jñānam ca—and transcendental knowledge; yat—which; ahaitukam—causeless and self-revealed.",
        "v7_translation": "By rendering dedicated devotional service unto Bhagavān Śrī Vāsudeva, one swiftly and spontaneously awakens causeless transcendental knowledge and genuine detachment from all mundane allurements.",

        # --- VERSE 8 ---
        "v8_synonyms": "dharmaḥ—the prescribed socio-religious duties; svanuṣṭhitaḥ—diligently and flawlessly executed; puṁsām—by human beings; viṣvaksena-kathāsu—towards the sacred pastimes and glorification of Lord Viṣvaksena (Śrī Kṛṣṇa); yaḥ—which; na—not; utpādayet—awakens or generates; yadi—if; ratim—transcendental attraction and delight; śramaḥ—mere burdensome toil; eva—certainly; hi—indeed; kevalam—nothing more than.",
        "v8_translation": "The prescribed duties of life, though flawlessly and diligently performed according to one's station, are nothing more than useless labor if they do not awaken genuine attraction and love for the sacred messages of Lord Viṣvaksena (Śrī Kṛṣṇa).",

        # --- VERSE 9 ---
        "v9_synonyms": "dharmasya—of righteousness and sacred duty; hi—certainly; āpavargyasya—meant solely for ultimate liberation (apavarga); na—not; arthaḥ—material prosperity and wealth; arthāya—for the purpose of worldly gain; upakalpate—is intended; na—neither; arthasya—of material wealth; dharma-ekāntasya—attained by faithful adherence to dharma; kāmaḥ—sense gratification; lābhāya—as the proper attainment; hi—indeed; smṛtaḥ—is declared by the wise.",
        "v9_translation": "All righteous duties are meant solely for ultimate spiritual liberation; they should never be performed for mere economic prosperity. Nor should the prosperity gained through virtuous living ever be squandered in pursuit of sensual indulgence, as proclaimed by the wise seers of truth.",

        # --- VERSE 10 ---
        "v10_synonyms": "kāmasya—of life's desires and necessities; na—not; indriya-prītiḥ—gratification of the senses; lābhaḥ—the true purpose or gain; jīveta—one should maintain life; yāvatā—only to the extent necessary for healthy self-preservation; jīvasya—of the living being; tattva-jijñāsā—inquiry into the Absolute Truth; na—not; arthaḥ—the primary goal; yaḥ ca—whatever else; iha—in this world; karmabhiḥ—attained through fruitive labor.",
        "v10_translation": "Life's desires should never be directed toward sense gratification. One should desire only what is necessary for simple self-preservation and healthy living, for the true purpose of human life is inquiry into the Absolute Truth. Worldly accumulation through fruitive labor is never the ultimate goal of the soul.",

        # --- VERSE 11 ---
        "v11_synonyms": "vadanti—proclaim and describe; tat—that; tattva-vidaḥ—the illumined knowers of the Absolute Reality; tattvam—the supreme Absolute Truth; yat—which; jñānam—pure conscious knowledge; advayam—non-dual and indivisible; brahma iti—known as the all-pervading Brahman; paramātmā iti—known as the indwelling Supreme Soul, Paramātmā; bhagavān iti—known as the Supreme Lord, Bhagavān; śabdyate—is thus designated.",
        "v11_translation": "Learned seers who know the Absolute Truth declare that this non-dual, indivisible Reality is realized in three aspects: as the all-pervading impersonal Brahman, as the localized indwelling Supreme Soul, Paramātmā, and as the supreme, all-opulent Lord, Bhagavān.",

        # --- VERSE 12 ---
        "v12_synonyms": "tat—that Absolute Truth; śraddadhānāḥ—sincere seekers endowed with unwavering faith; munayaḥ—illumined sages; jñāna-vairāgya-yuktayā—equipped with transcendental wisdom and detachment; paśyanti—directly perceive and realize; ātmani—within their own purified heart; ca—and; ātmānam—the Supreme Soul; bhaktyā—through pure devotional service; śruta-gṛhītayā—firmly grounded in the revealed wisdom of the Vedic scriptures.",
        "v12_translation": "Devoted sages endowed with unwavering faith, equipped with authentic knowledge and renunciation, directly perceive the Supreme Soul within their own hearts by rendering pure devotional service grounded in the hearing of the Vedic revelation.",

        # --- VERSE 13 ---
        "v13_synonyms": "ataḥ—therefore; pumbhiḥ—by human beings; dvija-śreṣṭhāḥ—O foremost among the spiritually initiated sages; varṇa-āśrama-vibhāgaśaḥ—according to the natural divisions of social and spiritual orders of life; svanuṣṭhitasya—faithfully discharged; dharmasya—of occupational duty; saṁsiddhiḥ—the highest perfection; hari-toṣaṇam—to bring joy and satisfaction unto Lord Hari.",
        "v13_translation": "Therefore, O foremost of the spiritually initiated sages, the supreme perfection that one can attain by discharging one's occupational duties, according to the natural orders of life and society, is to bring delight and satisfaction unto Lord Hari.",

        # --- VERSE 14 ---
        "v14_synonyms": "tasmāt—for this reason; ekena manasā—with single-minded, undivided concentration of the heart; bhagavān—the Supreme Lord; sātvatām patiḥ—the eternal protector and master of all devotees; śrotavyaḥ—is to be attentively heard about; kīrtitavyaḥ ca—and constantly glorified in song and chant; dhyeyaḥ—meditated upon with love; pūjyaḥ ca—and worshipped with reverence; nityadā—eternally and without cessation.",
        "v14_translation": "Therefore, with undivided concentration and a devoted heart, one should constantly hear about, glorify, meditate upon, and lovingly worship the Supreme Lord Bhagavān, who is the eternal protector and beloved master of all devotees.",

        # --- VERSE 15 ---
        "v15_synonyms": "yat—whose; anudhyā-asinā—by the sharp sword of continuous remembrance and meditation; yuktāḥ—equipped and absorbed; karma-granthi-nibandhanam—the tight, binding knot of fruitive karmic entanglement; chindanti—sever and cut asunder; kovidāḥ—wise and discerning persons; tasya—His; kaḥ—who; na—not; kuryāt—would cultivate; kathā-ratim—deep delight in hearing His divine pastimes.",
        "v15_translation": "With the sword of constant remembrance of the Lord, discerning souls effortlessly sever the tight, binding knot of karmic reactions in the heart. Who, then, possessing wisdom, would not take delight in hearing the sacred pastimes of the Supreme Lord?",

        # --- VERSE 16 ---
        "v16_synonyms": "śuśrūṣoḥ—of one who is earnestly eager to listen; śraddadhānasya—of one endowed with sincere faith; vāsudeva-kathā-ruciḥ—ardent attraction and delight in the divine topics of Lord Vāsudeva; syāt—naturally awakens; mahat-sevayā—by humble service rendered unto exalted, saintly souls; viprāḥ—O noble sages; puṇya-tīrtha-niṣevaṇāt—which is identical to rendering service at the most sanctified holy places.",
        "v16_translation": "O noble sages, by humbly serving exalted, saintly devotees—an act that bestows all the merit of visiting sacred pilgrimage sites—a sincere and faithful seeker develops a spontaneous, deep delight in hearing the nectar of Lord Vāsudeva's divine pastimes.",

        # --- VERSE 17 ---
        "v17_synonyms": "śṛṇvatāṁ—unto those who attentively hear; sva-kathāḥ—His own sacred pastimes; kṛṣṇaḥ—Bhagavān Śrī Kṛṣṇa; puṇya-śravaṇa-kīrtanaḥ—whose hearing and chanting cleanses the soul of all virtue-diminishing impressions; hṛdi antaḥ-sthaḥ—dwelling within the innermost core of the heart as the Supreme Soul, Paramātmā; hi—surely; abhadrāṇi—all inauspicious, contaminated material desires; vidhunoti—washes away and purifies; suhṛt—the compassionate, ever-well-wishing friend; satām—of the truthful devotees.",
        "v17_translation": "Bhagavān Śrī Kṛṣṇa, the intimate and ever-well-wishing friend of the virtuous, who dwells within every heart as the Supreme Soul, Paramātmā, surely cleanses all inauspicious material contamination from the heart of the sincere soul who listens to His sacred pastimes—hearing and singing which is itself the purest virtue.",

        # --- VERSE 18 ---
        "v18_synonyms": "naṣṭa-prāyeṣu—when almost completely dispelled and destroyed; abhadreṣu—all inauspicious contaminations of the heart; nityam—daily and unceasingly; bhāgavata-sevayā—by serving the personified devotee (the pure Bhāgavata) and studying the sacred scripture (Śrīmad-Bhāgavatam); bhagavati—unto the Supreme Lord; uttama-śloke—who is praised by exalted transcendental hymns; bhaktiḥ—unalloyed devotional service; bhavati—arises and becomes established; naiṣṭhikī—unshakable and irrevocable.",
        "v18_translation": "By daily and unceasing service rendered to the sacred Śrīmad-Bhāgavatam and to the pure devotees of the Lord, all that is inauspicious and troublesome to the heart is almost completely eradicated. Thereupon, unshakable, unwavering devotional service arises unto the Supreme Lord, who is praised with exalted transcendental hymns.",

        # --- VERSE 19 ---
        "v19_synonyms": "tadā—at that time; rajaḥ-tamaḥ-bhāvāḥ—the troublesome influences arising from the modes of passion and ignorance; kāma-lobha-ādayaḥ—such as lust, craving, greed, and worldly attachment; ca—and; ye—whatever; cetaḥ—the mind and consciousness; etaiḥ—by these; anāviddham—unperturbed and untainted; sthitam—firmly anchored; sattve—in pure spiritual goodness; prasīdati—becomes radiantly serene and joyous.",
        "v19_translation": "As soon as irrevocable devotion is established in the heart, the lower modes of passion and ignorance—manifesting as lust, craving, and greed—vanish from the consciousness. Anchored firmly in pure goodness, the mind becomes untainted, serene, and radiant with joy.",

        # --- VERSE 20 ---
        "v20_synonyms": "evam—thus; prasanna-manasaḥ—of one whose mind is thoroughly purified and filled with joy; bhagavat-bhakti-yogataḥ—by the continuous practice of devotional communion with the Supreme Lord; bhagavat-tattva-vijñānam—scientific, experiential realization of the Absolute Truth of Bhagavān; mukta-saṅgasya—of one completely liberated from material association; jāyate—naturally awakens and unfolds.",
        "v20_translation": "Thus enlivened and purified by the yoga of devotion, the soul, freed from all material entanglement, attains direct, experiential realization of the supreme transcendental truth of Bhagavān.",

        # --- VERSE 21 ---
        "v21_synonyms": "bhidyate—is pierced and shattered; hṛdaya-granthiḥ—the tight knot of false ego and material identification binding the heart; chidyante—are severed and dissolved; sarva-saṁśayāḥ—all doubts and perplexities; kṣīyante ca—and are thoroughly terminated; asya—of such a soul; karmāṇi—all bondage of past karmic reactions; dṛṣṭe—upon directly realizing; eva—indeed; ātmani—within the self; īśvare—the Supreme Lord, the supreme controller.",
        "v21_translation": "When the Supreme Lord is directly perceived and realized as the indwelling sovereign Master, the knot of false identification binding the heart is severed, all doubts and philosophical perplexities are shattered, and the endless chain of karmic reactions is dissolved forever.",

        # --- VERSE 22 ---
        "v22_synonyms": "ataḥ—therefore; vai—certainly; kavayaḥ—illumined and thoughtful sages; nityam—eternally and constantly; bhaktim—loving devotional service; paramayā mudā—with supreme joy and ecstasy; vāsudeve bhagavati—unto Bhagavān Śrī Vāsudeva (Śrī Kṛṣṇa); kurvanti—render and offer; ātma-prasādanīm—which bestows complete, blissful fulfillment unto the soul.",
        "v22_translation": "Therefore, all wise and illumined sages from time immemorial have rendered loving devotional service unto Bhagavān Śrī Vāsudeva with boundless joy, for such devotion brings complete fulfillment and eternal peace to the soul.",

        # --- VERSE 23 ---
        "v23_synonyms": "sattvam—the mode of goodness; rajaḥ—the mode of passion; tamaḥ—the mode of ignorance; iti—thus; prakṛteḥ—of material nature; guṇāḥ—the qualities; taiḥ—by them; yuktaḥ—associated as the controller; paraḥ puruṣaḥ—the transcendental Supreme Being; ekaḥ—the one without a second; iha—in this material world; asya—of this cosmic manifestation; dhatte—assumes; sthiti-ādaye—for the maintenance, creation, and dissolution; hari-viriñci-hara iti—named Hari (Viṣṇu), Viriñci (Brahmā), and Hara (Śiva); saṁjñāḥ—qualitative designations; śreyāṁsi—the ultimate auspicious spiritual good; tatra—among these; khalu—certainly; sattva-tanoḥ—from Lord Hari, the embodiment of pure transcendental goodness; nṛṇām—for human beings; syuḥ—is attained.",
        "v23_translation": "The one transcendental Supreme Being, although aloof from material nature, indirectly assumes the threefold qualities of goodness, passion, and ignorance for the creation, preservation, and dissolution of this universe, assuming the qualitative designations of Hari (Viṣṇu), Viriñci (Brahmā), and Hara (Śiva). Among these three, human beings can attain the ultimate spiritual benefit and liberation exclusively from Lord Hari, whose form is pure transcendental goodness.",

        # --- VERSE 24 ---
        "v24_synonyms": "pārthivāt—from the solid earth; dāruṇaḥ—firewood; dhūmaḥ—smoke; tasmāt—from that firewood; agniḥ—fire; trayī-mayaḥ—imbued with the capacity for Vedic sacrificial rites; tamasaḥ tu—than the darkness of ignorance; rajaḥ—the active mode of passion; tasmāt—than that; sattvam—the mode of pure goodness; yat—which; brahma-darśanam—leads directly to the realization of the Absolute Truth.",
        "v24_translation": "Firewood is a transformation of the earth, yet smoke is superior to raw wood, and blazing fire is superior still, for through fire the sacred rites of Vedic wisdom are fulfilled. In the same way, the active mode of passion is superior to the darkness of ignorance, but the mode of pure goodness is the highest of all, for pure goodness leads directly to the divine realization of the Absolute Truth.",

        # --- VERSE 25 ---
        "v25_synonyms": "bhejire—faithfully worshipped; munayaḥ—the great sages; atha—therefore; agre—in ancient times; bhagavantam—unto the Supreme Lord; adhokṣajam—who is beyond sense perception; sattvam viśuddham—who is situated in pure, untainted spiritual transcendence; kṣemāya—for their supreme spiritual well-being and eternal liberation; kalpante—become eligible; ye—those who; anu—follow in their footsteps; tān—them (the ancient sages); iha—in this world.",
        "v25_translation": "In ancient times, the great sages exclusively worshipped the Supreme Lord Adhokṣaja, who is eternally situated in pure, untainted spiritual existence above the material modes, for their ultimate spiritual benefit. In the same way, whoever follows faithfully in the footsteps of those exalted seers becomes eligible for supreme liberation.",

        # --- VERSE 26 ---
        "v26_synonyms": "mumukṣavaḥ—those who earnestly yearn for liberation; ghora-rūpān—terrific and fearsome forms; hitvā—setting aside; bhūta-patīn—the lords of mundane beings and fierce demigods; atha—therefore; nārāyaṇa-kalāḥ—the benign plenary expansions of Lord Nārāyaṇa; śāntāḥ—peaceful, serene, and all-blissful; bhajanti—worship with love; hi—certainly; anasūyavaḥ—without envy toward any living being.",
        "v26_translation": "Those who are genuinely devoted to spiritual liberation harbor no envy toward any demigod, yet they set aside the worship of fierce and terrifying worldly deities to adore exclusively the peaceful, all-blissful forms of Lord Nārāyaṇa and His plenary expansions.",

        # --- VERSE 27 ---
        "v27_synonyms": "rajaḥ-tamaḥ-prakṛtayaḥ—those whose natures are dominated by the modes of passion and ignorance; sama-śīlāḥ—attracted to deities possessing similar qualities; bhajanti vai—they indeed worship; pitṛ-bhūta-prajeśa-ādīn—the ancestors, elemental spirits, and demigods governing worldly administration; śriyā—wealth and luxury; aiśvarya—temporal power and prestige; prajā-īpsavaḥ—desiring progeny, influence, and material succession.",
        "v27_translation": "Those who are dominated by the modes of passion and ignorance, being driven by desires for material opulence, temporal power, and worldly progeny, worship the ancestral spirits, elemental beings, and cosmic demigods who share similar natures.",

        # --- VERSE 28 ---
        "v28_synonyms": "vāsudeva-parāḥ—culminating solely in Bhagavān Śrī Vāsudeva; vedāḥ—all the sacred Vedic scriptures; vāsudeva-parāḥ—aimed at satisfying Lord Vāsudeva alone; makhāḥ—all sacrificial rites; vāsudeva-parāḥ—leading to communion with Lord Vāsudeva; yogāḥ—all paths of yoga; vāsudeva-parāḥ—directed toward the service of Lord Vāsudeva; kriyāḥ—all auspicious activities and duties.",
        "v28_translation": "In the sacred scriptures, the ultimate object of all knowledge is Bhagavān Śrī Vāsudeva. The true purpose of all sacrifices is to please Him alone. All yoga systems are intended to unite the soul with Him, and all righteous activities find their perfection in His service.",

        # --- VERSE 29 ---
        "v29_synonyms": "vāsudeva-param—culminating in the realization of Lord Vāsudeva; jñānam—all transcendental knowledge; vāsudeva-param—aimed at pleasing Lord Vāsudeva; tapaḥ—all severe austerities and penances; vāsudeva-paraḥ—centered upon unalloyed love for Lord Vāsudeva; dharmaḥ—the highest religious duty; vāsudeva-parā—reaching the supreme transcendental abode of Lord Vāsudeva; gatiḥ—the ultimate destination and liberation of the soul.",
        "v29_translation": "All genuine spiritual knowledge reveals Lord Vāsudeva; all penances and austerities are undertaken to know Him; all pure dharma consists in loving service unto Him; and Lord Vāsudeva alone is the supreme goal and eternal destination of the soul.",

        # --- VERSE 30 ---
        "v30_synonyms": "saḥ—He; eva—indeed; idam—this universe; sasarja—created; agre—in the beginning of cosmic manifestation; bhagavān—the Supreme Lord; ātma-māyayā—by His own personal potency; sat-asat-rūpayā—manifesting in the dual aspects of cause and effect; ca—and; asau—that Supreme Lord; guṇa-mayā—though operating through the material modes; aguṇaḥ—ever transcendental to all material qualities; vibhuḥ—the all-pervading Supreme Master.",
        "v30_translation": "In the beginning of cosmic manifestation, the all-pervading Supreme Lord, remaining ever transcendental to all material modes, created this entire universe of cause and effect by His own wondrous divine energy.",

        # --- VERSE 31 ---
        "v31_synonyms": "tayā—by that divine energy; vilasiteṣu—when set into motion; eṣu—in these; guṇeṣu—modes of material nature; guṇavān iva—appearing as if He were subject to the material qualities; antaḥ-praviṣṭaḥ—having entered within as the indwelling Supreme Soul; ābhāti—He shines and manifests; vijñānena—by His own all-cognizant transcendental consciousness; vijṛmbhitaḥ—fully self-revealed and supreme.",
        "v31_translation": "Having entered within the material modes set in motion by His energy, the Lord appears to the untrained eye as though He were conditioned by nature; yet by virtue of His unblemished transcendental knowledge, He remains eternally sovereign, omniscient, and completely unaffected.",

        # --- VERSE 32 ---
        "v32_synonyms": "yathā—just as; hi—certainly; avahitaḥ—latently present; vahniḥ—fire; dāruṣu—in various pieces of firewood; ekaḥ—one single element; sva-yoniṣu—in its sources; nānā iva—as if manifold; bhāti—manifests; viśva-ātmā—the universal Soul, the indwelling Lord; bhūteṣu—in diverse living beings; ca—and; tathā—similarly; pumān—the Supreme Being.",
        "v32_translation": "Just as a single fire, dwelling latently within various pieces of firewood, appears distinct and manifold according to the size and shape of each piece, so does the one indwelling Supreme Soul appear diverse within the manifold bodies of created beings.",

        # --- VERSE 33 ---
        "v33_synonyms": "asau—that Supreme Lord; guṇa-mayaiḥ—fashioned by the modes of material nature; bhāvaiḥ—through states of bodily existence; bhūta-sūkṣma-indriya-ātmabhiḥ—composed of the subtle elements, senses, and conditioned mind; sva-nirmiteṣu—within His own created structures; nirviṣṭaḥ—having entered as the witness; bhuṅkte—He facilitates their experience and watches; bhūteṣu—in the living beings; tat-guṇān—the fruits and effects of their material modes.",
        "v33_translation": "The indwelling Supreme Lord, having entered within the bodies fashioned by His own nature from the subtle elements, senses, and mind, accompanies the individual soul as the intimate witness, facilitating the living beings' experience of the fruits of their karma while remaining untainted by material qualities.",

        # --- VERSE 34 ---
        "v34_synonyms": "bhāvayati—maintains and protects; eṣaḥ—this Supreme Lord; sattvena—through the quality of transcendental goodness; lokān—all cosmic planetary systems; vai—certainly; loka-bhāvanaḥ—the creator, protector, and benefactor of all universes; līlā-avatāra-anurataḥ—lovingly assuming divine pastimes through manifold incarnations; deva-tiryak-nara-ādiṣu—among the celestials, animals, and human beings.",
        "v34_translation": "Thus the Supreme Lord, the eternal guardian and benefactor of all universes, sustains all cosmic realms through His potency of pure goodness. In the course of His divine pastimes, He lovingly descends in manifold incarnations among the celestials, animals, and human beings to reclaim all living entities back to the eternal kingdom of God."
    },
    "transliterate": {
        # --- VERSE 1 ---
        "v1_sanskrit": "व्यास उवाच\nइति सम्प्रश्नसंहृष्टो विप्राणां रौमहर्षणिः ।\nप्रतिपूज्य वचस्तेषां प्रवक्तुमुपचक्रमे ॥ 1 ॥",
        "v1_iast": "vyāsa uvāca\niti sampraśna-saṁhṛṣṭo viprāṇāṁ raumaharṣaṇiḥ\npratipūjya vacas teṣāṁ pravaktum upacakrame (1)",

        # --- VERSE 2 ---
        "v2_sanskrit": "सूत उवाच\nयं प्रव्रजन्तमनुपेतमपेतकृत्यं द्वैपायनो विरहकातर आजुहाव ।\nपुत्रेति तन्मयतया तरवोऽभिनेदुस्तं सर्वभूतहृदयं मुनिमानतोऽस्मि ॥ 2 ॥",
        "v2_iast": "sūta uvāca\nyaṁ pravrajantam anupetam apeta-kṛtyaṁ\ndvaipāyano viraha-kātara ājuhāva\nputreti tan-mayatayā taravo 'bhinedus\ntaṁ sarva-bhūta-hṛdayaṁ munim ānato 'smi (2)",

        # --- VERSE 3 ---
        "v3_sanskrit": "यः स्वानुभावमखिलश्रुतिसारमेकमध्यात्मदीपमतितितीर्षतां तमोऽन्धम् ।\nसंसारिणां करुणयाह पुराणगुह्यं तं व्याससूनुमुपयामि गुरुं मुनीनाम् ॥ 3 ॥",
        "v3_iast": "yaḥ svānubhāvam akhila-śruti-sāram ekam\nadhyātma-dīpam atititīrṣatāṁ tamo 'ndham\nsaṁsāriṇāṁ karuṇayāha purāṇa-guhyaṁ\ntaṁ vyāsa-sūnum upayāmi guruṁ munīnām (3)",

        # --- VERSE 4 ---
        "v4_sanskrit": "नारायणं नमस्कृत्य नरं चैव नरोत्तमम् ।\nदेवीं सरस्वतीं व्यासं ततो जयमुदीरयेत् ॥ 4 ॥",
        "v4_iast": "nārāyaṇaṁ namaskṛtya\nnaraṁ caiva narottamam\ndevīṁ sarasvatīṁ vyāsaṁ\ntato jayam udīrayet (4)",

        # --- VERSE 5 ---
        "v5_sanskrit": "मुनयः साधु पृष्टोऽहं भवद्भिर्लोकमाङ्गलम् ।\nयत्कृतः कृष्णसम्प्रश्नो येनात्मा सम्प्रसीदति ॥ 5 ॥",
        "v5_iast": "munayaḥ sādhu pṛṣṭo 'haṁ\nbhavadbhir loka-maṅgalam\nyat kṛtaḥ kṛṣṇa-sampraśno\nyenātmā suprasīdati (5)",

        # --- VERSE 6 ---
        "v6_sanskrit": "स वै पुंसां परो धर्मो यतो भक्तिरधोक्षजे ।\nअहैतुक्यप्रतिहता ययात्मा सम्प्रसीदति ॥ 6 ॥",
        "v6_iast": "sa vai puṁsāṁ paro dharmo\nyato bhaktir adhokṣaje\nahaituky apratihatā\nyayātmā suprasīdati (6)",

        # --- VERSE 7 ---
        "v7_sanskrit": "वासुदेवे भगवति भक्तियोगः प्रयोजितः ।\nजनयत्याशु वैराग्यं ज्ञानं च यदहैतुकम् ॥ 7 ॥",
        "v7_iast": "vāsudeve bhagavati\nbhakti-yogaḥ prayojitaḥ\njanayaty āśu vairāgyaṁ\njñānaṁ ca yad ahaitukam (7)",

        # --- VERSE 8 ---
        "v8_sanskrit": "धर्मः स्वनुष्ठितः पुंसां विष्वक्सेनकथासु यः ।\nनोत्पादयेद्यदि रतिं श्रम एव हि केवलम् ॥ 8 ॥",
        "v8_iast": "dharmaḥ svanuṣṭhitaḥ puṁsāṁ\nviṣvaksena-kathāsu yaḥ\nnotpādayed yadi ratiṁ\nśrama eva hi kevalam (8)",

        # --- VERSE 9 ---
        "v9_sanskrit": "धर्मस्य ह्यापवर्ग्यस्य नार्थोऽर्थायोपकल्पते ।\nनार्थस्य धर्मैकान्तस्य कामो लाभाय हि स्मृतः ॥ 9 ॥",
        "v9_iast": "dharmasya hy āpavargyasya\nnārtho 'rthāyopakalpate\nnārthasya dharmaikāntasya\nkāmo lābhāya hi smṛtaḥ (9)",

        # --- VERSE 10 ---
        "v10_sanskrit": "कामस्य नेन्द्रियप्रीतिर्लाभो जीवेत यावता ।\nजीवस्य तत्त्वजिज्ञासा नार्थो यश्चेह कर्मभिः ॥ 10 ॥",
        "v10_iast": "kāmasya nendriya-prītir\nlābho jīveta yāvatā\njīvasya tattva-jijñāsā\nnārtho yaś ceha karmabhiḥ (10)",

        # --- VERSE 11 ---
        "v11_sanskrit": "वदन्ति तत्तत्त्वविदस्तत्त्वं यज्ज्ञानमद्वयम् ।\nब्रह्मेति परमात्मेति भगवानिति शब्द्यते ॥ 11 ॥",
        "v11_iast": "vadanti tat tattva-vidas\ntattvaṁ yaj jñānam advayam\nbrahmeti paramātmeti\nbhagavān iti śabdyate (11)",

        # --- VERSE 12 ---
        "v12_sanskrit": "तच्छ्रद्दधाना मुनयो ज्ञानवैराग्ययुक्तया ।\nपश्यन्त्यात्मनि चात्मानं भक्त्या श्रुतगृहीतया ॥ 12 ॥",
        "v12_iast": "tac chraddadhānā munayo\njñāna-vairāgya-yuktayā\npaśyanty ātmani cātmānaṁ\nbhaktyā śruta-gṛhītayā (12)",

        # --- VERSE 13 ---
        "v13_sanskrit": "अतः पुम्भिर्द्विजश्रेष्ठा वर्णाश्रमविभागशः ।\nस्वनुष्ठितस्य धर्मस्य संसिद्धिर्हरितोषणम् ॥ 13 ॥",
        "v13_iast": "ataḥ pumbhir dvija-śreṣṭhā\nvarṇāśrama-vibhāgaśaḥ\nsvanuṣṭhitasya dharmasya\nsaṁsiddhir hari-toṣaṇam (13)",

        # --- VERSE 14 ---
        "v14_sanskrit": "तस्मादेकेन मनसा भगवान् सात्वतां पतिः ।\nश्रोतव्यः कीर्तितव्यश्च ध्येयः पूज्यश्च नित्यदा ॥ 14 ॥",
        "v14_iast": "tasmād ekena manasā\nbhagavān sātvatāṁ patiḥ\nśrotavyaḥ kīrtitavyaś ca\ndhyeyaḥ pūjyaś ca nityadā (14)",

        # --- VERSE 15 ---
        "v15_sanskrit": "यदनुध्यासिना युक्ताः कर्मग्रन्थिनिबन्धनम् ।\nछिन्दन्ति कोविदास्तस्य को न कुर्यात्कथारतिम् ॥ 15 ॥",
        "v15_iast": "yad-anudhyāsinā yuktāḥ\nkarma-granthi-nibandhanam\nchindanti kovidās tasya\nko na kuryāt kathā-ratim (15)",

        # --- VERSE 16 ---
        "v16_sanskrit": "शुश्रूषोः श्रद्दधानस्य वासुदेवकथारुचिः ।\nस्यान्महत्सेवया विप्राः पुण्यतीर्थनिषेवणात् ॥ 16 ॥",
        "v16_iast": "śuśrūṣoḥ śraddadhānasya\nvāsudeva-kathā-ruciḥ\nsyān mahat-sevayā viprāḥ\npuṇya-tīrtha-niṣevaṇāt (16)",

        # --- VERSE 17 ---
        "v17_sanskrit": "शृण्वतां स्वकथाः कृष्णः पुण्यश्रवणकीर्तनः ।\nहृद्यन्तःस्थो ह्यभद्राणि विधुनोति सुहृत्सताम् ॥ 17 ॥",
        "v17_iast": "śṛṇvatāṁ sva-kathāḥ kṛṣṇaḥ\npuṇya-śravaṇa-kīrtanaḥ\nhṛdy antaḥ-stho hy abhadrāṇi\nvidhunoti suhṛt satām (17)",

        # --- VERSE 18 ---
        "v18_sanskrit": "नष्टप्रायेष्वभद्रेषु नित्यं भागवतसेवया ।\nभगवत्युत्तमश्लोके भक्तिर्भवति नैष्ठिकी ॥ 18 ॥",
        "v18_iast": "naṣṭa-prāyeṣv abhadreṣu\nnityaṁ bhāgavata-sevayā\nbhagavaty uttama-śloke\nbhaktir bhavati naiṣṭhikī (18)",

        # --- VERSE 19 ---
        "v19_sanskrit": "तदा रजस्तमोभावाः कामलोभादयश्च ये ।\nचेत एतैरनाविद्धं स्थितं सत्त्वे प्रसीदति ॥ 19 ॥",
        "v19_iast": "tadā rajas-tamo-bhāvāḥ\nkāma-lobhādayaś ca ye\nceta etair anāviddhaṁ\nsthitaṁ sattve prasīdati (19)",

        # --- VERSE 20 ---
        "v20_sanskrit": "एवं प्रसन्नमनसो भगवद्भक्तियोगतः ।\nभगवत्तत्त्वविज्ञानं मुक्तसङ्गस्य जायते ॥ 20 ॥",
        "v20_iast": "evaṁ prasanna-manaso\nbhagavad-bhakti-yogataḥ\nbhagavat-tattva-vijñānaṁ\nmukta-saṅgasya jāyate (20)",

        # --- VERSE 21 ---
        "v21_sanskrit": "भिद्यते हृदयग्रन्थिश्छिद्यन्ते सर्वसंशयाः ।\nक्षीयन्ते चास्य कर्माणि दृष्ट एवात्मनीश्वरे ॥ 21 ॥",
        "v21_iast": "bhidyate hṛdaya-granthiś\nchidyante sarva-saṁśayāḥ\nkṣīyante cāsya karmāṇi\ndṛṣṭa evātmanīśvare (21)",

        # --- VERSE 22 ---
        "v22_sanskrit": "अतो वै कवयो नित्यं भक्तिं परमया मुदा ।\nवासुदेवे भगवति कुर्वन्त्यात्मप्रसादनीम् ॥ 22 ॥",
        "v22_iast": "ato vai kavayo nityaṁ\nbhaktiṁ paramayā mudā\nvāsudeve bhagavati\nkurvanty ātma-prasādanīm (22)",

        # --- VERSE 23 ---
        "v23_sanskrit": "सत्त्वं रजस्तम इति प्रकृतेर्गुणास्तैर्युक्तः परः पुरुष एक इहास्य धत्ते ।\nस्थित्यादये हरिविरिञ्चिहरेति संज्ञाः श्रेयांसि तत्र खलु सत्त्वतनोर्नृणां स्युः ॥ 23 ॥",
        "v23_iast": "sattvaṁ rajas tama iti prakṛter guṇās tair\nyuktaḥ paraḥ puruṣa eka ihāsya dhatte\nsthity-ādaye hari-viriñci-hareti saṁjñāḥ\nśreyāṁsi tatra khalu sattva-tanor nṛṇāṁ syuḥ (23)",

        # --- VERSE 24 ---
        "v24_sanskrit": "पार्थिवाद्दारुणो धूमस्तस्मादग्निस्त्रयीमयः ।\nतमसस्तु रजस्तस्मात्सत्त्वं यद्ब्रह्मदर्शनम् ॥ 24 ॥",
        "v24_iast": "pārthivād dāruṇo dhūmas\ntasmād agnis trayīmayaḥ\ntamasas tu rajas tasmāt\nsattvaṁ yad brahma-darśanam (24)",

        # --- VERSE 25 ---
        "v25_sanskrit": "भेजिरे मुनयोऽथाग्रे भगवन्तमधोक्षजम् ।\nसत्त्वं विशुद्धं क्षेमाय कल्पन्ते येऽनु तानिह ॥ 25 ॥",
        "v25_iast": "bhejire munayo 'thāgre\nbhagavantam adhokṣajam\nsattvaṁ viśuddhaṁ kṣemāya\nkalpante ye 'nu tān iha (25)",

        # --- VERSE 26 ---
        "v26_sanskrit": "मुमुक्षवो घोररूपान् हित्वा भूतपतीनथ ।\nनारायणकलाः शान्ता भजन्ति ह्यनसूयवः ॥ 26 ॥",
        "v26_iast": "mumukṣavo ghora-rūpān\nhitvā bhūta-patīn atha\nnārāyaṇa-kalāḥ śāntā\nbhajanti hy anasūyavaḥ (26)",

        # --- VERSE 27 ---
        "v27_sanskrit": "रजस्तमःप्रकृतयः समशीला भजन्ति वै ।\nपितृभूतप्रजेशादीन् श्रियैश्वर्यप्रजेप्सवः ॥ 27 ॥",
        "v27_iast": "rajas-tamaḥ-prakṛtayaḥ\nsama-śīlā bhajanti vai\npitṛ-bhūta-prajeśādīn\nśriyaiśvarya-prajepsavaḥ (27)",

        # --- VERSE 28 ---
        "v28_sanskrit": "वासुदेवपरा वेदा वासुदेवपरा मखाः ।\nवासुदेवपरा योगा वासुदेवपराः क्रियाः ॥ 28 ॥",
        "v28_iast": "vāsudeva-parā vedā\nvāsudeva-parā makhāḥ\nvāsudeva-parā yogā\nvāsudeva-parāḥ kriyāḥ (28)",

        # --- VERSE 29 ---
        "v29_sanskrit": "वासुदेवपरं ज्ञानं वासुदेवपरं तपः ।\nवासुदेवपरो धर्मो वासुदेवपरा गतिः ॥ 29 ॥",
        "v29_iast": "vāsudeva-paraṁ jñānaṁ\nvāsudeva-paraṁ tapaḥ\nvāsudeva-paro dharmo\nvāsudeva-parā gatiḥ (29)",

        # --- VERSE 30 ---
        "v30_sanskrit": "स एवेदं ससर्जाग्रे भगवानात्ममायया ।\nसदसद्रूपया चासौ गुणमयागुणो विभुः ॥ 30 ॥",
        "v30_iast": "sa evedaṁ sasarjāgre\nbhagavān ātma-māyayā\nsad-asad-rūpayā cāsau\nguṇamayāguṇo vibhuḥ (30)",

        # --- VERSE 31 ---
        "v31_sanskrit": "तया विलसितेष्वेषु गुणेषु गुणवानिव ।\nअन्तःप्रविष्ट आभाति विज्ञानेन विजृम्भितः ॥ 31 ॥",
        "v31_iast": "tayā vilasiteṣv eṣu\nguṇeṣu guṇavān iva\nantaḥ-praviṣṭa ābhāti\nvijñānena vijṛmbhitaḥ (31)",

        # --- VERSE 32 ---
        "v32_sanskrit": "यथा ह्यवहितो वह्निर्दारुष्वेकः स्वयोनिषु ।\nनानेव भाति विश्वात्मा भूतेषु च तथा पुमान् ॥ 32 ॥",
        "v32_iast": "yathā hy avahito vahnir\ndāruṣv ekaḥ sva-yoniṣu\nnāneva bhāti viśvātmā\nbhūteṣu ca tathā pumān (32)",

        # --- VERSE 33 ---
        "v33_sanskrit": "असौ गुणमयैर्भावैर्भूतसूक्ष्मेन्द्रियात्मभिः ।\nस्वनिर्मितेषु निर्विष्टो भुङ्क्ते भूतेषु तद्गुणान् ॥ 33 ॥",
        "v33_iast": "asau guṇamayair bhāvair\nbhūta-sūkṣmendriyātmabhiḥ\nsva-nirmiteṣu nirviṣṭo\nbhuṅkte bhūteṣu tad-guṇān (33)",

        # --- VERSE 34 ---
        "v34_sanskrit": "भावयत्येष सत्त्वेन लोकान् वै लोकभावनः ।\nलीलावतारानुरतो देवतिर्यङ्नरादिषु ॥ 34 ॥",
        "v34_iast": "bhāvayaty eṣa sattvena\nlokān vai loka-bhāvanaḥ\nlīlāvatārānurato\ndeva-tiryaṅ-narādiṣu (34)"
    }
}

out_file = OUTPUT_DIR / "en_base.json"
with open(out_file, "w", encoding="utf-8") as f:
    json.dump(CHAPTER_DATA, f, ensure_ascii=False, indent=2)

print(f"[SUCCESS] Wrote {len(CHAPTER_DATA['translate'])} translated entries and {len(CHAPTER_DATA['transliterate'])} transliterated entries to: {out_file}")
