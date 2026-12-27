# Case study media + interactive data (v6, 23 Dec 2026). exec'd after content_cases.py.
# Videos: BN's uploads, trimmed to 30-35s web loops. Maison Safqa clip 1 left out (carries TikTok's AI-generated label).

CASES["maison-safqa"]["ar"]["tag"] = "عروض أزياء وجمال"
CASES["maison-safqa"]["en"]["tag"] = "Flash sales, fashion and beauty"

CASE_MEDIA = {
 "dkny": dict(
   codes=["MT7", "MT11"],
   videos=[
     dict(id="dkny-1", dur="PT30S", ar=("ستوري سناب: مشهورة تعرض قطع DKNY مع كودها", "سناب شات"), en=("Snapchat story: a creator shows DKNY pieces with her own code", "Snapchat")),
     dict(id="dkny-2", dur="PT30S", ar=("مشهورة تمر على عروض DKNY بكود MT11", "فيديو مشهور"), en=("A creator walks through DKNY deals with code MT11", "Creator video")),
   ],
   phases=[(1000, 100, "خلصت في أسبوع", "Done in 1 week"), (4000, 100, "خلصت في أسبوع", "Done in 1 week"), (9000, 100, "خلصت في 3 أسابيع", "Done in 3 weeks"),
           (24000, 85, "85% حتى 18 نوفمبر 2026", "85% as of 18 Nov 2026"), (60000, 0, "ملتزمة", "Committed")],
   faq=[("كيف قاست DKNY مبيعات كل مشهور؟", "كل مشهور انعتمد عن طريق تطبيق المشاهير وأخذ كود خاص فيه، فكل بيعة رجعت للشخص اللي جابها. وتقدم المرحلة مقابل هدفها يبان أول بأول.",
         "How did DKNY measure each creator's sales?", "Every creator was approved through the creator app and got a unique code, so every sale traced back to whoever drove it. Progress against the phase target showed live."),
        ("كم أخذت أول مرحلة؟", "أسبوع واحد. والمرحلة الثانية أسبوع بعدها، والثالثة ثلاث أسابيع.",
         "How long did Phase 1 take?", "One week. Phase 2 took another week, and Phase 3 took three weeks."),
        ("وش يعني نموذج المراحل؟", "كل مرحلة لها هدف مبيعات ثابت، والمرحلة اللي بعدها ما تبدأ إلا لما تقرب الحالية من هدفها. ولما توصل المرحلة 80%، تنجهز اللي بعدها.",
         "What is the phase model?", "Every phase has a fixed revenue target, and the next phase starts only as the current one nears its target. At 80%, the next phase is lined up.")]),
 "maison-safqa": dict(
   codes=["SQ9"],
   videos=[
     dict(id="maison-1", dur="PT30S", ar=("فتح طلب: مجوهرات من Maison Safqa بكود SQ9", "فيديو فتح طلب"), en=("Unboxing: Maison Safqa jewellery with code SQ9", "Unboxing")),
     dict(id="maison-2", dur="PT30S", ar=("مشهورة تختار عروض العناية الكورية من Maison Safqa", "فيديو مشهور"), en=("A creator picks Maison Safqa K-beauty deals", "Creator video")),
   ],
   phases=[(1000, 100, "خلصت", "Done"), (4000, 100, "خلصت", "Done"), (9000, 100, "خلصت", "Done"), (16000, 100, "خلصت، 20 نوفمبر 2026", "Done, 20 Nov 2026")],
   faq=[("كم مشهور اشتغل على حملة Maison Safqa؟", "34 مشهور، كل واحد بكود مقاس، وكل أسبوع تطلع الأكواد الأعلى عشان الجهد يروح للي يبيع.",
         "How many creators worked on the Maison Safqa campaign?", "34 creators, each with a tracked code. The top codes surfaced weekly so effort moved to whoever sold."),
        ("كيف كانت Maison Safqa تتابع الطلبات؟", "كانت تشوف الطلبات والمبيعات وتقدّم المرحلة أول بأول، بدون انتظار تقرير آخر الشهر.",
         "How did Maison Safqa follow its orders?", "It saw orders, revenue and phase progress as they happened, without waiting for a monthly report."),
        ("وش صار بعد المرحلة الرابعة؟", "خلصت في 20 نوفمبر 2026، مع 18 طلب في أسبوع واحد في نوفمبر. وفي الطريق رشّحت علامة ثانية لنا.",
         "What happened after Phase 4?", "It closed on 20 Nov 2026, with 18 orders in a single week in November. Along the way, the brand referred another brand to us.")]),
 "rightbite": dict(
   codes=["MT14256"],
   videos=[
     dict(id="rightbite-1", dur="PT35S", ar=("عميل يطلب خطة Rightbite ويدخل كود المشهور MT14256", "تسجيل شاشة"), en=("A customer orders a Rightbite plan with creator code MT14256", "Screen recording")),
   ],
   phases=[(1000, 100, "خلصت", "Done"), (4000, 100, "خلصت", "Done"), (9000, 100, "خلصت في 20 يوم نشاط", "Done in 20 active days"),
           (16000, 100, "خلصت", "Done"), (22500, 100, "خلصت", "Done"), (60000, 7, "شغالة، 7% (4,468 دولار) حتى 22 نوفمبر 2026", "Live, 7% ($4,468) as of 22 Nov 2026")],
   faq=[("كيف تعاملتوا مع مناطق التوصيل؟", "طابقنا المشاهير مع مناطق توصيل Rightbite قبل التفعيل، فكل بيعة كانت بيعة تقدر العلامة توصلها.",
         "How did you handle delivery zones?", "We matched creators to Rightbite's delivery zones before activation, so every sale was one the brand could fulfil."),
        ("وش صار لما وقفت الحملة؟", "وقفت Rightbite 38 يوم في مارس، والخطة بقت جاهزة، والحملة رجعت بدون ما تخسر اللي بنته.",
         "What happened when the campaign paused?", "Rightbite paused for 38 days in March. The plan stayed ready and the campaign restarted without losing ground."),
        ("كم كبر هدف المرحلة؟", "من 1,000 دولار في المرحلة الأولى إلى 60,000 دولار في المرحلة السادسة: 60 ضعف.",
         "How much did the phase target grow?", "From $1,000 in Phase 1 to $60,000 in Phase 6: 60 times.")]),
}

# rebuild the three case pages around the media
def _case_blocks(cid, lang, challenge, solution, results):
    L = 0 if lang == "ar" else 1
    m = CASE_MEDIA[cid]
    faqs = [(a, b, c, d) for a, b, c, d in m["faq"]] + [FAQ_COST]
    others = [x for x in CASES if x != cid]
    return [("casehero", {"id": cid}), ("toc", {}), challenge, ("videos", {"id": cid}), solution, ("codetrail", {"id": cid}),
            results, ("phasechart", {"id": cid}), ("laddercalc", {}), faq(*faqs), ("cases", {"ids": others})]

for _p in PAGES:
    if _p["kind"] == "case":
        cid = _p["id"]
        for lang in ("ar", "en"):
            old = _p[lang]["blocks"]
            prose = [b for b in old if b[0] == "prose"]
            _p[lang]["blocks"] = _case_blocks(cid, lang, *prose[:3])
            _p[lang]["blocks"][-1][1]["h2"] = "قصص ثانية" if lang == "ar" else "More case studies"
        _p["hero_chat"] = False
