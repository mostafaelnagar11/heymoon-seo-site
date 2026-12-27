# Punchline layer v4 (17 Dec 2026): H1s, leads and section headlines rewritten to sell.
# Built on the approved messages (1-4), the locked tagline and the locked UGC CTA. Facts unchanged. No em dashes.
# exec'd at the end of content.py; patches PAGES in place.

_BY = {p["id"]: p for p in PAGES}

def _set(pid, lang, h1=None, lead=None, h2=None):
    d = _BY[pid][lang]
    if h1: d["h1"] = h1
    if lead: d["lead"] = lead
    for old, new in (h2 or {}).items():
        hit = False
        for k, v in d.get("blocks", []):
            if isinstance(v, dict) and v.get("h2") == old:
                v["h2"] = new; hit = True
        assert hit, (pid, lang, old)

# ------------------------------------------------------------------ home
_set("home", "ar", lead="شاركنا رابط متجرك، والذكاء الاصطناعي يبني لك حملة مشاهير كاملة ويضمن مبيعاتها. أول حملة بـ 3,750 ريال، وإذا ما جابتها مبيعات نرجّع لك الفرق كاش.")
_set("home", "en", lead="Paste your store link. AI builds your full creator campaign and guarantees the sales. Your first campaign is $1,000, and if it sells less, we refund the difference in cash.")

# ------------------------------------------------------------------ how it works
_set("how", "ar", h1="تشاركنا رابط. <em>نبني لك حملة تبيع.</em>",
  lead="بلا نماذج، بلا بريف، بلا وكالة. خمسة وكلاء ذكاء اصطناعي يقرؤون متجرك، ويختارون المشاهير اللي يبيعون، ويكتبون البريف. وأنت توافق على شي واحد بس: الخطة والرقم المضمون.",
  h2={"الوكلاء اللي يشتغلون على حملتك": "خمسة وكلاء على حملتك، <em>وأنت ترتاح</em>",
      "ليش ما تختار المشاهير بنفسك؟": "ليش ما تختار المشاهير؟ <em>لأننا نضمن النتيجة.</em>",
      "وش يصير لما تبدأ الحملة": "بعد الإطلاق، <em>الميزانية تلحق المبيعات</em>",
      "شوفها شغالة على علامات حقيقية": "أرقام، <em>مو وعود</em>"})
_set("how", "en", h1="You paste a link. <em>We build a campaign that sells.</em>",
  lead="No forms, no brief, no agency. Five AI agents read your store, pick the creators who sell and write the brief. You approve one thing: the plan and the guaranteed number.",
  h2={"The agents working on your campaign": "Five agents on your campaign. <em>You get your time back.</em>",
      "Why you don't pick the creators": "Why don't you pick the creators? <em>Because we guarantee the result.</em>",
      "What happens once the campaign starts": "Once it's live, <em>budget chases sales</em>",
      "See it working for real brands": "Numbers, <em>not promises</em>"})

# ------------------------------------------------------------------ pricing
_set("pricing", "ar",
  lead="سعر واحد يشمل كل شي: أجور المشاهير، الإعلانات، وإدارة الحملة. تشوف رقم المبيعات المضمون قبل ما تدفع ريال، وإذا ما وصلناه، الفرق يرجع لك كاش.",
  h2={"ثلاث حملات، وكل حملة <em>مبيعاتها مضمونة</em>": "كل ما كبّرت، <em>كبر ضمانك</em>",
      "كيف يشتغل الضمان؟": "الضمان بالأرقام، <em>وبكلام واضح</em>",
      "ليش نقدر نضمن المبيعات؟": "ليش نقدر نضمن؟ <em>لأننا ما نبيع منشورات.</em>",
      "علامات بدأت من أول مرحلة وكبرت": "بدأوا بحملة وحدة. <em>وما وقفوا.</em>"})
_set("pricing", "en",
  lead="One price covers everything: creator fees, ad spend and management. You see the guaranteed sales number before you pay a dollar, and if we miss it, the difference comes back in cash.",
  h2={"Three campaigns, each with <em>guaranteed sales</em>": "The more you grow, <em>the bigger your guarantee</em>",
      "How the guarantee works": "The guarantee, <em>in plain numbers</em>",
      "Why we can guarantee sales": "Why can we guarantee it? <em>Because we don't sell posts.</em>",
      "Brands that started at phase one and kept growing": "They started with one campaign. <em>They didn't stop.</em>"})

