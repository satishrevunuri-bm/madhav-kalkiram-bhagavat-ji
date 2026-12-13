# -*- coding: utf-8 -*-
"""Build sk4/ch06 en_base.json + te_base.json (SB 4.6 - Brahma Satisfies Lord Siva)."""
import json
import os

BASE = r"c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk4\ch06"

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


def to_iast(line):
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
        elif ch in ("\u200c", "\u200d"):
            pass
        else:
            if 0x0900 <= ord(ch) <= 0x097F:
                raise ValueError("unmapped char %r in %s" % (ch, line))
            out.append(ch)
        i += 1
    return "".join(out)


def sanskrit_to_iast(text, num):
    res = []
    for ln in text.split("\n"):
        ln = ln.replace(" ॥ %d ॥" % num, "").rstrip()
        if ln.endswith(" ।"):
            ln = ln[:-2]
        res.append(to_iast(ln).lower())
    res[-1] = res[-1] + " (%d)" % num
    return "\n".join(res)


S = {}
S[1] = "मैत्रेय उवाच\nअथ देवगणाः सर्वे रुद्रानीकैः पराजिताः ।\nशूलपट्टिशनिस्त्रिंशगदापरिघमुद्गरैः ॥ 1 ॥"
S[2] = "सञ्छिन्नभिन्नसर्वाङ्गाः सर्त्विक्सभ्या भयाकुलाः ।\nस्वयम्भुवे नमस्कृत्य कार्त्स्न्येनैतन्न्यवेदयन् ॥ 2 ॥"
S[3] = "उपलभ्य पुरैवैतद्भगवानब्जसम्भवः ।\nनारायणश्च विश्वात्मा न कस्याध्वरमीयतुः ॥ 3 ॥"
S[4] = "तदाकर्ण्य विभुः प्राह तेजीयसि कृतागसि ।\nक्षेमाय तत्र सा भूयान्न प्रायेण बुभूषताम् ॥ 4 ॥"
S[5] = ("अथापि यूयं कृतकिल्बिषा भवं\nये बर्हिषो भागभाजं परादुः ।\n"
        "प्रसादयध्वं परिशुद्धचेतसा\nक्षिप्रप्रसादं प्रगृहीताङ्घ्रिपद्मम् ॥ 5 ॥")
S[6] = ("आशासाना जीवितमध्वरस्य\nलोकः सपालः कुपिते न यस्मिन् ।\n"
        "तमाशु देवं प्रियया विहीनं\nक्षमापयध्वं हृदि विद्धं दुरुक्तैः ॥ 6 ॥")
S[7] = ("नाहं न यज्ञो न च यूयमन्ये\nये देहभाजो मुनयश्च तत्त्वम् ।\n"
        "विदुः प्रमाणं बलवीर्ययोर्वा\nयस्यात्मतन्त्रस्य क उपायं विधित्सेत् ॥ 7 ॥")
S[8] = ("स इत्थमादिश्य सुरानजस्तु तैः\nसमन्वितः पितृभिः सप्रजेशैः ।\n"
        "ययौ स्वधिष्ण्यान्निलयं पुरद्विषः\nकैलासमद्रिप्रवरं प्रियं प्रभोः ॥ 8 ॥")
