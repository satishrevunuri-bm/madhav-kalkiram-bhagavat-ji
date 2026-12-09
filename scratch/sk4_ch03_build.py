# -*- coding: utf-8 -*-
"""Build sk4/ch03/en_base.json (SB 4.3 - Talks Between Lord Siva and Sati)."""
import json
import os

OUT = r"c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk4\ch03\en_base.json"

# ---------------- Devanagari -> IAST (deterministic) ----------------
VOWELS = {
    "अ": "a", "आ": "ā", "इ": "i", "ई": "ī", "उ": "u", "ऊ": "ū",
    "ऋ": "ṛ", "ॠ": "ṝ", "ऌ": "ḷ", "ॡ": "ḹ", "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au",
}
MATRAS = {
    "ा": "ā", "ि": "i", "ी": "ī", "ु": "u", "ू": "ū", "ृ": "ṛ", "ॄ": "ṝ",
    "ॢ": "ḷ", "ॣ": "ḹ", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
}
CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "ṅ",
    "च": "c", "छ": "ch", "ज": "j", "झ": "jh", "ञ": "ñ",
    "ट": "ṭ", "ठ": "ṭh", "ड": "ḍ", "ढ": "ḍh", "ण": "ṇ",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v",
    "श": "ś", "ष": "ṣ", "स": "s", "ह": "h", "ळ": "ḷ",
}
OTHER = {"ं": "ṃ", "ः": "ḥ", "ँ": "m̐", "ऽ": "'"}
VIRAMA = "्"


def to_iast(line: str) -> str:
    out = []
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if ch in CONS:
            out.append(CONS[ch])
            nxt = line[i + 1] if i + 1 < n else ""
            if nxt == VIRAMA:
                i += 2
                continue
            if nxt in MATRAS:
                out.append(MATRAS[nxt])
                i += 2
                continue
            out.append("a")
            i += 1
            continue
        if ch in VOWELS:
            out.append(VOWELS[ch])
        elif ch in OTHER:
            out.append(OTHER[ch])
        elif ch in MATRAS or ch == VIRAMA:
            raise ValueError("stray sign in: " + line)
        elif ch == "\u200c" or ch == "\u200d":
            pass
        else:
            if ord(ch) >= 0x0900 and ord(ch) <= 0x097F:
                raise ValueError("unmapped char %r in %s" % (ch, line))
            out.append(ch)
        i += 1
    return "".join(out)


def sanskrit_to_iast(text: str, num: int) -> str:
    lines = text.split("\n")
    res = []
    for ln in lines:
        ln = ln.replace(" ॥ %d ॥" % num, "").rstrip()
        if ln.endswith(" ।"):
            ln = ln[:-2]
        res.append(to_iast(ln).lower())
    res[-1] = res[-1] + " (%d)" % num
    return "\n".join(res)


# ---------------- Sanskrit text (SB 4.3) ----------------
S = {}
S[1] = "मैत्रेय उवाच\nसदा विद्विषतोरेवं कालो वै ध्रियमाणयोः ।\nजामातुः श्वशुरस्यापि सुमहानतिचक्रमे ॥ 1 ॥"
S[2] = "यदाभिषिक्तो दक्षस्तु ब्रह्मणा परमेष्ठिना ।\nप्रजापतीनां सर्वेषामाधिपत्ये स्मयोऽभवत् ॥ 2 ॥"
S[3] = "इष्ट्वा स वाजपेयेन ब्रह्मिष्ठानभिभूय च ।\nबृहस्पतिसवं नाम समारेभे क्रतूत्तमम् ॥ 3 ॥"
S[4] = "तस्मिन्ब्रह्मर्षयः सर्वे देवर्षिपितृदेवताः ।\nआसन्कृतस्वस्त्ययनास्तत्पत्न्यश्च सभर्तृकाः ॥ 4 ॥"
S[5] = "तदुपश्रुत्य नभसि खेचराणां प्रजल्पताम् ।\nसती दाक्षायणी देवी पितुर्यज्ञमहोत्सवम् ॥ 5 ॥"
S[6] = "व्रजन्तीः सर्वतो दिग्भ्य उपदेववरस्त्रियः ।\nविमानयानाः सप्रेष्ठा निष्ककण्ठीः सुवाससः ॥ 6 ॥"
S[7] = "दृष्ट्वा स्वनिलयाभ्याशे लोलाक्षीर्मृष्टकुण्डलाः ।\nपतिं भूतपतिं देवमौत्सुक्यादभ्यभाषत ॥ 7 ॥"
S[8] = ("सत्युवाच\nप्रजापतेस्ते श्वशुरस्य साम्प्रतं\nनिर्यापितो यज्ञमहोत्सवः किल ।\n"
        "वयं च तत्राभिसराम वाम ते\nयद्यर्थितामी विबुधा व्रजन्ति हि ॥ 8 ॥")