# ------------------------------------------------------------------ faq / about / contact
_set("faq", "ar", h1="كل سؤال قبل ما تدفع، <em>بجواب واضح</em>",
  lead="السعر، الضمان، المشاهير، والقياس. وإذا ما لقيت سؤالك، شاركنا رابط متجرك وشوف خطتك بنفسك.")
_set("faq", "en", h1="Every question before you pay, <em>answered straight</em>",
  lead="Price, guarantee, creators and measurement. If your question isn't here, paste your store link and see your plan for yourself.")
_set("about", "ar",
  lead="متاجر كثير تدفع آلاف على مشاهير، وترجع بمشاهدات ولا طلب. بنينا هاي مون عشان نبيع الشي الوحيد اللي يهم صاحب المتجر: المبيعات، ونضمنها.",
  h2={"المشكلة اللي نحلها": "المشاهير يجيبون مشاهدات. <em>المتاجر تحتاج طلبات.</em>",
      "كيف نشتغل": "ثلاث قواعد <em>ما نتنازل عنها</em>"})
_set("about", "en",
  lead="Too many stores pay thousands for creators and get views, not orders. We built HeyMoon to sell the one thing a store owner cares about: sales, guaranteed.",
  h2={"The problem we solve": "Creators bring views. <em>Stores need orders.</em>",
      "How we work": "Three rules <em>we don't bend</em>"})
_set("contact", "ar", h1="تبغى تتكلم قبل؟ <em>حياك.</em>")
_set("contact", "en", h1="Want to talk first? <em>We're here.</em>")

# ------------------------------------------------------------------ integrations
_set("integrations", "ar", h1="مربوط مع متجرك. <em>كل طلب ينحسب.</em>",
  h2={"ليش الربط المباشر مهم؟": "لقطات الشاشة ما تثبت شي. <em>الطلبات تثبت.</em>"})
_set("integrations", "en", h1="Plugged into your store. <em>Every order counted.</em>",
  h2={"Why a direct connection matters": "Screenshots prove nothing. <em>Orders do.</em>"})

_INT = {
 "salla": ("سلة", "Salla", "إعلانات مشاهير لمتاجر سلة. <em>الطلبات تنزل في متجرك، مو في تقرير.</em>",
           "Influencer marketing for Salla stores. <em>Orders land in your store, not in a report.</em>"),
 "zid": ("زد", "Zid", "إعلانات مشاهير لمتاجر زد. <em>أول حملة مضمونة، أو الفرق يرجع لك.</em>",
         "Influencer marketing for Zid stores. <em>First campaign guaranteed, or the difference back.</em>"),
 "shopify": ("شوبيفاي", "Shopify", "إعلانات مشاهير لمتاجر شوبيفاي. <em>المشهور الصح لكل سوق تبيع فيه.</em>",
             "Influencer marketing for Shopify stores. <em>The right creator for every market you sell in.</em>"),
 "magento": ("ماجنتو", "Magento", "إعلانات مشاهير لمتاجر ماجنتو. <em>من آلاف المنتجات، نختار اللي يبيع.</em>",
             "Influencer marketing for Magento stores. <em>From thousands of products, we pick what sells.</em>"),
}
for pid, (a, e, h1a, h1e) in _INT.items():
    _set(pid, "ar", h1=h1a,
      lead=f"ربط مباشر مع متجرك على {a}، وكود لكل مشهور، وضمان على أول حملة. تدفع 3,750 ريال، ومبيعاتك المضمونة 3,750 ريال على الأقل. وإذا ما وصلت، الفرق يرجع لك كاش.",
      h2={f"متاجر {a} وإعلانات المشاهير": f"وين تروح ميزانية المشاهير <em>في متاجر {a}؟</em>",
          f"كيف يشتغل هاي مون مع {a}": f"مع هاي مون، <em>كل طلب في {a} له اسم</em>",
          f"لمين يناسب من متاجر {a}؟": f"متاجر {a} اللي <em>تكسب أكثر</em>",
          "ثلاث خطوات وتبدأ": "من رابط متجرك لأول طلب، <em>بثلاث خطوات</em>"})
    _set(pid, "en", h1=h1e,
      lead=f"A direct connection to your {e} store, a code per creator, and a guarantee on your first campaign. You pay $1,000 and your guaranteed sales are at least $1,000. If we miss it, the difference comes back in cash.",
      h2={f"{e} stores and influencer marketing": f"Where {e} stores' creator budgets <em>really go</em>",
          f"How HeyMoon works with {e}": f"With HeyMoon, <em>every {e} order has a name on it</em>",
          f"Which {e} stores it fits": f"The {e} stores that <em>win most</em>",
          "Three steps to start": "From your store link to first order, <em>in three steps</em>"})