S[9] = "जन्मौषधितपोमन्त्रयोगसिद्धैर्नरेतरैः ।\nजुष्टं किन्नरगन्धर्वैरप्सरोभिर्वृतं सदा ॥ 9 ॥"
S[10] = "नानामणिमयैः शृङ्गैर्नानाधातुविचित्रितैः ।\nनानाद्रुमलतागुल्मैर्नानामृगगणावृतैः ॥ 10 ॥"
S[11] = "नानामलप्रस्रवणैर्नानाकन्दरसानुभिः ।\nरमणं विहरन्तीनां रमणैः सिद्धयोषिताम् ॥ 11 ॥"
S[12] = "मयूरकेकाभिरुतं मदान्धालिविमूर्च्छितम् ।\nप्लावितै रक्तकण्ठानां कूजितैश्च पतत्त्रिणाम् ॥ 12 ॥"
S[13] = "आह्वयन्तमिवोद्धस्तैर्द्विजान्कामदुघैर्द्रुमैः ।\nव्रजन्तमिव मातङ्गैर्गृणन्तमिव निर्झरैः ॥ 13 ॥"
S[14] = "मन्दारैः पारिजातैश्च सरलैश्चोपशोभितम् ।\nतमालैः शालतालैश्च कोविदारासनार्जुनैः ॥ 14 ॥"
S[15] = "चूतैः कदम्बैर्नीपैश्च नागपुन्नागचम्पकैः ।\nपाटलाशोकबकुलैः कुन्दैः कुरबकैरपि ॥ 15 ॥"
S[16] = "स्वर्णार्णशतपत्रैश्च वररेणुकजातिभिः ।\nकुब्जकैर्मल्लिकाभिश्च माधवीभिश्च मण्डितम् ॥ 16 ॥"
S[17] = "पनसोदुम्बराश्वत्थप्लक्षन्यग्रोधहिङ्गुभिः ।\nभूर्जैरोषधिभिः पूगै राजपूगैश्च जम्बुभिः ॥ 17 ॥"
S[18] = "खर्जूराम्रातकाम्राद्यैः प्रियालमधुकेङ्गुदैः ।\nद्रुमजातिभिरन्यैश्च राजितं वेणुकीचकैः ॥ 18 ॥"
S[19] = "कुमुदोत्पलकह्लारशतपत्रवनर्द्धिभिः ।\nनलिनीषु कलं कूजत्खगवृन्दोपशोभितम् ॥ 19 ॥"
S[20] = "मृगैः शाखामृगैः क्रोडैर्मृगेन्द्रैर्ऋक्षशल्यकैः ।\nगवयैः शरभैर्व्याघ्रै रुरुभिर्महिषादिभिः ॥ 20 ॥"
S[21] = "कर्णान्त्रैकपदाश्वास्यैर्निर्जुष्टं वृकनाभिभिः ।\nकदलीखण्डसंरुद्धनलिनीपुलिनश्रियम् ॥ 21 ॥"
S[22] = "पर्यस्तं नन्दया सत्याः स्नानपुण्यतरोदया ।\nविलोक्य भूतेशगिरिं विबुधा विस्मयं ययुः ॥ 22 ॥"
S[23] = "ददृशुस्तत्र ते रम्यामलकां नाम वै पुरीम् ।\nवनं सौगन्धिकं चापि यत्र तन्नाम पङ्कजम् ॥ 23 ॥"
S[24] = "नन्दा चालकनन्दा च सरितौ बाह्यतः पुरः ।\nतीर्थपादपदाम्भोजरजसातीव पावने ॥ 24 ॥"
S[25] = "ययोः सुरस्त्रियः क्षत्तरवरुह्य स्वधिष्ण्यतः ।\nक्रीडन्ति पुंसः सिञ्चन्त्यो विगाह्य रतिकर्शिताः ॥ 25 ॥"
S[26] = "ययोस्तत्स्नानविभ्रष्टनवकुङ्कुमपिञ्जरम् ।\nवितृषोऽपि पिबन्त्यम्भः पाययन्तो गजा गजीः ॥ 26 ॥"
S[27] = "तारहेममहारत्नविमानशतसङ्कुलाम् ।\nजुष्टां पुण्यजनस्त्रीभिर्यथा खं सतडिद्घनम् ॥ 27 ॥"
S[28] = "हित्वा यक्षेश्वरपुरीं वनं सौगन्धिकं च तत् ।\nद्रुमैः कामदुघैर्हृद्यं चित्रमाल्यफलच्छदैः ॥ 28 ॥"
S[29] = "रक्तकण्ठखगानीकस्वरमण्डितषट्पदम् ।\nकलहंसकुलप्रेष्ठं खरदण्डजलाशयम् ॥ 29 ॥"
S[30] = "वनकुञ्जरसङ्घृष्टहरिचन्दनवायुना ।\nअधि पुण्यजनस्त्रीणां मुहुरुन्मथयन्मनः ॥ 30 ॥"
S[31] = "वैदूर्यकृतसोपाना वाप्य उत्पलमालिनीः ।\nप्राप्तं किम्पुरुषैर्दृष्ट्वा त आराद्ददृशुर्वटम् ॥ 31 ॥"
S[32] = "स योजनशतोत्सेधः पादोनविटपायतः ।\nपर्यक्कृताचलच्छायो निर्नीडस्तापवर्जितः ॥ 32 ॥"
S[33] = "तस्मिन्महायोगमये मुमुक्षुशरणे सुराः ।\nददृशुः शिवमासीनं त्यक्तामर्षमिवान्तकम् ॥ 33 ॥"
S[34] = "सनन्दनाद्यैर्महासिद्धैः शान्तैः संशान्तविग्रहम् ।\nउपास्यमानं सख्या च भर्त्रा गुह्यकरक्षसाम् ॥ 34 ॥"
S[35] = "विद्यातपोयोगपथमास्थितं तमधीश्वरम् ।\nचरन्तं विश्वसुहृदं वात्सल्याल्लोकमङ्गलम् ॥ 35 ॥"
S[36] = "लिङ्गं च तापसाभीष्टं भस्मदण्डजटाजिनम् ।\nअङ्गेन सन्ध्याभ्ररुचा चन्द्रलेखां च बिभ्रतम् ॥ 36 ॥"
S[37] = "उपविष्टं दर्भमय्यां बृस्यां ब्रह्म सनातनम् ।\nनारदाय प्रवोचन्तं पृच्छते शृण्वतां सताम् ॥ 37 ॥"
S[38] = "कृत्वोरौ दक्षिणे सव्यं पादपद्मं च जानुनि ।\nबाहुं प्रकोष्ठेऽक्षमालामासीनं तर्कमुद्रया ॥ 38 ॥"
S[39] = ("तं ब्रह्मनिर्वाणसमाधिमाश्रितं\nव्युपाश्रितं गिरिशं योगकक्षाम् ।\n"
         "सलोकपाला मुनयो मनूना-\nमाद्यं मनुं प्राञ्जलयः प्रणेमुः ॥ 39 ॥")
S[40] = ("स तूपलभ्यागतमात्मयोनिं\nसुरासुरेशैरभिवन्दिताङ्घ्रिः ।\n"
         "उत्थाय चक्रे शिरसाभिवन्दन-\nमर्हत्तमः कस्य यथैव विष्णुः ॥ 40 ॥")
S[41] = ("तथापरे सिद्धगणा महर्षिभि-\nर्ये वै समन्तादनु नीललोहितम् ।\n"
         "नमस्कृतः प्राह शशाङ्कशेखरं\nकृतप्रणामं प्रहसन्निवात्मभूः ॥ 41 ॥")
S[42] = "ब्रह्मोवाच\nजाने त्वामीशं विश्वस्य जगतो योनिबीजयोः ।\nशक्तेः शिवस्य च परं यत्तद्ब्रह्म निरन्तरम् ॥ 42 ॥"
S[43] = "त्वमेव भगवन्नेतच्छिवशक्त्योः स्वरूपयोः ।\nविश्वं सृजसि पास्यत्सि क्रीडन्नूर्णपटो यथा ॥ 43 ॥"
S[44] = ("त्वमेव धर्मार्थदुघाभिपत्तये\nदक्षेण सूत्रेण ससर्जिथाध्वरम् ।\n"
         "त्वयैव लोकेऽवसिताश्च सेतवो\nयान्ब्राह्मणाः श्रद्दधते धृतव्रताः ॥ 44 ॥")
S[45] = ("त्वं कर्मणां मङ्गल मङ्गलानां\nकर्तुः स्म लोकं तनुषे स्वः परं वा ।\n"
         "अमङ्गलानां च तमिस्रमुल्बणं\nविपर्ययः केन तदेव कस्यचित् ॥ 45 ॥")
S[46] = ("न वै सतां त्वच्चरणार्पितात्मनां\nभूतेषु सर्वेष्वभिपश्यतां तव ।\n"
         "भूतानि चात्मन्यपृथग्दिदृक्षतां\nप्रायेण रोषोऽभिभवेद्यथा पशुम् ॥ 46 ॥")
S[47] = ("पृथग्धियः कर्मदृशो दुराशयाः\nपरोदयेनार्पितहृद्रुजोऽनिशम् ।\n"
         "परान्दुरुक्तैर्वितुदन्त्यरुन्तुदा-\nस्तान्मावधीद्दैववधान्भवद्विधः ॥ 47 ॥")
S[48] = ("यस्मिन्यदा पुष्करनाभमायया\nदुरन्तया स्पृष्टधियः पृथग्दृशः ।\n"
         "कुर्वन्ति तत्र ह्यनुकम्पया कृपां\nन साधवो दैवबलात्कृते क्रमम् ॥ 48 ॥")
S[49] = ("भवांस्तु पुंसः परमस्य मायया\nदुरन्तयास्पृष्टमतिः समस्तदृक् ।\n"
         "तया हतात्मस्वनुकर्मचेतः-\nस्वनुग्रहं कर्तुमिहार्हसि प्रभो ॥ 49 ॥")