S[9] = ("तस्मिन्भगिन्यो मम भर्तृभिः स्वकै-\nर्ध्रुवं गमिष्यन्ति सुहृद्दिदृक्षवः ।\n"
        "अहं च तस्मिन्भवताभिकामये\nसहोपनीतं परिबर्हमर्हितुम् ॥ 9 ॥")
S[10] = ("तत्र स्वसॄर्मे ननु भर्तृसम्मिता\nमातृष्वसॄः क्लिन्नधियं च मातरम् ।\n"
         "द्रक्ष्ये चिरोत्कण्ठमना महर्षिभि-\nरुन्नीयमानं च मृडाध्वरध्वजम् ॥ 10 ॥")
S[11] = ("त्वय्येतदाश्चर्यमजात्ममायया\nविनिर्मितं भाति गुणत्रयात्मकम् ।\n"
         "तथाप्यहं योषिदतत्त्वविच्च ते\nदीना दिदृक्षे भव मे भवक्षितिम् ॥ 11 ॥")
S[12] = ("पश्य प्रयान्तीरभवान्ययोषितो-\nऽप्यलङ्कृताः कान्तसखा वरूथशः ।\n"
         "यासां व्रजद्भिः शितिकण्ठ मण्डितं\nनभो विमानैः कलहंसपाण्डुभिः ॥ 12 ॥")
S[13] = ("कथं सुतायाः पितृगेहकौतुकं\nनिशम्य देहः सुरवर्य नेङ्गते ।\n"
         "अनाहुता अप्यभियन्ति सौहृदं\nभर्तुर्गुरोर्देहकृतश्च केतनम् ॥ 13 ॥")
S[14] = ("तन्मे प्रसीदेदममर्त्य वाञ्छितं\nकर्तुं भवान्कारुणिको बतार्हसि ।\n"
         "त्वयात्मनोऽर्धेऽहमदभ्रचक्षुषा\nनिरूपिता मानुगृहाण याचितः ॥ 14 ॥")
S[15] = ("ऋषिरुवाच\nएवं गिरित्रः प्रिययाभिभाषितः\nप्रत्यभ्यधत्त प्रहसन्सुहृत्प्रियः ।\n"
         "संस्मारितो मर्मभिदः कुवागिषू-\nन्यानाह को विश्वसृजां समक्षतः ॥ 15 ॥")
S[16] = ("श्रीभगवानुवाच\nत्वयोदितं शोभनमेव शोभने\nअनाहुता अप्यभियन्ति बन्धुषु ।\n"
         "ते यद्यनुत्पादितदोषदृष्टयो\nबलीयसानात्म्यमदेन मन्युना ॥ 16 ॥")
S[17] = ("विद्यातपोवित्तवपुर्वयःकुलैः\nसतां गुणैः षड्भिरसत्तमेतरैः ।\n"
         "स्मृतौ हतायां भृतमानदुर्दृशः\nस्तब्धा न पश्यन्ति हि धाम भूयसाम् ॥ 17 ॥")
