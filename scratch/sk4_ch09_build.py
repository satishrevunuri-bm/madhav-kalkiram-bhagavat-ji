# -*- coding: utf-8 -*-
"""Build sk4/ch09/en_base.json and te_base.json (SB 4.9 - Dhruva Maharaja Returns Home)."""
import json
import os
import re

from sk4_ch07_build import to_iast  # noqa: F401
from sk4_ch09_text import S, EN, TE, EN_INTRO, TE_INTRO

BASE = r"c:\BHAVISHYAMALIKA\QnAProject\madhav-kalkiram-bhagavat-ji\src\jsons\sk4\ch09"
N = 67


def sanskrit_to_iast(text, num):
    res = []
    for ln in text.split("\n"):
        ln = ln.replace(" ॥ %d ॥" % num, "").rstrip()
        if ln.endswith(" ।"):
            ln = ln[:-2]
        res.append(to_iast(ln).lower())
    res[-1] = res[-1] + " (%d)" % num
    return "\n".join(res)


def to_telugu(text):
    out = []
    for ch in text:
        o = ord(ch)
        if 0x0901 <= o <= 0x094D or o in (0x0960, 0x0961, 0x0962, 0x0963):
            out.append(chr(o + 0x300))
        elif 0x0900 <= o <= 0x097F and ch not in "।॥":
            raise ValueError("unmapped %r" % ch)
        else:
            out.append(ch)
    return "".join(out)


TITLE = "Dhruva Mahārāja Returns Home"
TE_TITLE = "ధ్రువ మహారాజు స్వగృహమునకు మరలుట"
COLOPHON = "॥ इति श्रीमद्भागवते महापुराणे पारमहंस्यां संहितायां चतुर्थस्कन्धे नवमोऽध्यायः ॥"

META = {
    "skandha_num": 4,
    "chapter_num": 9,
    "total_verses": N,
    "canto_name_sanskrit": "चतुर्थः स्कन्धः",
    "chapter_name_sanskrit": "अथ नवमोऽध्यायः - ध्रुवस्य भगवद्दर्शनं गृहप्रत्यागमनं च",
    "chapter_title_en": TITLE,
    "prev_chapter_url": "../ch08/sb_4_8",
    "next_chapter_url": "../ch10/sb_4_10",
}


def write(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("WROTE", path)


def main():
    assert len(S) == N and len(EN) == N and len(TE) == N
    en_tr = {
        "canto_badge": "Skandha 4",
        "chapter_badge": "Chapter 9 · %d Shlokas" % N,
        "canto_title": "Skandha 4: The Creation of the Fourth Order",
        "chapter_title": "Chapter 9: " + TITLE,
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
        "colophon_translation": "Thus ends the Ninth Chapter of the Fourth Skandha of the glorious Śrīmad Bhāgavata Mahāpurāṇa.",
    }
    te_tr = {
        "canto_badge": "4వ స్కంధము",
        "chapter_badge": "అధ్యాయము 9 · %d శ్లోకములు" % N,
        "canto_title": "4వ స్కంధము: చతుర్థ స్కంధము",
        "chapter_title": "అధ్యాయము 9: " + TE_TITLE,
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
        "colophon_translation": "శ్రీమద్భాగవత మహాపురాణమునందలి 4వ స్కంధములో 9వ అధ్యాయము సమాప్తము.",
    }
    en_tl, te_tl = {}, {}
    latin = re.compile(r"[A-Za-z\u0100-\u024F\u1E00-\u1EFF]")
    for v in range(1, N + 1):
        e, t, s = EN[v], TE[v], S[v]
        assert "(" not in e and ")" not in e, ("en", v)
        assert "(" not in t and ")" not in t and not latin.search(t), ("te", v)
        for bad in ("స్వకీయ", "తన స్వంత"):
            assert bad not in t, ("te bad", v, bad)
        assert s.endswith(" ॥ %d ॥" % v), v
        en_tr["v%d_translation" % v] = e
        te_tr["v%d_translation" % v] = t
        en_tl["v%d_sanskrit" % v] = s
        en_tl["v%d_iast" % v] = sanskrit_to_iast(s, v)
        te_tl["v%d_sanskrit" % v] = to_telugu(s)
        te_tl["v%d_devanagari" % v] = s
    for txt in (EN_INTRO, TE_INTRO):
        assert "(" not in txt and ")" not in txt
    assert not latin.search(TE_INTRO)
    os.makedirs(BASE, exist_ok=True)
    write(os.path.join(BASE, "en_base.json"), {"meta": META, "translate": en_tr, "transliterate": en_tl})
    write(os.path.join(BASE, "te_base.json"), {"meta": META, "translate": te_tr, "transliterate": te_tl})


if __name__ == "__main__":
    main()