S[50] = ("कुर्वध्वरस्योद्धरणं हतस्य भोः\nत्वयासमाप्तस्य मनो प्रजापतेः ।\n"
         "न यत्र भागं तव भागिनो ददुः\nकुयाजिनो येन मखो निनीयते ॥ 50 ॥")
S[51] = "जीवताद्यजमानोऽयं प्रपद्येताक्षिणी भगः ।\nभृगोः श्मश्रूणि रोहन्तु पूष्णो दन्ताश्च पूर्ववत् ॥ 51 ॥"
S[52] = "देवानां भग्नगात्राणामृत्विजां चायुधाश्मभिः ।\nभवतानुगृहीतानामाशु मन्योऽस्त्वनातुरम् ॥ 52 ॥"
S[53] = "एष ते रुद्र भागोऽस्तु यदुच्छिष्टोऽध्वरस्य वै ।\nयज्ञस्ते रुद्र भागेन कल्पतामद्य यज्ञहन् ॥ 53 ॥"

N = 53

EN_TITLE = "Brahmā Satisfies Lord Śiva"
EN_INTRO = (
    "In this chapter, Śrī Maitreya Ṛṣi describes how Lord Brahmā pacified Lord Śiva after the destruction of Dakṣa's sacrifice. "
    "The wounded and frightened demigods approached Brahmā and told him everything that had happened. "
    "Brahmā explained that offending a powerful personality never brings welfare, and he advised them to beg Lord Śiva's forgiveness. "
    "Then Brahmā led the demigods, the Pitās, and the lords of created beings to Mount Kailāsa. "
    "The chapter describes the beauty of Kailāsa, the city of Alakā, the Saugandhika forest, and the sacred rivers Nandā and Alakanandā. "
    "Beneath a great banyan tree, they found Lord Śiva seated in peaceful meditation, teaching Nārada about the eternal Brahman. "
    "Lord Śiva rose and offered respects to Brahmā. "
    "Brahmā glorified Śiva as the lord of the universe and begged him to show mercy to the offenders. "
    "He asked Śiva to restore the sacrifice, revive Dakṣa, heal the wounded, and accept his share of the offerings."
)