S[18] = ("नैतादृशानां स्वजनव्यपेक्षया\nगृहान्प्रतीयादनवस्थितात्मनाम् ।\n"
         "येऽभ्यागतान्वक्रधियाभिचक्षते\nआरोपितभ्रूभिरमर्षणाक्षिभिः ॥ 18 ॥")
S[19] = ("तथारिभिर्न व्यथते शिलीमुखैः\nशेतेऽर्दिताङ्गो हृदयेन दूयता ।\n"
         "स्वानां यथा वक्रधियां दुरुक्तिभि-\nर्दिवानिशं तप्यति मर्मताडितः ॥ 19 ॥")
S[20] = ("व्यक्तं त्वमुत्कृष्टगतेः प्रजापतेः\nप्रियात्मजानामसि सुभ्रु सम्मता ।\n"
         "अथापि मानं न पितुः प्रपत्स्यसे\nमदाश्रयात्कः परितप्यते यतः ॥ 20 ॥")
S[21] = ("पापच्यमानेन हृदातुरेन्द्रियः\nसमृद्धिभिः पूरुषबुद्धिसाक्षिणाम् ।\n"
         "अकल्प एषामधिरोढुमञ्जसा\nपरं पदं द्वेष्टि यथासुरा हरिम् ॥ 21 ॥")
S[22] = ("प्रत्युद्गमप्रश्रयणाभिवादनं\nविधीयते साधु मिथः सुमध्यमे ।\n"
         "प्राज्ञैः परस्मै पुरुषाय चेतसा\nगुहाशयायैव न देहमानिने ॥ 22 ॥")
S[23] = ("सत्त्वं विशुद्धं वसुदेवशब्दितं\nयदीयते तत्र पुमानपावृतः ।\n"
         "सत्त्वे च तस्मिन्भगवान्वासुदेवो\nह्यधोक्षजो मे नमसा विधीयते ॥ 23 ॥")
S[24] = ("तत्ते निरीक्ष्यो न पितापि देहकृद्\nदक्षो मम द्विट् तदनुव्रताश्च ये ।\n"
         "यो विश्वसृग्यज्ञगतं वरोरु मा-\nमनागसं दुर्वचसाकरोत्तिरः ॥ 24 ॥")
S[25] = ("यदि व्रजिष्यस्यतिहाय मद्वचो\nभद्रं भवत्या न ततो भविष्यति ।\n"
         "सम्भावितस्य स्वजनात्पराभवो\nयदा स सद्यो मरणाय कल्पते ॥ 25 ॥")

# ---------------- English translations ----------------
T = {}
T[1] = ("The great sage Maitreya said: In this way, the father-in-law and the son-in-law, Dakṣa and Lord Śiva, "
        "continued to hold enmity toward each other. A very long period of time passed while this ill will remained in their hearts.")
T[2] = ("Lord Brahmā, the supreme elder of the universe, appointed Dakṣa as the chief of all the Prajāpatis, the progenitors of living beings. "
        "When Dakṣa received this high position, he became very proud.")
T[3] = ("Dakṣa first performed a sacrifice called Vājapeya. In doing so, he disregarded great souls like Lord Śiva who were fixed in the Absolute Truth. "
        "Then he began the best of all sacrifices, known as Bṛhaspati-sava.")
T[4] = ("All the great Brahmarṣis, the divine sages, the Pitṛs, and the demigods came to that sacrifice. "
        "They were adorned with auspicious ornaments and blessings. Their wives also came, accompanied by their husbands.")
T[5] = ("Satī, the chaste daughter of Dakṣa, heard the celestial beings talking among themselves as they traveled through the sky. "
        "From their conversation, she learned about the grand sacrificial festival being held by her father.")
T[6] = ("From every direction, the beautiful wives of the celestial beings were traveling in their aerial vehicles with their husbands. "
        "They were dressed in lovely garments and wore golden necklaces around their necks.")