# ------------------------------------------------------------------ countries
_set("countries", "ar", h1="مشاهير جمهورهم في سوقك، <em>مو في سوق غيرك</em>",
  h2={"سوق واحد ولا أكثر؟": "ابدأ بسوق، <em>وكبّر لما تشوف الأرقام</em>"})
_set("countries", "en", h1="Creators whose audience is in your market, <em>not someone else's</em>",
  h2={"One market or several?": "Start with one market. <em>Expand when the numbers say so.</em>"})
_CT = {
 "saudi": ("السعودية", "Saudi Arabia", "إعلانات المشاهير في السعودية، <em>بس هالمرة تبيع.</em>", "Influencer marketing in Saudi Arabia that <em>finally sells.</em>"),
 "uae": ("الإمارات", "the UAE", "إعلانات المشاهير في الإمارات، <em>بالعربي أو الإنجليزي، والمبيعات مضمونة.</em>", "Influencer marketing in the UAE, <em>Arabic or English, sales guaranteed.</em>"),
 "kuwait": ("الكويت", "Kuwait", "إعلانات المشاهير في الكويت، <em>بمشاهير جمهورهم كويتي فعلاً.</em>", "Influencer marketing in Kuwait, <em>with creators whose audience is really Kuwaiti.</em>"),
}
for pid, (a, e, h1a, h1e) in _CT.items():
    _set(pid, "ar", h1=h1a,
      h2={f"إعلانات المشاهير في {a}: وين المشكلة؟": f"ليش أغلب إعلانات المشاهير في {a} <em>ما تبيع</em>",
          f"كيف نشتغل في {a}": f"كيف نخليها <em>تبيع في {a}</em>",
          "مواسم تستاهل تخطط لها": "المواسم اللي <em>تصنع سنتك</em>"})
    _set(pid, "en", h1=h1e,
      h2={f"Influencer ads in {e}: where it goes wrong": f"Why most influencer ads in {e} <em>don't sell</em>",
          f"How we work in {e}": f"How we make it <em>sell in {e}</em>",
          "Seasons worth planning for": "The seasons that <em>make your year</em>"})

# ------------------------------------------------------------------ industries
_set("industries", "ar", h1="نعرف وش يبيع <em>في فئتك</em>")
_set("industries", "en", h1="We know what sells <em>in your category</em>")
_IN = {
 "fashion": ("إعلانات مشاهير للأزياء والعبايات. <em>القطعة تنلبس، والطلب ينحسب.</em>", "Influencer marketing for fashion and abayas. <em>The piece gets worn. The order gets counted.</em>"),
 "perfumes": ("إعلانات مشاهير للعطور والعود. <em>الريحة ما تنشم من الشاشة، بس تنباع.</em>", "Influencer marketing for perfume and oud. <em>You can't smell it on screen. You can sell it.</em>"),
 "beauty": ("إعلانات مشاهير للتجميل والعناية. <em>من روتين المشهور، لطلب في متجرك.</em>", "Influencer marketing for beauty and skincare. <em>From their routine to an order in your store.</em>"),
 "food": ("إعلانات مشاهير للأكل الصحي والوجبات. <em>عملاء جدد داخل مناطق توصيلك.</em>", "Influencer marketing for healthy food and meals. <em>New customers inside your delivery zones.</em>"),
}
for pid, (h1a, h1e) in _IN.items():
    _set(pid, "ar", h1=h1a,
      h2={"ليش المشاهير يبيعون في هذا القطاع": "المشاهير يبيعون هنا، <em>لو انختاروا صح</em>",
          "وش يقرأ الذكاء الاصطناعي في متجرك": "قبل أول منشور، <em>الذكاء الاصطناعي يقرأ متجرك</em>",
          "وش ينجح في هالفئة": "المحتوى اللي <em>يبيع في هالفئة</em>"})
    _set(pid, "en", h1=h1e,
      h2={"Why creators sell in this category": "Creators sell here, <em>when they're picked right</em>",
          "What the AI reads in your store": "Before the first post, <em>the AI reads your store</em>",
          "What works in this category": "Content that <em>sells in this category</em>"})