T = {}
T[1] = "Maitreya said: Then all the demigods were defeated by the soldiers of Lord Rudra. They had been struck with tridents, spears, swords, clubs, iron bars, and hammers."
T[2] = "Every limb of their bodies was cut and wounded. Together with the priests and the members of the assembly, they were overwhelmed with fear. They approached Lord Brahmā, the self-born, and offered him obeisances. Then they told him in full everything that had happened."
T[3] = "Lord Brahmā, who was born from the lotus, and Lord Nārāyaṇa, the Supersoul of the entire universe, had already known that all this would happen. That is why they did not attend Dakṣa's sacrifice."
T[4] = "Hearing everything, the mighty Brahmā replied: When someone commits an offense against a most powerful personality, it brings no welfare to those who wish to prosper. As a rule, no good ever comes from it."
T[5] = "You have committed an offense, for you excluded Lord Śiva from his rightful share of the sacrificial offerings. Even so, go to him with pure hearts and take shelter of his lotus feet. He is quickly pleased, so beg for his mercy."
T[6] = "You wish to restore the sacrifice to life. Lord Śiva has just lost his beloved wife, and his heart has been pierced by harsh words. If he is angry, all the worlds and their rulers cannot survive. So go to him at once and beg his forgiveness."
T[7] = "Neither I, nor the sacrifice personified, nor you demigods, nor any other embodied beings, nor even the sages know the true nature of Lord Śiva. No one knows the measure of his strength and power. He is fully independent. Who, then, could devise any means to deal with him?"
T[8] = "Having instructed the demigods in this way, the unborn Brahmā set out from his own abode. The demigods, the Pitās, and the lords of created beings went with him. They traveled to Kailāsa, the best of mountains, the beloved abode of Lord Śiva, who destroyed the cities of the demons."
T[9] = "Kailāsa is always inhabited by beings other than humans who have attained perfection by birth, by herbs, by austerity, by mantras, and by yoga. Kinnaras and Gandharvas dwell there, and Apsarās always surround it."
T[10] = "Kailāsa has many peaks made of various gems, and they are adorned with many kinds of minerals. It is covered with many kinds of trees, creepers, and shrubs. Many herds of animals roam there."
T[11] = "There are many clear waterfalls, and many caves and high plateaus. It is a delightful place where the wives of the Siddhas sport with their beloved husbands."
T[12] = "The mountain resounds with the cries of peacocks and the humming of bees blinded by intoxication. It is filled with the songs of cuckoos and the warbling of other birds."
T[13] = "With its tall wish-fulfilling trees, the mountain seems to call the birds with raised hands. With its moving elephants, it seems to walk. With its roaring waterfalls, it seems to speak aloud."
T[14] = "The mountain is beautified by mandāra, pārijāta, and sarala trees. It is adorned with tamāla, śāla, tāla, kovidāra, asana, and arjuna trees."
T[15] = "There are also mango, kadamba, nīpa, nāga, punnāga, and campaka trees. Pāṭala, aśoka, bakula, kunda, and kurabaka trees grow there as well."
T[16] = "The mountain is adorned with golden lotuses of a hundred petals, with varareṇuka and jāti flowers, and with kubjaka, mallikā, and mādhavī creepers."
T[17] = "There are jackfruit, udumbara, aśvattha, plakṣa, nyagrodha, and hiṅgu trees. There are also bhūrja trees, medicinal herbs, betel-nut palms, rājapūga palms, and jambu trees."
T[18] = "The mountain is splendid with date, āmrātaka, mango, priyāla, madhuka, and iṅguda trees. Many other kinds of trees grow there, along with bamboos and kīcaka reeds."
T[19] = "The mountain is beautified by lakes full of kumuda, utpala, kahlāra, and śatapatra lotuses. Flocks of birds sing sweetly among those lotus ponds."
T[20] = "Deer, monkeys, boars, lions, bears, and porcupines live there. There are also gavayas, śarabhas, tigers, rurus, buffaloes, and many other animals."
T[21] = "Karṇāntras, ekapadas, aśvāsyas, wolves, and musk deer also enjoy living there. The banks of its lotus lakes are beautified by groves of banana trees."
T[22] = "The mountain is encircled by the river Nandā, whose waters became even more sacred because Satī bathed in them. Seeing that mountain of Lord Śiva, the lord of ghosts, the demigods were struck with wonder."
T[23] = "There the demigods saw the beautiful city named Alakā. They also saw the forest called Saugandhika, where the lotus flower of that same name grows."
T[24] = "Outside the city flow two rivers, the Nandā and the Alakanandā. They are supremely purifying, for they carry the dust of the lotus feet of the Lord, whose feet are the source of all holy places."
T[25] = "O Vidura, the celestial women descend from their airplanes into these rivers. Wearied by amorous pastimes, they plunge into the water, play there, and sprinkle their husbands with water."
T[26] = "When these women bathe, the fresh kuṅkuma washed from their bodies turns the water yellow. Even when they are not thirsty, the elephants drink that water, and they make their female elephants drink it too."
T[27] = "The city of Alakā is crowded with hundreds of airplanes adorned with pearls, gold, and precious jewels. Filled with the wives of the Yakṣas, it shines like the sky filled with clouds and flashes of lightning."
T[28] = "Leaving behind Alakā, the city of Kuvera, the lord of the Yakṣas, the demigods passed by the Saugandhika forest. That forest is charming with wish-fulfilling trees bearing colorful flowers, fruits, and leaves."
T[29] = "In that forest, the humming of bees blends with the songs of cuckoos and other birds. It is dear to flocks of swans, and its lakes are filled with lotuses."
T[30] = "Wild elephants rub their bodies against the sandalwood trees there. The breeze carrying that fragrance stirs the hearts of the Yakṣa women again and again."
T[31] = "There were ponds with steps made of vaidūrya gems, garlanded with lotuses and frequented by the Kimpuruṣas. Seeing all this, the demigods soon beheld a great banyan tree nearby."
T[32] = "That banyan tree was a hundred yojanas high, and its branches spread out seventy-five yojanas. It cast a steady, cool shade all around. No birds nested in it, and it was free from all heat."
T[33] = "That tree is full of great mystic power and is the shelter of those who seek liberation. Beneath it, the demigods saw Lord Śiva seated. He looked like eternal time, but with all anger set aside."
T[34] = "Lord Śiva's form was perfectly serene. Great and peaceful perfected sages such as Sanandana were worshiping him. His friend Kuvera, the master of the Guhyakas and Rākṣasas, was also serving him."
T[35] = "The supreme lord Śiva was fixed on the path of knowledge, austerity, and yoga. He is the friend of the whole universe. Out of affection, he acts for the welfare of all the worlds."
T[36] = "He bore the marks dear to ascetics: sacred ashes, a staff, matted hair, and a deerskin. His body shone with the color of an evening cloud, and he wore the crescent moon on his head."
T[37] = "He was seated on a mat of darbha grass. He was speaking about the eternal Brahman to Nārada, who had asked him, while other saintly persons listened."
T[38] = "He had placed his left lotus foot upon his right thigh, near the knee. His arm rested upon his knee, and he held a string of rudrākṣa beads. He sat with his fingers in the gesture of logical teaching."
T[39] = "Lord Śiva, the lord of the mountain, was resting upon his yoga support, absorbed in the trance of Brahman realization. He is the first and foremost among all thinkers. The sages and the rulers of the worlds offered him obeisances with folded hands."
T[40] = "Lord Śiva's feet are worshiped by the leaders of both the demigods and the demons. Yet when he saw that Lord Brahmā had arrived, he rose at once. He bowed his head and offered respects to Brahmā, just as Lord Viṣṇu, the most worshipful, bowed to Kaśyapa Muni in his form as Vāmana."
T[41] = "Likewise, the other perfected beings and great sages seated around Lord Śiva, who is also called Nīlalohita, offered obeisances to Brahmā. After being honored in this way, Brahmā smiled and spoke to Lord Śiva, who wears the moon on his head and had bowed before him."
T[42] = "Lord Brahmā said: My lord, I know that you are the controller of the entire universe. You are both the womb and the seed of this cosmos. You are the Supreme Brahman, beyond both energy and its source, undivided and unchanging."
T[43] = "O lord, through your own natures as Śiva and Śakti, you create, maintain, and withdraw this universe. You do this playfully, just as a spider weaves its web and draws it back again."
T[44] = "Through Dakṣa as your instrument, you established the sacrifice so that its fruits of religious duty and prosperity could be attained. By you alone the boundaries of right conduct have been set in this world. Brāhmaṇas who are firm in their vows faithfully uphold them."
T[45] = "O auspicious lord, to those who perform auspicious deeds you grant heaven or the supreme abode. To those who perform inauspicious deeds you assign terrible darkness. Why, then, do these results sometimes seem reversed for someone?"
T[46] = "Saintly devotees who have offered their lives at your lotus feet see you present in all beings. They see all beings resting in you, not separate from you. Such saintly persons are generally not overcome by anger, as animals are."
T[47] = "Those who see differences and look only at fruitive acts have impure hearts. Their hearts constantly burn at the prosperity of others. They wound others with harsh and cutting words. Yet they are already slain by providence. A great personality like you should not kill them."
T[48] = "At times, those whose minds are touched by the insurmountable illusory energy of Lord Padmanābha see things as separate and commit offenses. Saintly persons show mercy to them out of compassion. Knowing that such offenses happen by the force of providence, they do not use their strength against them."
T[49] = "O lord, the insurmountable illusory energy of the Supreme Person never touches your mind. You see everything. Therefore, please show mercy here to those whose minds are bewildered by that energy and attached to fruitive acts."
T[50] = "O Lord Śiva, please restore this ruined sacrifice of Dakṣa, the lord of created beings. Because of you, it remains unfinished. The unworthy priests did not give you your share, though you deserve a share. Yet it is by you alone that a sacrifice is brought to completion."
T[51] = "Let Dakṣa, the performer of the sacrifice, come back to life. Let Bhaga regain his eyes. Let Bhṛgu's mustache grow back, and let Pūṣā have his teeth as before."
T[52] = "O Lord Śiva, the demigods and the priests had their limbs broken by weapons and stones. By your mercy, let them quickly recover from all their injuries."
T[53] = "O Rudra, let the remnants of the sacrifice be your share. O destroyer of the sacrifice, let this sacrifice be completed today through your share."