T[7] = ("Satī saw these celestial women passing near her own residence. Their eyes were restless with eagerness, and their earrings shone brightly. "
        "Filled with longing, she then spoke to her husband, Lord Śiva, the master of all ghostly beings.")
T[8] = ("Satī said: My dear Lord, your father-in-law, the Prajāpati Dakṣa, has now begun a great sacrificial festival. "
        "All these demigods are going there by invitation. If you so desire, my dear husband, we may also go.")
T[9] = ("My sisters will surely go to that great sacrifice with their husbands, eager to see their relatives. "
        "I also wish to go there with you. I long to receive the gifts and ornaments that my father will present to us.")
T[10] = ("There I will meet my sisters, along with their husbands. I will also see my mother's sisters and my affectionate mother, "
         "whose heart is soft with love for me. My mind has long yearned to see them. "
         "O merciful Lord Śiva, I also wish to see the sacrificial flags being raised by the great sages.")
T[11] = ("O unborn Lord, this wondrous visible universe has been created by the external energy of the Supreme Lord. "
         "It is made of the three modes of material nature. You know this truth fully. "
         "Yet I am a simple woman and do not know the truth as you do. O Lord Bhava, I humbly long to see my birthplace.")
T[12] = ("O blue-throated Lord, please look. Women who are not related to my father are also going there, beautifully adorned, "
         "in groups with their husbands. The sky has become splendid with their aerial vehicles, which are as white as swans.")
T[13] = ("O best of the demigods, how can the heart of a daughter remain unmoved when she hears that a festival is taking place in her father's house? "
         "One may go to the home of a friend, one's husband, one's spiritual master, or one's father even without an invitation.")
T[14] = ("O immortal Lord, please be kind to me and fulfill my desire. You are full of compassion, and you are surely able to do this. "
         "With your vast vision, you have accepted me as half of your own body. Therefore, please show me your mercy and grant my request.")
T[15] = ("The sage Maitreya said: Lord Śiva, the protector of the mountains, was thus addressed by his dear wife. "
         "He smiled and replied to her, for he was always loving toward those dear to him. "
         "Yet he also remembered the cruel words of Dakṣa, which had pierced his heart like arrows. "
         "Dakṣa had spoken those words in front of all the lords of creation.")
T[16] = ("Lord Śiva said: My beautiful wife, you have rightly said that one may go to the house of a relative even without an invitation. "
         "This is true when the relatives do not find fault in their guest. "
         "But it is not proper when the host is filled with anger born of powerful pride in the body.")
T[17] = ("Learning, austerity, wealth, physical beauty, youth, and noble birth are six good qualities in saintly persons. "
         "But when an unworthy person gains them, he becomes proud and blind. His good sense is lost. "
         "Such a person cannot recognize the glory of truly great souls.")
T[18] = ("Therefore, one should not go to the homes of such persons, even if they are relatives. "
         "Their minds are always disturbed. They look upon guests with crooked minds, raised eyebrows, and angry eyes.")
T[19] = ("When a person is struck by an enemy's arrows, he lies wounded and suffers in his body. Yet his heart is not hurt as deeply. "
         "But the harsh words of crooked-minded relatives pierce the heart. They make one burn with pain day and night.")
T[20] = ("My dear wife with beautiful eyebrows, it is clear that you are the most beloved of Dakṣa's daughters. "
         "He has risen to a very high position. Yet you will not be honored by your father, because you are connected with me. "
         "Indeed, he is distressed even by my association with you.")
T[21] = ("Dakṣa's heart is tormented with envy, and his senses are troubled. He burns when he sees the glory of great souls. "
         "Those souls always remain absorbed in the Supreme Lord, the witness of all intelligence. "
         "Unable to rise to their spiritual position, he envies them, just as the demons envy Śrī Hari.")
T[22] = ("My dear wife of slender waist, it is right that people greet one another. "
         "They rise to welcome a guest, offer humble respect, and bow in reverence. "
         "But wise persons offer such respect within their hearts to the Supreme Person, the Paramātmā, who dwells in the heart of every being. "
         "They do not offer it to the person who identifies himself with the body.")