# ------------------------------------------------------------------ case studies, guides, compare
_set("case-studies", "ar", h1="أرقام حقيقية، <em>مرحلة بعد مرحلة</em>",
  h2={"وش يجمع بينهم؟": "الشي المشترك: <em>الميزانية لحقت النتائج</em>"})
_set("case-studies", "en", h1="Real numbers, <em>phase after phase</em>",
  h2={"What they have in common": "What they share: <em>budget followed results</em>"})
_set("guides", "ar", h1="قبل ما تدفع على مشهور، <em>احسبها</em>")
_set("guides", "en", h1="Before you pay a creator, <em>do the math</em>")
_set("guide-cost", "ar", lead="السعر مو السؤال. السؤال: كم لازم يبيع الإعلان عشان ما تخسر؟ هنا الحسبة كاملة، والأسئلة اللي تحميك قبل ما تحجز أي مشهور.")
_set("guide-cost", "en", lead="Price isn't the question. The question is how much the ad must sell so you don't lose money. Here's the full math, and the questions that protect you before you book any creator.")
_set("compare", "ar", h1="نفس الميزانية. <em>مين يضمن لك النتيجة؟</em>")
_set("compare", "en", h1="Same budget. <em>Who guarantees the result?</em>")

# industry leads: stakes, not a repeat of the headline
_set("fashion", "ar", lead="العباية على صورة منتج ما تبيع مثل نفس العباية على مشهورة تثق فيها متابعاتها. هاي مون يختار المشاهير اللي جمهورهم يشتري أزياء مثل أزيائك، ويضمن مبيعات أول حملة.")
_set("fashion", "en", lead="A piece on a product photo doesn't sell like the same piece on a creator people trust. HeyMoon picks creators whose audience buys fashion like yours, and guarantees your first campaign's sales.")
_set("perfumes", "ar", lead="شراء العطر أونلاين قرار ثقة. المشهور اللي يوصف الريحة بكلامه يقنع أكثر من أي صورة. نختار المشاهير اللي جمهورهم يشتري عطور مثل عطورك، ونضمن مبيعات أول حملة.")
_set("perfumes", "en", lead="Buying perfume online is a trust decision. A creator describing the scent in their own words convinces more than any photo. We pick creators whose audience buys scents like yours, and guarantee your first campaign's sales.")
_set("beauty", "ar", lead="التجميل من أكثر الفئات اللي تنشرى بتوصية. بس التوصية لازم تجي من الشخص الصح. نختار المشاهير اللي جمهورهم يشتري منتجات مثل منتجاتك، ونضمن مبيعات أول حملة.")
_set("beauty", "en", lead="Beauty is one of the categories people buy most on a recommendation, as long as it comes from the right person. We pick creators whose audience buys products like yours, and guarantee your first campaign's sales.")
_set("food", "ar", lead="في الوجبات، الطلب اللي ما تقدر توصله خسارة. نطابق المشاهير مع مناطق توصيلك، فكل طلب من الحملة طلب تقدر تسلّمه، ومبيعات أول حملة مضمونة.")
_set("food", "en", lead="In meal delivery, an order you can't deliver is a loss. We match creators to your delivery zones, so every campaign order is one you can fulfil, and your first campaign's sales are guaranteed.")