TE_TITLE = "బ్రహ్మదేవుడు పరమశివుని ప్రసన్నుని చేయుట"
TE_INTRO = (
    "ఈ అధ్యాయమునందు శ్రీ మైత్రేయ మహర్షి, దక్షయజ్ఞ విధ్వంసము తరువాత బ్రహ్మదేవుడు పరమశివుని ఏ విధముగా శాంతింపజేసెనో వర్ణించుచున్నారు. "
    "గాయపడి భయభ్రాంతులైన దేవతలు బ్రహ్మదేవుని సమీపించి జరిగినదంతయు విన్నవించిరి. "
    "మహాశక్తిమంతుని పట్ల అపరాధము చేసినచో ఎన్నటికిని శ్రేయస్సు కలుగదని బ్రహ్మదేవుడు వివరించి, పరమశివుని క్షమాపణ వేడుకొనుమని వారికి ఉపదేశించెను. "
    "పిదప బ్రహ్మదేవుడు దేవతలను, పితృదేవతలను, ప్రజాపతులను వెంటబెట్టుకొని కైలాస పర్వతమునకు వెళ్ళెను. "
    "కైలాసము యొక్క సౌందర్యము, అలకానగరము, సౌగంధిక వనము మరియు పవిత్రములైన నంద, అలకనంద నదులు ఈ అధ్యాయమునందు వర్ణింపబడినవి. "
    "ఒక మహావటవృక్షము క్రింద ప్రశాంతముగా ధ్యానమునందు ఆసీనుడై, నారదునికి సనాతన బ్రహ్మతత్త్వమును ఉపదేశించుచున్న పరమశివుని వారు దర్శించిరి. "
    "పరమశివుడు లేచి బ్రహ్మదేవునికి నమస్కరించెను. "
    "బ్రహ్మదేవుడు శివుని విశ్వేశ్వరునిగా స్తుతించి, అపరాధులపై దయ చూపుమని ప్రార్థించెను. "
    "యజ్ఞమును పునరుద్ధరించి, దక్షుని బ్రతికించి, గాయపడినవారిని స్వస్థపరచి, యజ్ఞమునందు తన భాగమును స్వీకరింపుమని ఆయన శివుని వేడుకొనెను."
)