T[23] = ("The state of pure goodness is called vasudeva, for in that pure consciousness the Supreme Person is revealed without any covering. "
         "In that pure state of goodness, I always bow down with reverence to Bhagavān Vāsudeva, "
         "the Lord who is beyond the reach of the material senses.")
T[24] = ("Therefore, you should not go to see your father, even though he gave you your body. "
         "Dakṣa is envious of me, and so are his followers. O beautiful wife, I was innocent. "
         "Yet at the sacrifice of the universal creators, he insulted me with cruel words.")
T[25] = ("If you disregard my words and go there, it will not be good for you. "
         "When a respected person is insulted by his own relatives, that dishonor at once becomes equal to death.")

TITLE = "Talks Between Lord Śiva and Satī"
INTRO = ("In this chapter, the great sage Maitreya describes the conversation between Lord Śiva and his wife Satī. "
         "Lord Brahmā made Dakṣa the chief of all the Prajāpatis, and Dakṣa became very proud. "
         "He began a great sacrifice called Bṛhaspati-sava, and demigods and sages from everywhere came to attend it. "
         "Satī saw the celestial women passing by in their aerial vehicles, and she longed to visit her father's house. "
         "She humbly asked Lord Śiva to take her there. Lord Śiva remembered the cruel insults that Dakṣa had spoken against him. "
         "He explained that proud and envious relatives cannot recognize the glory of great souls. "
         "He also revealed that he always bows within his heart to Bhagavān Vāsudeva, who is revealed in pure consciousness. "
         "Finally, he warned Satī that if she went, she would be dishonored, and such dishonor is equal to death.")

N = 25


def main():
    translate = {
        "canto_badge": "Skandha 4",
        "chapter_badge": "Chapter 3 · %d Shlokas" % N,
        "canto_title": "Skandha 4: The Creation of the Fourth Order",
        "chapter_title": "Chapter 3: " + TITLE,
        "chapter_overview_label": "Chapter Overview",
        "chapter_intro": INTRO,
        "view_mode_label": "View:",
        "mode_all_btn": "All",
        "mode_shloka_btn": "📿 Shlokas",
        "mode_meaning_btn": "📖 Meaning",
        "verses_label": "Verses:",
        "shloka_prefix": "Shloka",
        "translation_label": "Translation",
        "prev_chapter_btn": "Previous Chapter",
        "next_chapter_btn": "Next Chapter",
        "contents_btn": "All Chapters",
        "back_to_top_btn": "Back to Top",
        "colophon_sanskrit": "॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां चतुर्थस्कन्धे तृतीयोऽध्यायः ॥",
        "colophon_translation": "Thus ends the Third Chapter of the Fourth Canto of the glorious Śrīmad Bhāgavata Mahāpurāṇa.",
    }
    translit = {}
    for v in range(1, N + 1):
        t = T[v]
        assert "(" not in t and ")" not in t and " / " not in t, v
        translate["v%d_translation" % v] = t
        s = S[v]
        assert s.endswith(" ॥ %d ॥" % v), v
        translit["v%d_sanskrit" % v] = s
        translit["v%d_iast" % v] = sanskrit_to_iast(s, v)
    assert "(" not in INTRO and " / " not in INTRO
    data = {
        "meta": {
            "skandha_num": 4,
            "chapter_num": 3,
            "total_verses": N,
            "canto_name_sanskrit": "चतुर्थः स्कन्धः",
            "chapter_name_sanskrit": "अथ तृतीयोऽध्यायः - शिवसतीसंवादः",
            "chapter_title_en": TITLE,
            "prev_chapter_url": "../ch02/sb_4_2",
            "next_chapter_url": "../ch04/sb_4_4",
        },
        "translate": translate,
        "transliterate": translit,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for v in range(1, N + 1):
        print(translit["v%d_iast" % v])
    print("WROTE", OUT)


if __name__ == "__main__":
    main()