TE = {}
TE[1] = "మైత్రేయ మహర్షి ఇట్లనిరి: అంతట దేవతలందరు రుద్రుని సైనికులచే పరాజితులైరి. త్రిశూలములు, పట్టిశములు, ఖడ్గములు, గదలు, పరిఘలు మరియు ముద్గరములతో వారు దెబ్బలు తినిరి."
TE[2] = "వారి అవయవములన్నియు తెగి గాయపడియుండెను. ఋత్విక్కులతోను, సభాసదులతోను కలిసి వారు భయముతో వ్యాకులపడిరి. వారు స్వయంభువైన బ్రహ్మదేవుని సమీపించి నమస్కరించిరి. పిదప జరిగినదంతయు ఆయనకు సంపూర్ణముగా విన్నవించిరి."
TE[3] = "కమలసంభవుడైన బ్రహ్మదేవుడును, విశ్వాత్మయైన శ్రీమన్నారాయణుడును ఇదంతయు జరుగబోవునని ముందుగానే ఎరిగియుండిరి. అందువలననే వారు దక్షుని యజ్ఞమునకు వెళ్ళలేదు."
TE[4] = "అదంతయు విని ప్రభువైన బ్రహ్మదేవుడు ఇట్లు పలికెను: మహాతేజస్వియైన పురుషుని పట్ల అపరాధము చేసినచో, శ్రేయస్సును కోరువారికి అది క్షేమమును కలిగింపదు. సాధారణముగా దాని వలన ఎన్నడును మేలు కలుగదు."
TE[5] = "యజ్ఞభాగమునకు అర్హుడైన పరమశివునికి ఆయన భాగమును ఈయక మీరు అపరాధము చేసితిరి. అయినను, పరిశుద్ధమైన మనస్సుతో ఆయనను సమీపించి ఆయన పాదపద్మములను ఆశ్రయింపుడు. ఆయన శీఘ్రముగా ప్రసన్నుడగువాడు, కావున ఆయన అనుగ్రహమును వేడుకొనుడు."
TE[6] = "యజ్ఞమును మరల సజీవము చేయవలెనని మీరు కోరుచున్నారు. పరమశివుడు ఇప్పుడే తన ప్రియపత్నిని కోల్పోయెను. కఠినవాక్యములచే ఆయన హృదయము గాయపడెను. ఆయన కోపించినచో సమస్త లోకములును, లోకపాలకులును నిలువజాలరు. కావున శీఘ్రముగా ఆయన వద్దకు వెళ్ళి క్షమాపణ వేడుకొనుడు."
TE[7] = "నేను గాని, యజ్ఞపురుషుడు గాని, మీరు గాని, ఇతర దేహధారులు గాని, మునులు గాని పరమశివుని యథార్థ తత్త్వమును ఎరుగము. ఆయన బలపరాక్రమముల పరిమాణమును ఎవ్వరును ఎరుగరు. ఆయన పరిపూర్ణ స్వతంత్రుడు. అట్టి ప్రభువు విషయమున ఎవరు ఏ ఉపాయమును ఆలోచింపగలరు?"
TE[8] = "ఈ విధముగా దేవతలకు ఉపదేశించి, అజుడైన బ్రహ్మదేవుడు తన లోకము నుండి బయలుదేరెను. దేవతలు, పితృదేవతలు మరియు ప్రజాపతులు ఆయనను అనుసరించిరి. పర్వతశ్రేష్ఠమైన కైలాసమునకు వారు వెళ్ళిరి. అది అసురుల పురములను ధ్వంసము చేసిన పరమశివునికి ప్రియమైన నివాసము."
TE[9] = "జన్మచేత, ఓషధులచేత, తపస్సుచేత, మంత్రములచేత మరియు యోగముచేత సిద్ధిని పొందిన మానవేతర జీవులు కైలాసమునందు సదా నివసించుచుందురు. కిన్నరులు, గంధర్వులు అచ్చట వసించుదురు. అప్సరసలు ఆ పర్వతమును ఎల్లప్పుడు ఆవరించియుందురు."
TE[10] = "కైలాసమునకు నానావిధ మణిమయములైన శిఖరములు కలవు. అవి అనేక విధములైన ధాతువులచే చిత్రవిచిత్రముగా శోభిల్లుచున్నవి. అది అనేక వృక్షములతోను, లతలతోను, పొదలతోను నిండియున్నది. అనేక మృగసమూహములు అచ్చట సంచరించుచుండును."
TE[11] = "అచ్చట అనేక నిర్మలమైన జలపాతములును, అనేక గుహలును, ఎత్తైన చరియలును కలవు. సిద్ధుల పత్నులు తమ ప్రియపతులతో విహరించుటకు అది రమణీయమైన స్థానము."
TE[12] = "ఆ పర్వతము నెమళ్ళ కేకారవములతోను, మదముచే కన్నుగానని తుమ్మెదల ఝంకారముతోను ప్రతిధ్వనించుచుండును. కోకిలల గానములతోను, ఇతర పక్షుల కిలకిలారావములతోను అది నిండియుండును."
TE[13] = "ఎత్తైన కల్పవృక్షములతో ఆ పర్వతము చేతులెత్తి పక్షులను పిలుచుచున్నట్లుండును. సంచరించుచున్న ఏనుగులతో అది నడచుచున్నట్లుండును. హోరుమను జలపాతములతో అది బిగ్గరగా మాట్లాడుచున్నట్లుండును."
TE[14] = "మందారములు, పారిజాతములు, సరళ వృక్షములు ఆ పర్వతమును శోభింపజేయుచున్నవి. తమాలములు, సాలములు, తాళములు, కోవిదారములు, అసనములు మరియు అర్జున వృక్షములు దానిని అలంకరించుచున్నవి."
TE[15] = "మామిడి, కదంబ, నీప, నాగ, పున్నాగ మరియు చంపక వృక్షములు కూడ అచ్చట కలవు. పాటల, అశోక, బకుల, కుంద మరియు కురబక వృక్షములును అచ్చట పెరుగుచున్నవి."
TE[16] = "బంగారువన్నె గల శతపత్ర కమలములతోను, వరరేణుక పుష్పములతోను, జాజిపూలతోను ఆ పర్వతము అలంకరింపబడియున్నది. కుబ్జక, మల్లిక మరియు మాధవీ లతలు దానిని శోభింపజేయుచున్నవి."
TE[17] = "పనస, ఉదుంబర, అశ్వత్థ, ప్లక్ష, న్యగ్రోధ మరియు హింగు వృక్షములు అచ్చట కలవు. భూర్జ వృక్షములు, ఓషధులు, పోకచెట్లు, రాజపూగములు మరియు నేరేడు చెట్లు కూడ అచ్చట కలవు."
TE[18] = "ఖర్జూర, ఆమ్రాతక, మామిడి, ప్రియాల, మధూక మరియు ఇంగుద వృక్షములతో ఆ పర్వతము ప్రకాశించుచున్నది. ఇంకను అనేక జాతుల వృక్షములు, వెదుళ్ళు మరియు కీచకములనెడు వెదురుపొదలు అచ్చట పెరుగుచున్నవి."
TE[19] = "కుముద, ఉత్పల, కహ్లార మరియు శతపత్ర కమలములతో నిండిన సరస్సులు ఆ పర్వతమును శోభింపజేయుచున్నవి. ఆ కమలసరస్సుల యందు పక్షిసమూహములు మధురముగా కూయుచుండును."
TE[20] = "జింకలు, కోతులు, అడవిపందులు, సింహములు, ఎలుగుబంట్లు మరియు ముళ్ళపందులు అచ్చట నివసించుచున్నవి. గవయములు, శరభములు, పులులు, రురుమృగములు, దున్నలు మొదలగు అనేక జంతువులు కూడ అచ్చట కలవు."
TE[21] = "కర్ణాంత్రములు, ఏకపదములు, అశ్వాస్యములు, తోడేళ్ళు మరియు కస్తూరిమృగములు కూడ అచ్చట ఆనందముగా నివసించును. అరటితోటలచే ఆవరింపబడిన కమలసరస్సుల తీరములు అచ్చట మనోహరముగా శోభిల్లుచుండును."
TE[22] = "సతీదేవి స్నానము చేయుటచే మరింత పవిత్రమైన జలములు గల నందానది ఆ పర్వతమును చుట్టి ప్రవహించుచున్నది. భూతపతియైన పరమశివుని ఆ పర్వతమును చూచి దేవతలు ఆశ్చర్యచకితులైరి."
TE[23] = "అచ్చట దేవతలు అలక అను పేరుగల సుందరమైన నగరమును చూచిరి. సౌగంధికమను వనమును కూడ వారు చూచిరి. ఆ వనమునందు అదే పేరుగల సౌగంధిక కమలము వికసించుచుండును."
TE[24] = "ఆ నగరము వెలుపల నంద, అలకనంద అను రెండు నదులు ప్రవహించుచున్నవి. సమస్త తీర్థములకు మూలమైన భగవంతుని పాదపద్మముల రేణువును అవి మోసుకొని వచ్చుచున్నవి. అందువలన అవి అత్యంత పవిత్రములైనవి."
TE[25] = "ఓ విదురా, దేవాంగనలు తమ విమానముల నుండి దిగి ఆ నదులయందు ప్రవేశింతురు. రతిక్రీడలచే అలసిన వారు జలములయందు మునిగి క్రీడించుచు, తమ పతులపై నీటిని చల్లుదురు."
TE[26] = "ఆ స్త్రీలు స్నానము చేయునప్పుడు వారి శరీరముల నుండి జారిన క్రొత్త కుంకుమచే ఆ నీరు పసుపువన్నెగా మారును. దాహము లేకున్నను ఏనుగులు ఆ నీటిని త్రాగును, తమ ఆడ ఏనుగులచేతను త్రాగించును."
TE[27] = "ముత్యములు, బంగారము మరియు మహారత్నములతో అలంకరింపబడిన వందలాది విమానములతో అలకానగరము నిండియుండును. యక్షస్త్రీలతో కూడిన ఆ నగరము మెరుపులతో కూడిన మేఘములు గల ఆకాశమువలె ప్రకాశించుచుండును."
TE[28] = "యక్షేశ్వరుడైన కుబేరుని నగరమగు అలకను దాటి, దేవతలు సౌగంధిక వనము మీదుగా సాగిపోయిరి. రంగురంగుల పుష్పములు, ఫలములు, పత్రములు గల కల్పవృక్షములతో ఆ వనము హృదయమును ఆకర్షించుచుండును."
TE[29] = "ఆ వనమునందు కోకిలాది పక్షుల గానముతో తుమ్మెదల ఝంకారము కలిసి మారుమ్రోగుచుండును. అది హంసల సమూహములకు ఎంతో ప్రియమైనది. అచ్చటి జలాశయములు కమలములతో నిండియుండును."
TE[30] = "అడవి ఏనుగులు అచ్చటి హరిచందన వృక్షములకు తమ శరీరములను రాసుకొనును. ఆ సుగంధమును మోసుకొని వచ్చు వాయువు యక్షస్త్రీల మనస్సులను మాటిమాటికి కలవరపరచును."
TE[31] = "వైడూర్యమణులతో నిర్మింపబడిన మెట్లు గల దిగుడుబావులు కమలమాలలతో శోభిల్లుచుండెను. కింపురుషులు వాటిని సేవించుచుండిరి. ఇవన్నియు చూచుచు దేవతలు సమీపమునందే ఒక మహావటవృక్షమును దర్శించిరి."
TE[32] = "ఆ వటవృక్షము నూరు యోజనముల ఎత్తు గలది. దాని కొమ్మలు డెబ్బది యైదు యోజనముల వరకు విస్తరించియుండెను. అది చుట్టును నిశ్చలమైన చల్లని నీడను ప్రసరించుచుండెను. దానియందు పక్షిగూళ్ళు లేవు, అది సర్వతాపరహితమై యుండెను."
TE[33] = "ఆ వృక్షము మహాయోగశక్తితో నిండినది, ముముక్షువులకు శరణ్యమైనది. దాని క్రింద పరమశివుడు ఆసీనుడై యుండుటను దేవతలు చూచిరి. ఆయన క్రోధమును పూర్తిగా విడిచిన కాలస్వరూపునివలె కనిపించెను."
TE[34] = "పరమశివుని దివ్యరూపము పరిపూర్ణ శాంతితో విలసిల్లుచుండెను. సనందనాది శాంతస్వభావులైన మహాసిద్ధులు ఆయనను ఉపాసించుచుండిరి. గుహ్యకులకు, రాక్షసులకు ప్రభువైన ఆయన సఖుడు కుబేరుడు కూడ ఆయనను సేవించుచుండెను."
TE[35] = "సర్వేశ్వరుడైన పరమశివుడు విద్య, తపస్సు, యోగము అను మార్గమునందు స్థిరుడై యుండెను. ఆయన సమస్త విశ్వమునకు ఆప్తమిత్రుడు. వాత్సల్యముతో ఆయన సకల లోకముల మంగళము కొరకు ప్రవర్తించును."
TE[36] = "ఆయన తాపసులకు ప్రీతికరములైన చిహ్నములను ధరించియుండెను: విభూతి, దండము, జటలు మరియు జింకచర్మము. సంధ్యాకాలపు మేఘమువంటి కాంతితో ఆయన దేహము ప్రకాశించుచుండెను. ఆయన చంద్రరేఖను శిరస్సుపై ధరించియుండెను."
TE[37] = "ఆయన దర్భలతో అల్లిన ఆసనముపై కూర్చుండియుండెను. ప్రశ్నించిన నారదునికి ఆయన సనాతన బ్రహ్మతత్త్వమును ఉపదేశించుచుండెను. ఇతర సాధుపురుషులు దానిని శ్రద్ధగా వినుచుండిరి."
TE[38] = "ఆయన తన ఎడమ పాదపద్మమును కుడి తొడపై మోకాలి సమీపమున ఉంచియుండెను. ఆయన బాహువు మోకాలిపై ఆనియుండెను, చేతియందు రుద్రాక్షమాలను ధరించియుండెను. ఆయన వ్రేళ్ళను తర్కముద్రయందు నిలిపి ఆసీనుడై యుండెను."
TE[39] = "గిరీశుడైన పరమశివుడు యోగపట్టమును ఆశ్రయించి, బ్రహ్మనిర్వాణ సమాధియందు నిమగ్నుడై యుండెను. ఆయన మననశీలురందరిలో ఆద్యుడు, అగ్రగణ్యుడు. మునులును, లోకపాలకులును చేతులు జోడించి ఆయనకు ప్రణమిల్లిరి."
TE[40] = "పరమశివుని పాదములను దేవతల, దానవుల నాయకులు పూజింతురు. అయినను బ్రహ్మదేవుడు విచ్చేసెనని గ్రహించి ఆయన వెంటనే లేచి నిలబడెను. పరమపూజ్యుడైన శ్రీమహావిష్ణువు వామనరూపమున కశ్యప మునికి నమస్కరించినట్లే, ఆయన శిరస్సు వంచి బ్రహ్మదేవునికి నమస్కరించెను."
TE[41] = "అదే విధముగా, నీలలోహితుడైన పరమశివుని చుట్టూ కూర్చుండిన ఇతర సిద్ధగణములును, మహర్షులును బ్రహ్మదేవునికి నమస్కరించిరి. ఈ విధముగా గౌరవింపబడిన బ్రహ్మదేవుడు చిరునవ్వు నవ్వుచు, తనకు ప్రణామము చేసిన చంద్రశేఖరునితో ఇట్లు పలికెను."
TE[42] = "బ్రహ్మదేవుడు ఇట్లనెను: ఓ ప్రభూ, నీవు సమస్త విశ్వమునకు ఈశ్వరుడవని నేనెరుగుదును. ఈ జగత్తునకు యోనియు, బీజమును నీవే. శక్తికిని, దాని మూలమైన శివునికిని అతీతమైన, అఖండమైన, నిర్వికారమైన పరబ్రహ్మము నీవే."
TE[43] = "ఓ భగవాన్, శివశక్తి స్వరూపములచే నీవే ఈ విశ్వమును సృష్టించుచున్నావు, పాలించుచున్నావు, ఉపసంహరించుచున్నావు. సాలెపురుగు తన గూడును అల్లి మరల ఉపసంహరించుకొనునట్లు నీవు ఇదంతయు క్రీడగా చేయుచున్నావు."
TE[44] = "ధర్మార్థములనెడు ఫలములు లభించుటకై, దక్షుని సాధనముగా చేసికొని నీవే యజ్ఞమును సృష్టించితివి. లోకమునందు ధర్మమర్యాదలన్నియు నీచేతనే స్థాపింపబడినవి. వ్రతనిష్ఠులైన బ్రాహ్మణులు వాటిని శ్రద్ధతో పాటించుచున్నారు."
TE[45] = "ఓ మంగళస్వరూపా, శుభకర్మలు చేయువారికి నీవు స్వర్గమును గాని, పరమపదమును గాని ప్రసాదించుచున్నావు. అశుభకర్మలు చేయువారికి భయంకరమైన అంధకారమును విధించుచున్నావు. అయినచో కొందరికి ఆ ఫలితములు విపరీతముగా ఎందుకు కనిపించుచున్నవి?"
TE[46] = "నీ పాదపద్మములకు తమ జీవితములను అర్పించిన సాధుభక్తులు సమస్త భూతములయందు నిన్నే దర్శింతురు. సమస్త భూతములను నీయందు అభిన్నముగా చూచుదురు. అట్టి సత్పురుషులు సాధారణముగా పశువులవలె క్రోధమునకు లోనుకారు."
TE[47] = "భేదబుద్ధి కలవారు, కేవలము కామ్యకర్మలనే చూచువారు దుష్టహృదయులు. ఇతరుల అభ్యుదయమును చూచి వారి హృదయములు నిరంతరము దహించుచుండును. మర్మభేదకములైన కఠినవాక్యములతో వారు ఇతరులను బాధింతురు. అట్టివారు ఇదివరకే దైవముచే హతులైనవారు. నీవంటి మహాత్ముడు వారిని వధింపరాదు."
TE[48] = "పద్మనాభుని దాటరాని మాయచే స్పృశింపబడిన బుద్ధి గలవారు భేదదృష్టితో కొన్నిసార్లు అపరాధము చేయుదురు. సాధువులు కరుణతో వారిపై దయ చూపుదురు. అట్టి అపరాధములు దైవబలముచే జరుగుచున్నవని ఎరిగి, వారు తమ పరాక్రమమును వారిపై ప్రయోగింపరు."
TE[49] = "ఓ ప్రభూ, పరమపురుషుని దాటరాని మాయ నీ బుద్ధిని ఎన్నడును స్పృశింపదు. నీవు సర్వదర్శివి. కావున ఆ మాయచే మోహితులై, కామ్యకర్మలయందు ఆసక్తమైన మనస్సులు గలవారిపై నీవు ఇచ్చట అనుగ్రహము చూపవలెను."
TE[50] = "ఓ పరమశివా, ప్రజాపతియైన దక్షుని ఈ యజ్ఞము ధ్వంసమైనది, దయచేసి దానిని ఉద్ధరింపుము. నీ కారణముగా అది అసంపూర్ణముగా మిగిలిపోయినది. యజ్ఞభాగమునకు అర్హుడవైన నీకు దుష్టులైన యాజకులు నీ భాగమును ఈయలేదు. అయినను నీ వలననే యజ్ఞము పరిపూర్ణమగును."
TE[51] = "యజమానుడైన ఈ దక్షుడు మరల జీవించుగాక. భగుడు తన నేత్రములను తిరిగి పొందుగాక. భృగువు మీసములు మరల మొలచుగాక. పూషునికి పూర్వమువలె దంతములు కలుగుగాక."
TE[52] = "ఓ పరమశివా, ఆయుధములచేతను, రాళ్ళచేతను దేవతల యొక్కయు, ఋత్విక్కుల యొక్కయు అవయవములు విరిగిపోయినవి. నీ అనుగ్రహముచే వారు తమ గాయములన్నిటి నుండి శీఘ్రముగా స్వస్థులగుదురుగాక."
TE[53] = "ఓ రుద్రా, యజ్ఞమునందు మిగిలిన శేషము నీ భాగమగుగాక. ఓ యజ్ఞవినాశకా, నీ భాగముతో ఈ యజ్ఞము నేడు పరిపూర్ణమగుగాక."

META = {
    "skandha_num": 4,
    "chapter_num": 6,
    "total_verses": N,
    "canto_name_sanskrit": "चतुर्थः स्कन्धः",
    "chapter_name_sanskrit": "अथ षष्ठोऽध्यायः - ब्रह्मादिभिः शिवप्रसादनम्",
    "chapter_title_en": EN_TITLE,
    "prev_chapter_url": "../ch05/sb_4_5",
    "next_chapter_url": "../ch07/sb_4_7",
}
COLOPHON = "॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां चतुर्थस्कन्धे षष्ठोऽध्यायः ॥"

UI_EN = {
    "canto_badge": "Skandha 4",
    "chapter_badge": "Chapter 6 · 53 Shlokas",
    "canto_title": "Skandha 4: The Creation of the Fourth Order",
    "chapter_title": "Chapter 6: " + EN_TITLE,
    "chapter_overview_label": "Chapter Overview",
    "chapter_intro": EN_INTRO,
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
    "colophon_sanskrit": COLOPHON,
    "colophon_translation": "Thus ends the Sixth Chapter of the Fourth Skandha of the glorious Śrīmad Bhāgavata Mahāpurāṇa.",
}
UI_TE = {
    "canto_badge": "4వ స్కంధము",
    "chapter_badge": "అధ్యాయము 6 · 53 శ్లోకములు",
    "canto_title": "4వ స్కంధము: చతుర్థ స్కంధము",
    "chapter_title": "అధ్యాయము 6: " + TE_TITLE,
    "chapter_overview_label": "అధ్యాయ సంగ్రహము",
    "chapter_intro": TE_INTRO,
    "view_mode_label": "వీక్షణ:",
    "mode_all_btn": "అన్నీ",
    "mode_shloka_btn": "📿 శ్లోకములు",
    "mode_meaning_btn": "📖 అర్థము",
    "verses_label": "శ్లోకములు:",
    "shloka_prefix": "శ్లోకము",
    "translation_label": "అనువాదము",
    "prev_chapter_btn": "మునుపటి అధ్యాయము",
    "next_chapter_btn": "తర్వాతి అధ్యాయము",
    "contents_btn": "అన్ని అధ్యాయములు",
    "back_to_top_btn": "పైకి వెళ్ళుము",
    "colophon_sanskrit": COLOPHON,
    "colophon_translation": "శ్రీమద్భాగవత మహాపురాణమునందలి 4వ స్కంధములో 6వ అధ్యాయము సమాప్తము.",
}


def build(ui, verses, fname, latin_ok):
    tr = dict(ui)
    tl = {}
    for v in range(1, N + 1):
        t = verses[v]
        assert "(" not in t and ")" not in t and " / " not in t, (fname, v)
        if not latin_ok:
            assert not any("a" <= c.lower() <= "z" for c in t), (fname, v)
            for bad in ("స్వకీయ", "తన స్వంత"):
                assert bad not in t, (fname, v, bad)
        tr["v%d_translation" % v] = t
        s = S[v]
        assert s.endswith(" ॥ %d ॥" % v), v
        tl["v%d_sanskrit" % v] = s
        tl["v%d_iast" % v] = sanskrit_to_iast(s, v)
    assert "(" not in ui["chapter_intro"]
    data = {"meta": META, "translate": tr, "transliterate": tl}
    os.makedirs(BASE, exist_ok=True)
    path = os.path.join(BASE, fname)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("WROTE", path)
    return tl


def main():
    assert len(S) == N and len(T) == N and len(TE) == N
    tl = build(UI_EN, T, "en_base.json", True)
    build(UI_TE, TE, "te_base.json", False)
    for v in range(1, N + 1):
        print(tl["v%d_iast" % v])


if __name__ == "__main__":
    main()
