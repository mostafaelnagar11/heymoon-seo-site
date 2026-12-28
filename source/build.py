#!/usr/bin/env python3
"""Static site generator for heymoon.ai (v2).
  dist/prod    clean absolute URLs for heymoon.ai (serve with clean URLs, no trailing slash)
  dist/preview relative .html links for the review artifact
"""
import json, os, re, shutil, html
import content as C
from content import PAGES, PHONE, PHONE_TEL, WA_NUMBER, WA_DISPLAY, LOGOS, CASES, CASE_MEDIA
from urllib.parse import quote

DOMAIN = "https://heymoon.ai"
BUILD_DATE = "2026-12-27"
BY_ID = {p["id"]: p for p in PAGES}
for p in PAGES:
    p["children"] = [c["id"] for c in PAGES if c["parent"] == p["id"] and c["kind"] in ("child", "article", "term", "case")]
LOGO_NAME = dict(LOGOS)
HERE = os.path.dirname(os.path.abspath(__file__))

def url(pid, lang):
    p = BY_ID[pid]
    if p["kind"] == "home":
        return "/" if lang == "ar" else "/en"
    pre = "/ar" if lang == "ar" else "/en"
    if p["kind"] in ("child", "article", "term", "case"):
        return f"{pre}/{BY_ID[p['parent']]['slug']}/{p['slug']}"
    return f"{pre}/{p['slug']}"

def file_for(u):
    return "index.html" if u == "/" else u.lstrip("/") + ".html"

class Ctx:
    def __init__(self, mode, pid, lang):
        self.mode, self.pid, self.lang = mode, pid, lang
        self.cur_file = file_for(url(pid, lang))
        self.toc = []
        self.n = 0
        self.has_calc = False
    def rel(self, path):
        if self.mode == "prod":
            return "/" + path
        return os.path.relpath(path, os.path.dirname(self.cur_file) or ".")
    def href(self, target_url, frag=""):
        if self.mode == "prod":
            return target_url + frag
        return self.rel(file_for(target_url)) + frag
    def link(self, pid, frag=""):
        return self.href(url(pid, self.lang), frag)
    def sid(self, h2):
        self.n += 1
        i = f"s{self.n}"
        if h2:
            self.toc.append((i, strip_tags(h2)))
        return i

AR, EN = "ar", "en"
T = {
 AR: dict(start="ابدأ", login="تسجيل الدخول", other="English", other_lang=EN, menu="القائمة", arrow="←",
   placeholder="yourstore.com", input_label="رابط متجرك أو اسم علامتك",
   terms_pre="بالمتابعة، فإنك توافق على ", terms="الشروط والأحكام",
   close_h="لا تخسر ريال ثاني على المشاهير. <em>احجز أول حملة مضمونة.</em>", close_p="شاركنا رابط متجرك، وخلال ثواني تشوف خطتك ورقم مبيعاتك المضمون. وإذا ما وصلناه، الفرق يرجع لك كاش. خلي مبيعاتك توصل القمر.",
   related="صفحات ذات صلة", faq_h="أسئلة شائعة", home="الرئيسية", tagline="خل مبيعاتك توصل القمر",
   ladder_h="أول حملة بـ 3,750 ريال.<br><em>ومبيعات مضمونة.</em>",
   ladder_sub="تدفع 3,750 ريال، وترجع لك مبيعات بـ 3,750 ريال على الأقل. وكل حملة بعدها يكبر الضمان: 2X ثم 3X. ومن الحملة الرابعة، ما فيه سقف.",
   ladder=[("الحملة الأولى", "3,750 ريال", "3,750 ريال", "1X", 33), ("الحملة الثانية", "7,500 ريال", "15,000 ريال", "2X", 66), ("الحملة الثالثة", "11,250 ريال", "33,750 ريال", "3X", 100)],
   ladder_moon=("الحملة الرابعة وما بعدها", "الميزانية", "أنت تحددها", "مبيعاتك", "توصل القمر", "نبنيها معك، ونحدد الهدف سوا."),
   ladder_total="شغّل أول ثلاث حملات: تدفع 22,500 ريال، ومبيعاتك المضمونة 52,500 ريال.",
   pay="تدفع", guaranteed="مبيعات مضمونة",
   ladder_note="إذا جابت أول حملة مبيعات أقل من 3,750 ريال، نرجع لك الفرق كاش. ومن الحملة الرابعة، نحدد الخطة والهدف معك.",
   inc_h="وش تشمل كل حملة؟", inc=["أجور المشاهير", "ميزانية الإعلانات", "اختيار المشاهير بالذكاء الاصطناعي", "كود خصم لكل مشهور", "ربط مباشر مع متجرك لحساب كل طلب", "إدارة الحملة من أولها لآخرها"],
   sells_h="تسويق المشاهير، بس صار <em>يبيع.</em>", sells_sub="ولا ريال يروح على مشهور ما يبيع.",
   sells=[("نختار اللي يبيع، مو اللي مشهور", "عدد المتابعين ما يدفع فواتيرك. الذكاء الاصطناعي يختار المشاهير اللي جمهورهم يشتري منتجات مثل منتجك."),
          ("كل طلب له اسم", "كود لكل مشهور وربط مباشر مع متجرك. تعرف مين باع، وكم باع، بالريال."),
          ("اللي ما يبيع، يطلع", "نكبّر المشاهير اللي يجيبون طلبات، ونوقف اللي ما يبيعون، أثناء الحملة نفسها.")],
   cmp_h="كبّر <em>مبيعاتك</em>، مو مشاهداتك.", cmp_them="الطريقة المعتادة", cmp_us="مع هاي مون",
   cmp=[("الاختيار", "تختار المشاهير بالتخمين وعدد المتابعين", "الذكاء الاصطناعي يختار المشاهير اللي يبيعون لمتجرك"),
        ("القياس", "تدفع على المنشور وتنتظر", "نقيس الحملة بالطلبات، مو بالمشاهدات"),
        ("التتبع", "ما تعرف مين جاب لك عميل", "كل مشهور له كود، وكل طلب ينحسب في متجرك"),
        ("الالتزام", "ما أحد يضمن لك ريال", "نضمن مبيعات أول حملة، أو الفرق يرجع لك كاش"),
        ("النمو", "كل حملة تبدأ من الصفر", "كل ما كبرت حملتك، كبر الضمان لضعفين ثم ثلاثة أضعاف"),
        ("الإدارة", "تدوّر وتفاوض وتتابع بنفسك", "ندير الحملة عنك من أولها لآخرها")],
   fit_h="هاي مون لك إذا:", fit=["عندك متجر إلكتروني (سلة، زد، شوبيفاي، ماجنتو أو متجر خاص)", "يزوره أكثر من 5,000 زائر في الشهر", "جاهز تبدأ بأول حملة قيمتها 3,750 ريال"],
   fit_note="ما فيه فئات مستبعدة، وما فيه شروط ثانية عليك.",
   logos_h="علامات تبيع مع هاي مون", cases_h="أرقام، <em>مو وعود</em>", read_case="اقرأ القصة", all_cases="كل قصص النجاح",
   toc_h="في هذه الصفحة", mid_h="لا تخسر ريال ثاني على المشاهير. شوف رقمك المضمون قبل ما تدفع.", mid_btn="احجز أول حملة مضمونة", call="اتصل",
   call_h="كلّمنا على واتساب", call_p="فريقنا يرد على أسئلتك عن أول حملة.", wa="واتساب", wa_cta="كلّمنا على واتساب", wa_msg="مرحبا هاي مون، أبغى أبدأ أول حملة مضمونة لمتجري.", wa_code="الكود",
   startcard_h="ابدأ برابط متجرك", startcard_p="أسرع طريق: شاركنا الرابط وتوصلك خطتك مسعّرة.",
   phase="المرحلة", target="هدف المبيعات", status="الحالة", asof="الأرقام كما وردت في قصة العميل، بتواريخها.",
   calc=dict(h="احسب عائدك ونقطة التعادل", sub="جرّب بأرقامك. الحساب يتم في متصفحك ولا ينحفظ.", spend="اللي دفعته على الحملة", sales="المبيعات اللي جابتها", margin="هامش ربحك %", roas="العائد (ROAS)", be="عائد التعادل المطلوب", profit="الربح بعد تكلفة البضاعة", cur="ريال", note="الربح = المبيعات × الهامش − الإنفاق. تقدير مبسط."),
   sticky="احجز أول حملة مضمونة", skip="تخطّ إلى المحتوى",
   foot_cols=[("المنتج", ["how", "pricing", "faq"]), ("قصص النجاح", ["case-studies", "dkny", "maison-safqa", "rightbite"]),
              ("الحلول", ["industries", "fashion", "perfumes", "beauty", "food", "countries", "saudi", "uae", "kuwait"]),
              ("التكاملات", ["integrations", "salla", "zid", "shopify", "magento"]), ("المصادر", ["guides", "compare", "glossary"]),
              ("الشركة", ["about", "contact", "privacy", "terms"])],
 ),
 EN: dict(start="Start", login="Login", other="العربية", other_lang=AR, menu="Menu", arrow="→",
   placeholder="yourstore.com", input_label="Your store link or brand name",
   terms_pre="By continuing, you agree to the ", terms="Terms and Conditions",
   close_h="Stop losing money on creators. <em>Book your guaranteed first campaign.</em>", close_p="Paste your store link and see your plan and guaranteed sales in seconds. If we miss it, the difference comes back in cash. Take your sales to the moon.",
   related="Related pages", faq_h="Frequently asked questions", home="Home", tagline="Take your sales to the moon.",
   ladder_h="First campaign $1,000.<br><em>Sales guaranteed.</em>",
   ladder_sub="Pay $1,000, get at least $1,000 back in sales. Every campaign after that, the guarantee grows: 2X, then 3X. From the fourth, there's no ceiling.",
   ladder=[("First campaign", "$1,000", "$1,000", "1X", 33), ("Second campaign", "$2,000", "$4,000", "2X", 66), ("Third campaign", "$3,000", "$9,000", "3X", 100)],
   ladder_moon=("Fourth and beyond", "Budget", "You choose", "Your sales", "To the moon", "Built with you, with a target set together."),
   ladder_total="Run the first three: you pay $6,000, with $14,000 in guaranteed sales.",
   pay="You pay", guaranteed="Guaranteed sales",
   ladder_note="If your first campaign brings less than $1,000 in sales, we refund the difference in cash. From the fourth campaign, we set the plan and target with you.",
   inc_h="What every campaign includes", inc=["Creator fees", "Ad budget", "AI creator selection", "A discount code per creator", "Direct store connection to count every order", "End-to-end campaign management"],
   sells_h="Influencer marketing that actually <em>sells.</em>", sells_sub="Not one dollar goes to a creator who doesn't sell.",
   sells=[("We pick who sells, not who's famous", "Followers don't pay your bills. The AI picks creators whose audience buys products like yours."),
          ("Every order has a name on it", "A code per creator and a direct store connection. You see who sold, and how much, in dollars."),
          ("Whoever doesn't sell is out", "We scale the creators bringing orders and cut the ones who aren't, mid-campaign.")],
   cmp_h="Grow your <em>sales</em>, not your views.", cmp_them="The usual way", cmp_us="With HeyMoon",
   cmp=[("Selection", "Pick creators by gut feel and follower count", "AI picks the creators who actually sell for your store"),
        ("Measurement", "Pay for a post and hope", "Campaigns measured by orders, not views"),
        ("Tracking", "No idea which creator brought a customer", "Every creator has a code, every order is counted in your store"),
        ("Commitment", "Nobody guarantees you a dollar", "First campaign sales guaranteed, or the difference back in cash"),
        ("Growth", "Every campaign starts from zero", "The bigger your campaign, the bigger the guarantee: 2X, then 3X"),
        ("Management", "Find, negotiate and chase creators yourself", "We run the campaign for you, start to finish")],
   fit_h="HeyMoon is for you if you:", fit=["Have an online store (Salla, Zid, Shopify, Magento or custom)", "Get more than 5,000 visitors a month", "Are ready to start with a first campaign of $1,000"],
   fit_note="No categories are excluded, and there are no other conditions on you.",
   logos_h="Brands selling with HeyMoon", cases_h="Numbers, <em>not promises</em>", read_case="Read the story", all_cases="All case studies",
   toc_h="On this page", mid_h="Stop losing money on creators. See your guaranteed number before you pay.", mid_btn="Book your guaranteed first campaign", call="Call",
   call_h="Message us on WhatsApp", call_p="Our team answers your questions about the first campaign.", wa="WhatsApp", wa_cta="Message us on WhatsApp", wa_msg="Hi HeyMoon, I'd like to start my first guaranteed campaign for my store.", wa_code="Code",
   startcard_h="Start with your store link", startcard_p="The fastest way: paste the link and get your plan, priced.",
   phase="Phase", target="Revenue target", status="Status", asof="Figures as reported in the client story, with their dates.",
   calc=dict(h="Work out your ROAS and break-even", sub="Try your own numbers. It runs in your browser and nothing is saved.", spend="What you spent on the campaign", sales="Sales it brought", margin="Your profit margin %", roas="ROAS", be="Break-even ROAS needed", profit="Profit after product cost", cur="$", note="Profit = sales × margin − spend. A simplified estimate."),
   sticky="Start my guaranteed campaign", skip="Skip to content",
   foot_cols=[("Product", ["how", "pricing", "faq"]), ("Case studies", ["case-studies", "dkny", "maison-safqa", "rightbite"]),
              ("Solutions", ["industries", "fashion", "perfumes", "beauty", "food", "countries", "saudi", "uae", "kuwait"]),
              ("Integrations", ["integrations", "salla", "zid", "shopify", "magento"]), ("Resources", ["guides", "compare", "glossary"]),
              ("Company", ["about", "contact", "privacy", "terms"])],
 ),
}
NAV = ["how", "pricing", "case-studies", "integrations", "industries", "guides"]

def strip_tags(s): return re.sub(r"<[^>]+>", "", s or "")
def esc(s): return html.escape(s, quote=True)

LOGO_SVG = ""  # replaced by the official HeyMoon.AI files from the design system (brand/)

def logo(c, dark=False):
    # Official HeyMoon.AI files from the design system. Header: animated loop (black). Footer: static white.
    home = c.link("home")
    if c.lang == AR:
        f, w, h = ("heymoon-arabic-white.svg", 121, 30) if dark else ("heymoon-arabic-loop-black.svg", 121, 30)
        return f'<a class="logo" href="{home}"><img src="{c.rel("assets/brand/" + f)}" width="{w}" height="{h}" alt="هاي مون"></a>'
    f, w, h = ("heymoon-lockup-white-static.svg", 169, 24) if dark else ("heymoon-lockup-loop-black.svg", 169, 24)
    return f'<a class="logo" href="{home}"><img src="{c.rel("assets/brand/" + f)}" width="{w}" height="{h}" alt="HeyMoon.AI"></a>'

def header(c):
    t = T[c.lang]
    twin = c.href(url(c.pid, t["other_lang"]))
    cur = lambda n: ' aria-current="page"' if (n == c.pid or BY_ID[c.pid]["parent"] == n) else ""
    items = "".join(f'<a href="{c.link(n)}"{cur(n)}>{esc(BY_ID[n][c.lang]["nav"])}</a>' for n in NAV)
    return f'''<header class="top"><div class="bar">{logo(c)}
<nav class="main" aria-label="{'الرئيسية' if c.lang==AR else 'Main'}">{items}</nav>
<div class="acts"><a class="lang" href="{twin}" hreflang="{t['other_lang']}" lang="{t['other_lang']}">{t['other']}</a><a class="login" href="/dashboard/sign-in" rel="nofollow">{t['login']}</a><a class="btn sm" href="#start">{t['start']}</a>
<details class="mnav"><summary aria-label="{t['menu']}"><span></span><span></span></summary><div class="mpanel">{items}<a href="{c.link('faq')}">{esc(BY_ID['faq'][c.lang]['nav'])}</a><a href="{twin}" hreflang="{t['other_lang']}" lang="{t['other_lang']}">{t['other']}</a><a href="/dashboard/sign-in" rel="nofollow">{t['login']}</a></div></details></div></div></header>'''

HERE_ = os.path.dirname(os.path.abspath(__file__))
def _read(fn): return open(os.path.join(HERE_, fn), encoding="utf-8").read()
# The chat box is the one from the current HeyMoon landing (heymoon-landing, src/site/shell/Field.tsx), as it is.
CB_COPY = json.loads(_read("chatbox.json"))
CB_JS = _read("chatbox.js")
CB_SAMPLE_JS = _read("chatbox-sample.js")
_G = "M128,24h0A104,104,0,1,0,232,128,104.12,104.12,0,0,0,128,24Zm88,104a87.61,87.61,0,0,1-3.33,24H174.16a157.44,157.44,0,0,0,0-48h38.51A87.61,87.61,0,0,1,216,128ZM102,168H154a115.11,115.11,0,0,1-26,45A115.27,115.27,0,0,1,102,168Zm-3.9-16a140.84,140.84,0,0,1,0-48h59.88a140.84,140.84,0,0,1,0,48ZM40,128a87.61,87.61,0,0,1,3.33-24H81.84a157.44,157.44,0,0,0,0,48H43.33A87.61,87.61,0,0,1,40,128ZM154,88H102a115.11,115.11,0,0,1,26-45A115.27,115.27,0,0,1,154,88Zm52.33,0H170.71a135.28,135.28,0,0,0-22.3-45.6A88.29,88.29,0,0,1,206.37,88ZM107.59,42.4A135.28,135.28,0,0,0,85.29,88H49.63A88.29,88.29,0,0,1,107.59,42.4ZM49.63,168H85.29a135.28,135.28,0,0,0,22.3,45.6A88.29,88.29,0,0,1,49.63,168Zm98.78,45.6a135.28,135.28,0,0,0,22.3-45.6h35.66A88.29,88.29,0,0,1,148.41,213.6Z"
_S = "M197.58,129.06,146,110l-19-51.62a15.92,15.92,0,0,0-29.88,0L78,110l-51.62,19a15.92,15.92,0,0,0,0,29.88L78,178l19,51.62a15.92,15.92,0,0,0,29.88,0L146,178l51.62-19a15.92,15.92,0,0,0,0-29.88ZM137,164.22a8,8,0,0,0-4.74,4.74L112,223.85,91.78,169A8,8,0,0,0,87,164.22L32.15,144,87,123.78A8,8,0,0,0,91.78,119L112,64.15,132.22,119a8,8,0,0,0,4.74,4.74L191.85,144ZM144,40a8,8,0,0,1,8-8h16V16a8,8,0,0,1,16,0V32h16a8,8,0,0,1,0,16H184V64a8,8,0,0,1-16,0V48H152A8,8,0,0,1,144,40ZM248,88a8,8,0,0,1-8,8h-8v8a8,8,0,0,1-16,0V96h-8a8,8,0,0,1,0-16h8V72a8,8,0,0,1,16,0v8h8A8,8,0,0,1,248,88Z"
_U = "M208.49,120.49a12,12,0,0,1-17,0L140,69V216a12,12,0,0,1-24,0V69L64.49,120.49a12,12,0,0,1-17-17l72-72a12,12,0,0,1,17,0l72,72A12,12,0,0,1,208.49,120.49Z"

def chatbar(c, idx, compact=False):
    t, k = T[c.lang], CB_COPY[c.lang]
    fid = f"store-{idx}"
    prev = c.mode == "preview"
    data = {x: k[x] for x in ("hints", "invalid", "soon")}
    sample = ""
    if prev:
        data["sample"] = k["sample"]
        sample = f'''<template><div class="cb-sample" role="status"><p class="cb-who"><b dir="ltr"><i></i><span data-a></span></b><span class="cb-tag" data-w></span></p><p class="cb-q" dir="auto" data-q></p><p class="cb-r" data-r></p><p class="cb-note">{k["note"]}</p></div></template>'''
    chips = "".join(f'<li><button type="button">{x}</button></li>' for x in k["chips"])
    ico = lambda m, size, d: f'<svg data-m="{m}" data-on="{str(m == "store").lower()}" width="{size}" height="{size}" viewBox="0 0 256 256" fill="currentColor"><path d="{d}"/></svg>'
    return f'''<form class="chat{' compact' if compact else ''}" action="{'#' if prev else '/'}" method="get" novalidate data-hm-chat-start data-position="{'closing' if idx == 9 else 'hero'}" data-message="false" data-invalid="false" data-copy="{esc(json.dumps(data, ensure_ascii=False))}">
<div class="cb"><span class="cb-ic" aria-hidden="true">{ico("store", 19, _G)}<span data-m="handle" data-on="false">@</span>{ico("words", 19, _S)}</span>
<label class="sr" for="{fid}">{k['label']}</label>
<textarea id="{fid}" name="store" rows="2" placeholder=" " dir="{'rtl' if c.lang == AR else 'ltr'}" inputmode="text" autocomplete="off" autocapitalize="none" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-describedby="{fid}-msg"></textarea><p class="cb-hint" aria-hidden="true"><span data-hint>{k['hints'][0]}</span><span class="cb-caret"></span></p>
<button class="cb-send" type="submit" aria-label="{k['cta']}" disabled><svg width="18" height="18" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="{_U}"/></svg></button></div>
<div class="cb-under"><p class="cb-msg" id="{fid}-msg" role="alert"></p><div class="cb-try"><p>{k["try"]}</p><ul>{chips}</ul></div></div>
<p class="fine">{t['terms_pre']}<a href="{c.link('terms')}">{t['terms']}</a>.</p>{sample}</form>'''

MOON = '<span class="moon" aria-hidden="true"></span>'
def sky(c):
    A = c.lang == AR
    cards = (["سلة", "زد", "شوبيفاي", "ماجنتو"] if A else ["Salla", "Zid", "Shopify", "Magento"])
    lab, code = ("طلب جديد", "كود مشهور") if A else ("New order", "Creator code")
    items = "".join(f'<li style="--i:{k}"><b>{lab}</b><span>{code} · {p}</span></li>' for k, p in enumerate(cards))
    return f'<div class="sky" aria-hidden="true">{MOON}<ul class="orders">{items}</ul></div>'

def crumbs(c):
    trail, cur = [], BY_ID[c.pid]
    while cur:
        trail.append(cur["id"]); cur = BY_ID.get(cur["parent"]) if cur["parent"] else None
    trail.reverse()
    out = []
    for i, pid in enumerate(trail):
        name = T[c.lang]["home"] if pid == "home" else BY_ID[pid][c.lang]["nav"]
        out.append(f'<li aria-current="page">{esc(name)}</li>' if i == len(trail) - 1 else f'<li><a href="{c.link(pid)}">{esc(name)}</a></li>')
    return f'<nav class="crumbs" aria-label="breadcrumb"><ol>{"".join(out)}</ol></nav>', trail

def card_link(c, pid):
    d = BY_ID[pid][c.lang]
    blurb = strip_tags(d.get("lead") or d["desc"])
    if len(blurb) > 150:
        cut = blurb.rfind(" ", 0, 145); blurb = blurb[:cut].rstrip("،,.") + "..."
    return f'<a class="card link" href="{c.link(pid)}"><h3>{esc(d["nav"])}</h3><p>{esc(blurb)}</p><span class="arrow" aria-hidden="true">{T[c.lang]["arrow"]}</span></a>'

def head2(c, h2, sub=None, center=False):
    i = c.sid(h2)
    s = f'<p class="sub">{sub}</p>' if sub else ""
    return i, f'<div class="sechead{" center" if center else ""}"><h2 id="{i}">{h2}</h2>{s}</div>'

LOGO_DIMS = json.load(open(os.path.join(HERE, "logos", "dims.json")))
def logo_img(c, lid, cls="lg"):
    w, h = LOGO_DIMS[lid]
    return f'<img class="{cls} lg-{lid}" src="{c.rel("assets/logos/" + lid + ".webp")}" width="{w}" height="{h}" alt="{esc(LOGO_NAME[lid])}" loading="lazy" decoding="async">'

# ---------------------------------------------------------------- blocks
def b_logos(c, d):
    ids = d.get("ids") or [x for x, _ in LOGOS]
    h = d.get("h") or T[c.lang]["logos_h"]
    items = "".join(f'<li>{logo_img(c, x)}</li>' for x in ids)
    return f'<section class="logos wrap" aria-label="{esc(h)}"><p class="lbl">{h}</p><ul>{items}</ul></section>'

def b_cases(c, d):
    t = T[c.lang]
    ids = d.get("ids") or list(CASES)
    if not ids:
        return ""
    cards = []
    for cid in ids:
        k = CASES[cid]; L = k[c.lang]
        full = d.get("full") or (d.get("feature") and cid == ids[0])
        stats = "".join(f'<div><dt>{lab}</dt><dd dir="auto">{num}</dd></div>' for num, lab in (L["stats"] if full else L["stats"][:2]))
        thumb = ""
        if d.get("full") and cid in CASE_MEDIA:
            vv = CASE_MEDIA[cid]["videos"][0]["id"]
            thumb = f'<div class="cthumb"><img src="{c.rel("assets/video/" + vv + ".webp")}" alt="" loading="lazy" decoding="async" width="480" height="854"><span aria-hidden="true">▶</span></div>'
        cards.append(f'''<a class="ccard{' hasthumb' if thumb else ''}" href="{c.link(cid)}">{thumb}<div class="ctop">{logo_img(c, k["logo"], "clogo")}<span class="ctag">{L['region']} · {L['tag']}</span></div>
<h3>{L['headline']}</h3><dl class="cstats">{stats}</dl><span class="more">{t['read_case']} {t['arrow']}</span></a>''')
    h = d.get("h2") or t["cases_h"]
    i, hd = head2(c, h)
    grid = ("grid3 feat" if d.get("feature") else "grid3") if len(ids) >= 3 else ("grid2" if len(ids) == 2 else "grid1")
    allc = "" if c.pid == "case-studies" else f'<p class="more-row"><a class="tlink dark" href="{c.link("case-studies")}">{t["all_cases"]} {t["arrow"]}</a></p>'
    note = f'<p class="note">{d["note"]}</p>' if d.get("note") else ""
    return f'<section class="wrap sec">{hd}<div class="{grid} cases">{"".join(cards)}</div>{note}{allc}</section>'

def b_spotlight(c, d):
    cid = d["id"]; k = CASES[cid]; L = k[c.lang]; t = T[c.lang]; A = c.lang == AR
    v = CASE_MEDIA[cid]["videos"][0]
    stats = "".join(f'<div><dd dir="auto">{num}</dd><dt>{lab}</dt></div>' for num, lab in L["stats"])
    kick = "قصة مختارة" if A else "Featured story"
    h = L["headline"]
    return (f'<section class="band night spot"><div class="wrap sec"><div class="spot-in"><div class="spot-v">{vcard(c, v)}</div>'
            f'<div class="spot-t"><p class="kicker">{kick}</p>{logo_img(c, k["logo"], "slogo")}<h2 id="{c.sid(h)}">{h}</h2>'
            f'<p class="ctag">{L["region"]} · {L["tag"]}</p><dl class="sstats">{stats}</dl>'
            f'<a class="btn" href="{c.link(cid)}">{t["read_case"]} {t["arrow"]}</a></div></div></div></section>')

def b_ladder(c, d):
    t = T[c.lang]
    i, hd = head2(c, d.get("h2") or t["ladder_h"], t["ladder_sub"], center=True)
    cards = "".join(f'''<li class="tierc{' top' if k == 2 else ''}" style="--k:{k}"><div class="tc-in"><div class="tc-h"><span>{a}</span><b dir="ltr">{x}</b></div>
<p class="tc-l">{t['pay']}</p><p class="tc-v">{pay}</p><p class="tc-l">{t['guaranteed']}</p><p class="tc-g">{g}</p></div><span class="meter" aria-hidden="true"><i style="width:{w}%"></i></span></li>'''
        for k, (a, pay, g, x, w) in enumerate(t["ladder"]))
    a, bl, bv, sl, sv, n = t["ladder_moon"]
    stars = "".join(f'<i style="inset-inline-start:{x}%;top:{y}%;opacity:{o}"></i>' for x, y, o in [(8, 42, .7), (22, 18, .5), (33, 66, .9), (45, 30, .6), (54, 74, .8), (14, 80, .4), (59, 14, .5)])
    cards += f'''<li class="tierc tsky" style="--k:3"><span class="tstars" aria-hidden="true">{stars}</span><svg class="tcres" viewBox="0 0 120 120" aria-hidden="true"><defs><radialGradient id="tmg" cx="40%" cy="38%"><stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#e9e4ff"/><stop offset="1" stop-color="#c9bdf7"/></radialGradient><mask id="tmm"><rect width="120" height="120" fill="#fff"/><circle cx="82" cy="44" r="40" fill="#000"/></mask></defs><circle cx="60" cy="60" r="44" fill="url(#tmg)" mask="url(#tmm)"/></svg><div class="tc-in"><div class="tc-h"><span>{a}</span><b dir="ltr">∞X</b></div>
<p class="tc-l">{bl}</p><p class="tc-v">{bv}</p><p class="tc-l">{sl}</p><p class="tc-g">{sv}</p></div><span class="meter" aria-hidden="true"><i style="width:100%"></i></span><p class="tc-n">{n}</p></li>'''
    inc = "".join(f"<li>{x}</li>" for x in t["inc"])
    return f'''<section class="ladderwrap"><div class="wrap sec">{hd}<ol class="ladder">{cards}</ol>
<p class="total">{t['ladder_total']}</p><p class="note center">{t['ladder_note']}</p>
<div class="inc"><p class="lbl">{t['inc_h']}</p><ul class="checks two">{inc}</ul></div></div></section>'''

def b_sells(c, d):
    t = T[c.lang]
    i, hd = head2(c, t["sells_h"], t["sells_sub"], center=True)
    items = "".join(f'<li><span class="num" dir="ltr">{k+1:02d}</span><div><h3>{a}</h3><p>{b}</p></div></li>' for k, (a, b) in enumerate(t["sells"]))
    return f'<section class="band white"><div class="wrap sec">{hd}<ol class="sells">{items}</ol></div></section>'

def b_compare6(c, d):
    t = T[c.lang]
    i, hd = head2(c, t["cmp_h"], center=True)
    rows = "".join(f'<li><span class="clabel">{a}</span><s class="them">{b}</s><span class="us">{u}</span></li>' for a, b, u in t["cmp"])
    return f'''<section class="band night cmpband"><div class="wrap sec">{hd}<div class="cmp"><div class="cmp-head"><span></span><span>{t['cmp_them']}</span><span>{t['cmp_us']}</span></div><ul>{rows}</ul></div></div></section>'''

def b_fit(c, d):
    t = T[c.lang]
    i = c.sid(None)
    items = "".join(f"<li>{x}</li>" for x in t["fit"])
    return f'<section class="band white"><div class="wrap sec"><div class="fitbox"><h2 id="{i}">{t["fit_h"]}</h2><ul class="checks">{items}</ul><p class="note">{t["fit_note"]}</p></div></div></section>'

def b_prose(c, d):
    i, hd = head2(c, d["h2"], d.get("sub"))
    plain, subs = [], []
    for x in d["p"]:
        (subs if isinstance(x, tuple) else plain).append(x)
    body = "".join(f"<p>{x}</p>" for x in plain)
    if subs:
        body += '<div class="subs">' + "".join(f'<div class="subi"><h3>{a}</h3><p>{b}</p></div>' for a, b in subs) + "</div>"
    return f'<section class="wrap sec prose">{hd}{body}</section>'

def b_tiles(c, d):
    i, hd = head2(c, d["h2"], d.get("sub"))
    items = "".join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in d["items"])
    return f'<section class="wrap sec">{hd}<ul class="tiles">{items}</ul></section>'

def b_stats(c, d):
    i, hd = head2(c, d["h2"])
    items = "".join(f'<div><dd dir="auto">{n}</dd><dt>{l}</dt></div>' for n, l in d["items"])
    return f'<section class="wrap sec">{hd}<dl class="stats">{items}</dl></section>'

def b_casemeta(c, d):
    k = CASES[d["id"]]; L = k[c.lang]
    facts = "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in d["facts"])
    stats = "".join(f'<div><dd dir="auto">{n}</dd><dt>{l}</dt></div>' for n, l in L["stats"])
    return f'''<section class="wrap sec casemeta"><div class="cm-logo">{logo_img(c, k["logo"], "cmlogo")}</div><dl class="cm-facts">{facts}</dl>
<dl class="stats">{stats}</dl><p class="note">{T[c.lang]['asof']}</p></section>'''

def b_phases(c, d):
    t = T[c.lang]
    i, hd = head2(c, d["h2"])
    rows = "".join(f'<tr><th scope="row">{a}</th><td dir="auto">{b}</td><td>{s}</td></tr>' for a, b, s in d["rows"])
    return f'<section class="wrap sec">{hd}<div class="tbl"><table class="phases"><thead><tr><th scope="col">{t["phase"]}</th><th scope="col">{t["target"]}</th><th scope="col">{t["status"]}</th></tr></thead><tbody>{rows}</tbody></table></div></section>'

def b_calc(c, d):
    t = T[c.lang]["calc"]
    c.has_calc = True
    i, hd = head2(c, t["h"], t["sub"])
    cur = t["cur"]
    return f'''<section class="wrap sec">{hd}<div class="calc" data-calc data-cur="{cur}" data-lang="{c.lang}">
<div class="cin"><label for="c-spend">{t['spend']}</label><input id="c-spend" type="number" inputmode="decimal" min="0" value="{3750 if c.lang==AR else 1000}">
<label for="c-sales">{t['sales']}</label><input id="c-sales" type="number" inputmode="decimal" min="0" value="{11250 if c.lang==AR else 3000}">
<label for="c-margin">{t['margin']}</label><input id="c-margin" type="number" inputmode="decimal" min="1" max="100" value="40"></div>
<dl class="cout"><div><dt>{t['roas']}</dt><dd data-o="roas" dir="ltr">3.0X</dd></div><div><dt>{t['be']}</dt><dd data-o="be" dir="ltr">2.5X</dd></div><div><dt>{t['profit']}</dt><dd data-o="profit" dir="ltr">{'750 ' + cur if c.lang==AR else '$200'}</dd></div></dl>
<p class="note">{t['note']}</p></div></section>'''

def b_toc(c, d):
    return "<!--TOC-->"

def b_faq(c, d, h2=None):
    i, hd = head2(c, h2 or T[c.lang]["faq_h"])
    items = "".join(f'<details class="qa"><summary><h3>{q}</h3></summary><p>{a}</p></details>'
                    for (qa, aa, qe, ae) in d["items"] for (q, a) in [((qa, aa) if c.lang == AR else (qe, ae))])
    return f'<section class="wrap sec">{hd}<div class="faq">{items}</div></section>'

def b_children(c, d):
    i, hd = head2(c, d["h2"])
    kids = BY_ID[c.pid]["children"]
    g = "grid4" if len(kids) == 4 else "grid3"
    return f'<section class="wrap sec">{hd}<div class="{g}">{"".join(card_link(c, x) for x in kids)}</div></section>'

def b_table(c, d):
    i, hd = head2(c, d["h2"])
    head = "".join(f'<th scope="col">{x}</th>' for x in d["cols"])
    rows = "".join(f'<tr><th scope="row">{r[0]}</th><td>{r[1]}</td><td>{r[2]}</td></tr>' for r in d["rows"])
    return f'<section class="wrap sec">{hd}<div class="tbl"><table class="vs"><thead><tr><td></td>{head}</tr></thead><tbody>{rows}</tbody></table></div></section>'

def b_steps(c, d):
    i, hd = head2(c, d["h2"], d.get("sub"))
    items = "".join(f'<li><span class="num" dir="ltr">{k+1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for k, (a, b) in enumerate(d["items"]))
    return f'<section class="wrap sec">{hd}<ol class="steps">{items}</ol></section>'

def b_agents(c, d):
    i, hd = head2(c, d["h2"], d.get("sub"))
    items = "".join(f'<li><span class="agent">{a}</span><span>{b}</span></li>' for a, b in d["items"])
    return f'<section class="wrap sec">{hd}<ul class="agents">{items}</ul></section>'

def b_list(c, d):
    i, hd = head2(c, d["h2"])
    return f'<section class="wrap sec">{hd}<ul class="checks">{"".join(f"<li>{x}</li>" for x in d["items"])}</ul></section>'

def b_definition(c, d):
    return f'<section class="wrap sec"><div class="defn"><dfn>{d["term"]}</dfn><p>{d["def"]}</p></div></section>'

def b_blocked(c, d):
    return f'<section class="wrap sec"><div class="blocked" role="note"><strong>BLOCKED</strong><p>{d["text"]}</p></div></section>'

WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.1l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.3-.4.8-1.4.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>'

def wa_href(c):
    return "https://wa.me/%s?text=%s" % (WA_NUMBER, quote(T[c.lang]["wa_msg"]))

def wa_attrs(c):
    t = T[c.lang]
    return 'href="%s" target="_blank" rel="noopener" data-wa data-msg="%s" data-label="%s"' % (wa_href(c), esc(t["wa_msg"]), esc(t["wa_code"]))

def b_contact(c, d):
    t = T[c.lang]
    return f'''<section class="wrap sec"><div class="grid2"><div class="card"><h2>{t['call_h']}</h2><p>{t['call_p']}</p><a class="btn wa" {wa_attrs(c)}>{WA_ICON}{t['wa_cta']}</a><p class="wanum" dir="ltr">{WA_DISPLAY}</p></div>
<div class="card"><h2>{t['startcard_h']}</h2><p>{t['startcard_p']}</p><a class="btn" href="#start">{t['start']}</a></div></div></section>'''

STORY = {
 AR: dict(h="من رابط متجرك، <em>لين توصل المبيعات للقمر</em>", sub="هذا اللي يصير بعد ما تشاركنا الرابط. أنت توافق مرة وحدة بس.",
   steps=[("تشاركنا رابط متجرك", "هاي مون يقرأ منتجاتك وأسعارك وأسلوب متجرك والأسواق اللي توصل لها، في حدود 15 ثانية."),
          ("الوكلاء يقرؤون ويختارون", "MoonShot يقرأ متجرك، MoonMatch يختار مشاهير جمهورهم يشتري، MoonSearch يفحصهم، وMoonScore يتأكد إن الضمان ممكن."),
          ("الخطة توصلك مسعّرة", "الأسواق والمشاهير والبريف ورقم المبيعات المضمون. تشوف كل شي قبل ما تدفع ريال."),
          ("الطلبات تطلع للقمر", "كل طلب بكود مشهور ينحسب من متجرك. لما توصل الحملة 80% من هدفها، نجهّز الحملة اللي بعدها.")],
   s1=("رابط متجرك", "يقرأ متجرك..."), s2=[("MoonShot AI", "قرأ 60 صفحة منتج"), ("MoonMatch AI", "طابق جمهورك"), ("MoonSearch AI", "فحص المشاهير"), ("MoonScore AI", "الضمان ممكن")],
   s3=dict(t="خطتك جاهزة", rows=[("الأسواق", "السعودية · الإمارات"), ("المشاهير", "يختارهم الذكاء الاصطناعي"), ("تدفع", "3,750 ريال"), ("مبيعات مضمونة", "3,750 ريال")], btn="ابدأ الحملة"),
   s4=dict(t="مبيعات الحملة", goal="الهدف 3,750 ريال", pct="80% من الهدف", next="نجهّز حملتك الثانية", order="طلب جديد", code="كود مشهور", ex="مثال توضيحي")),
 EN: dict(h="From your store link <em>to sales on the moon</em>", sub="Here's what happens after you paste the link. You approve once.",
   steps=[("You paste your store link", "HeyMoon reads your products, prices, voice and the markets you ship to, in about 15 seconds."),
          ("The agents read and pick", "MoonShot reads your store, MoonMatch picks creators whose audience buys, MoonSearch vets them, MoonScore checks the guarantee works."),
          ("The plan arrives, priced", "Markets, creators, the brief and the guaranteed sales figure. You see everything before you pay a dollar."),
          ("Orders rise to the moon", "Every order with a creator code is counted from your store. At 80% of target, we line up your next campaign.")],
   s1=("Your store link", "Reading your store..."), s2=[("MoonShot AI", "Read 60 product pages"), ("MoonMatch AI", "Matched your audience"), ("MoonSearch AI", "Vetted the creators"), ("MoonScore AI", "Guarantee is possible")],
   s3=dict(t="Your plan is ready", rows=[("Markets", "Saudi Arabia · UAE"), ("Creators", "Picked by AI"), ("You pay", "$1,000"), ("Guaranteed sales", "$1,000")], btn="Start campaign"),
   s4=dict(t="Campaign sales", goal="Target $1,000", pct="80% of target", next="Lining up your second campaign", order="New order", code="Creator code", ex="Illustration")),
}

def story_screens(c):
    S = STORY[c.lang]
    s1 = '<div class="scr s1"><p class="sl">%s</p><div class="sfield" dir="ltr">yourstore.com<i></i></div><p class="sread"><span></span>%s</p></div>' % S["s1"]
    s2 = '<div class="scr s2"><ul>' + "".join('<li style="--j:%d"><span class="agent">%s</span><b>%s</b><em class="ok">✓</em></li>' % (k, a, b) for k, (a, b) in enumerate(S["s2"])) + '</ul></div>'
    p = S["s3"]
    s3 = '<div class="scr s3"><p class="st">%s</p><dl>' % p["t"] + "".join('<div><dt>%s</dt><dd>%s</dd></div>' % (a, b) for a, b in p["rows"]) + '</dl><span class="sbtn">%s</span></div>' % p["btn"]
    q = S["s4"]
    orders = "".join('<li style="--j:%d"><b>%s</b><span>%s</span></li>' % (k, q["order"], q["code"]) for k in range(3))
    s4 = ('<div class="scr s4"><p class="st">%s</p><div class="prog"><span class="pm"></span><i></i></div>'
          '<p class="pg"><b>%s</b><span>%s</span></p><p class="nx">%s</p><ul class="ol">%s</ul><p class="ex">%s</p></div>') % (q["t"], q["pct"], q["goal"], q["next"], orders, q["ex"])
    return [s1, s2, s3, s4]

def b_story(c, d):
    S = STORY[c.lang]
    i, hd = head2(c, S["h"], S["sub"])
    scr = story_screens(c)
    steps = "".join('<li class="st-step" data-n="%d"><span class="num" dir="ltr">%02d</span><h3>%s</h3><p>%s</p><div class="mini" aria-hidden="true"><div class="phone sm">%s</div></div></li>' % (k, k + 1, a, b, scr[k]) for k, (a, b) in enumerate(S["steps"]))
    phone = '<div class="phone" data-active="0" aria-hidden="true"><div class="notch"></div>' + "".join('<div class="pscr" data-n="%d">%s</div>' % (k, x) for k, x in enumerate(scr)) + '</div>'
    return '<section class="band paper story-band"><div class="wrap sec">%s<div class="story"><div class="pin">%s</div><ol class="st-steps">%s</ol></div></div></section>' % (hd, phone, steps)

def b_bignums(c, d):
    A = c.lang == AR
    items = [("1X → 3X", "ضمان يكبر مع كل حملة" if A else "a guarantee that grows every campaign"),
             ("$60K", "مرحلة Rightbite الحالية، بعد ما بدأت بـ 1,000 دولار" if A else "Rightbite's current phase, after starting at $1,000"),
             ("7" + (" أيام" if A else " days"), "أسرع مرحلة أولى (DKNY)" if A else "fastest Phase 1 (DKNY)")]
    h = "أرقام تتكلم <em>بدالنا</em>" if A else "Numbers that <em>do the talking</em>"
    li = "".join('<li><b dir="auto">%s</b><span>%s</span></li>' % (n, l) for n, l in items)
    return '<section class="band night bign"><span class="moon" aria-hidden="true"></span><div class="wrap sec"><h2 id="%s">%s</h2><ul>%s</ul></div></section>' % (c.sid(h), h, li)

CT = {
 AR: dict(watch="شاهد الحملة", watch_h="المشاهير اللي <em>باعوا</em>، بأكوادهم", watch_sub="مقاطع حقيقية من الحملة. اضغط على أي مقطع عشان تسمع الصوت.",
   sound="اضغط للصوت", trail_h="كل طلب له اسم: <em>هذا مسار الكود</em>", trail=[("المشهور ينشر", "بأسلوبه، لجمهوره"), ("كود خاص فيه", ""), ("العميل يطلب", "الكود يمشي معه لين الدفع"), ("ينحسب للمرحلة", "من المتجر مباشرة، مو من تقرير")],
   codes_lbl="أكواد ظاهرة في مقاطع الحملة", chart_h="المراحل: <em>كل هدف أكبر من اللي قبله</em>", chart_sub="كل مرحلة لها هدف مبيعات، واللي بعدها تبدأ لما تقرب الحالية من هدفها.",
   phase="المرحلة", target="الهدف", calc_h="وش يعني هذا <em>لمتجرك؟</em>", calc_sub="كل العلامات هنا بدأت من نفس النقطة: أول حملة مضمونة. اختر حملتك وشوف الأرقام.",
   tabs=["الحملة الأولى", "الحملة الثانية", "الحملة الثالثة"], pay="تدفع", get="مبيعات مضمونة", calc_cta="احجز أول حملة مضمونة",
   vals=[("3,750 ريال", "3,750 ريال", "1X"), ("7,500 ريال", "15,000 ريال", "2X"), ("11,250 ريال", "33,750 ريال", "3X")],
   calc_note="وإذا ما جابت أول حملة مبيعات بقيمة اللي دفعته، نرجّع لك الفرق كاش.", cta2="احجز أول حملة مضمونة", ex_note="المقاطع من حملات العلامة، ومعروضة بإذنها."),
 EN: dict(watch="Watch the campaign", watch_h="The creators who <em>sold</em>, with their codes", watch_sub="Real clips from the campaign. Tap any clip to hear it.",
   sound="Tap for sound", trail_h="Every order has a name: <em>the code trail</em>", trail=[("The creator posts", "In their style, to their audience"), ("Their own code", ""), ("The customer orders", "The code travels with them to checkout"), ("It counts toward the phase", "Straight from the store, not a report")],
   codes_lbl="Codes visible in the campaign clips", chart_h="The phases: <em>every target bigger than the last</em>", chart_sub="Every phase has a revenue target, and the next starts as the current one nears its target.",
   phase="Phase", target="Target", calc_h="What this means <em>for your store</em>", calc_sub="Every brand here started at the same point: a guaranteed first campaign. Pick a campaign and see the numbers.",
   tabs=["First campaign", "Second campaign", "Third campaign"], pay="You pay", get="Guaranteed sales", calc_cta="Book your guaranteed first campaign",
   vals=[("$1,000", "$1,000", "1X"), ("$2,000", "$4,000", "2X"), ("$3,000", "$9,000", "3X")],
   calc_note="If your first campaign brings less than you paid, we refund the difference in cash.", cta2="Book your guaranteed first campaign", ex_note="Clips are from the brand's campaigns."),
}

def vid_src(c, vid, ext):
    return c.rel("assets/video/%s.%s" % (vid, ext))

def vcard(c, v, cls="vcard"):
    cap, plat = v[c.lang]
    t = CT[c.lang]
    return ('<figure class="%s"><div class="vframe"><video muted loop playsinline preload="none" poster="%s" data-autoplay aria-label="%s">'
            '<source src="%s" type="video/mp4"></video><button class="vsound" type="button" aria-label="%s" aria-pressed="false">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="spk" d="M4 9v6h4l5 4V5L8 9H4z"/><path class="on" d="M16 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/><path class="off" d="M16 9l5 6M21 9l-5 6"/></svg>'
            '<span>%s</span></button></div><figcaption><b>%s</b><span>%s</span></figcaption></figure>') % (
        cls, vid_src(c, v["id"], "webp"), esc(cap), vid_src(c, v["id"], "mp4"), t["sound"], t["sound"], cap, plat)

def b_casehero(c, d):
    k = CASES[d["id"]]; L = k[c.lang]; m = CASE_MEDIA[d["id"]]; t = CT[c.lang]
    p = BY_ID[c.pid][c.lang]
    cr, _ = crumbs(c)
    stats = "".join('<div><dd dir="auto" data-count="%s">%s</dd><dt>%s</dt></div>' % (esc(n), n, l) for n, l in L["stats"])
    return ('<section class="chero"><span class="moon" aria-hidden="true"></span><div class="wrap"><div class="ch-grid"><div class="ch-text">%s'
            '<div class="ch-brand">%s<span>%s · %s</span></div><h1>%s</h1><p class="lead">%s</p>'
            '<div class="ch-cta"><a class="btn light" href="#start">%s</a><a class="btn ghostlight" href="%s">%s ▸</a></div></div>'
            '<div class="ch-media" id="herovid">%s</div></div><dl class="stats ch-stats">%s</dl></div></section>') % (
        cr, logo_img(c, k["logo"], "chlogo"), L["region"], L["tag"], p["h1"], p["lead"], t["cta2"], "#watch" if len(m["videos"]) > 1 else "#herovid", t["watch"], vcard(c, m["videos"][0], "vcard hero"), stats)

def b_videos(c, d):
    m = CASE_MEDIA[d["id"]]; t = CT[c.lang]
    vids = m["videos"][1:] if len(m["videos"]) > 1 else m["videos"]
    if len(m["videos"]) < 2:
        return ""
    i, hd = head2(c, t["watch_h"], t["watch_sub"])
    cards = "".join(vcard(c, v) for v in vids)
    return '<section class="band paper" id="watch"><div class="wrap sec">%s<div class="vwall n%d">%s</div><p class="note">%s</p></div></section>' % (hd, len(vids), cards, t["ex_note"])

def b_codetrail(c, d):
    m = CASE_MEDIA[d["id"]]; t = CT[c.lang]
    i, hd = head2(c, t["trail_h"])
    codes = " · ".join('<code dir="ltr">%s</code>' % x for x in m["codes"])
    nodes = ""
    for n, (a, b) in enumerate(t["trail"]):
        body = ('<p class="tcode">%s</p><p class="tsub">%s</p>' % (codes, t["codes_lbl"])) if n == 1 else '<p class="tsub">%s</p>' % b
        nodes += '<li><span class="num" dir="ltr">%02d</span><h3>%s</h3>%s</li>' % (n + 1, a, body)
    return '<section class="band white"><div class="wrap sec">%s<ol class="trail">%s</ol></div></section>' % (hd, nodes)

def b_phasechart(c, d):
    m = CASE_MEDIA[d["id"]]; t = CT[c.lang]
    i, hd = head2(c, t["chart_h"], t["chart_sub"])
    mx = max(x[0] for x in m["phases"])
    bars = ""
    for n, (tgt, pct, sa, se) in enumerate(m["phases"]):
        h = max(8, round(100 * (tgt / mx) ** 0.6))
        st = sa if c.lang == AR else se
        val = "${:,}".format(tgt)
        cls = "done" if pct == 100 else ("live" if pct > 0 else "next")
        bars += ('<li class="%s" style="--h:%d%%;--p:%d%%"><div class="col"><span class="fill"></span></div><b dir="ltr">%s</b>'
                 '<span class="ph">%s %d</span><span class="pst">%s</span></li>') % (cls, h, pct, val, t["phase"], n + 1, st)
    return '<section class="band night chartband"><div class="wrap sec">%s<ol class="pchart" style="--n:%d">%s</ol></div></section>' % (hd, len(m["phases"]), bars)

def b_laddercalc(c, d):
    t = CT[c.lang]
    i, hd = head2(c, t["calc_h"], t["calc_sub"], center=True)
    tabs = "".join('<label><input type="radio" name="lc" value="%d"%s><span>%s</span></label>' % (n, " checked" if n == 0 else "", x) for n, x in enumerate(t["tabs"]))
    data = esc(json.dumps(t["vals"], ensure_ascii=False))
    p, g, x = t["vals"][0]
    return ('<section class="band vsoftband"><div class="wrap sec">%s<div class="lcalc" data-vals="%s"><div class="lc-tabs" role="radiogroup" aria-label="%s">%s</div>'
            '<div class="lc-out"><div><span>%s</span><b data-o="p">%s</b></div><span class="lc-arrow" aria-hidden="true">%s</span><div class="lc-get"><span>%s</span><b data-o="g">%s</b><i dir="ltr" data-o="x">%s</i></div></div>'
            '<p class="note center">%s</p><p class="center"><a class="btn go" href="#start">%s</a></p></div></div></section>') % (
        hd, data, t["calc_h"].split("<")[0], tabs, t["pay"], p, T[c.lang]["arrow"], t["get"], g, x, t["calc_note"], t["calc_cta"])

def b_mid(c):
    t = T[c.lang]
    return f'''<aside class="wrap mid" aria-label="{t['mid_btn']}"><p>{t['mid_h']}</p><div><a class="btn" href="#start">{t['mid_btn']}</a><a class="btn ghost wa" {wa_attrs(c)}>{WA_ICON}{t['wa']} <span dir="ltr">{WA_DISPLAY}</span></a></div></aside>'''

BLOCKS = dict(spotlight=b_spotlight, casehero=b_casehero, videos=b_videos, codetrail=b_codetrail, phasechart=b_phasechart, laddercalc=b_laddercalc, story=b_story, bignums=b_bignums, logos=b_logos, cases=b_cases, ladder=b_ladder, sells=b_sells, compare6=b_compare6, fit=b_fit, prose=b_prose,
              tiles=b_tiles, stats=b_stats, casemeta=b_casemeta, phases=b_phases, calc=b_calc, toc=b_toc, faq=b_faq,
              children=b_children, table=b_table, steps=b_steps, agents=b_agents, list=b_list, definition=b_definition,
              blocked=b_blocked, contact=b_contact)

def render_block(c, b):
    kind, d = b
    if kind == "faqgroup":
        return b_faq(c, d, d["h2"])
    return BLOCKS[kind](c, d)

def faq_items_of(blocks, lang):
    out = []
    for k, d in blocks:
        if k in ("faq", "faqgroup"):
            out += [((x[0], x[1]) if lang == AR else (x[2], x[3])) for x in d["items"]]
    return out

# ---------------------------------------------------------------- home
def b_proofclips(c):
    A = c.lang == AR; t = T[c.lang]
    h = "مقاطع حقيقية. أكواد حقيقية. <em>طلبات حقيقية.</em>" if A else "Real clips. Real codes. <em>Real orders.</em>"
    sub = ("مو إعلانات مصوّرة في استوديو. هذي مقاطع من حملات شغّلناها لعلامات تبيع في الخليج، وكل مشهور فيها له كود ينحسب عليه كل طلب."
           if A else "Not studio ads. These are clips from campaigns we ran for brands selling in the Gulf, and every creator in them has a code that every order is counted against.")
    i, hd = head2(c, h, sub)
    picks = [("dkny", 0), ("maison-safqa", 1), ("rightbite", 0)]
    cards = []
    for cid, vi in picks:
        v = CASE_MEDIA[cid]["videos"][vi]; L = CASES[cid][c.lang]
        st = "".join('<div><dd dir="auto">%s</dd><dt>%s</dt></div>' % (n, l) for n, l in L["stats"][:2])
        cards.append('<div class="pcard">%s<div class="pres"><div class="plogo">%s</div><dl class="pstats">%s</dl><a class="tlink dark" href="%s">%s %s</a></div></div>'
                     % (vcard(c, v), logo_img(c, cid), st, c.link(cid), t["read_case"], t["arrow"]))
    note = "المقاطع من حملات العلامات، والأرقام من قصص النجاح المنشورة." if A else "Clips are from the brands' campaigns. Figures are from the published case studies."
    return '<section class="band paper proofb"><div class="wrap sec">%s<div class="proof">%s</div><p class="note">%s</p></div></section>' % (hd, "".join(cards), note)

def b_promise(c):
    A = c.lang == AR
    if A:
        h = "الضمان مكتوب: <em>مبيعات، أو كاش</em>"
        promise = "أول حملة بـ 3,750 ريال. إذا جابت مبيعات أقل من 3,750 ريال، نرجّع لك الفرق كاش."
        ex_h = "مثال واضح"; ex = [("تدفع", "3,750 ريال"), ("الحملة تجيب", "3,000 ريال مبيعات"), ("يرجع لك", "750 ريال كاش")]
        inc_h = "الـ 3,750 ريال تشمل"; inc = ["أجور المشاهير", "ميزانية الإعلان", "إدارة الحملة كاملة من هاي مون"]
        nocond = "بدون شروط عليك: ما نطلب منك أقوى عرض ولا مخزون معيّن."
        why_h = "ليش نقدر نضمن؟"
        why = "لأن الذكاء الاصطناعي يفحص متجرك وزياراته قبل ما يعطيك الرقم. نقبل المتاجر اللي الأرقام تقول إنها بتبيع، والمخاطرة علينا مو عليك."
        btn = "شوف رقمك المضمون"
    else:
        h = "The guarantee, in writing: <em>sales, or cash</em>"
        promise = "Your first campaign is $1,000. If it brings less than $1,000 in sales, we refund the difference in cash."
        ex_h = "A worked example"; ex = [("You pay", "$1,000"), ("The campaign brings", "$800 in sales"), ("You get back", "$200 in cash")]
        inc_h = "The $1,000 covers"; inc = ["Creator fees", "Ad spend", "Full campaign management by HeyMoon"]
        nocond = "No conditions on you: we don't ask for your best offer or a minimum stock level."
        why_h = "Why can we guarantee it?"
        why = "Because the AI checks your store and its traffic before it gives you a number. We take on stores the numbers say will sell, so the risk sits with us, not you."
        btn = "See your guaranteed number"
    i = c.sid(h)
    exs = "".join('<li><span>%s</span><b dir="auto">%s</b></li>' % (a, b) for a, b in ex)
    incs = "".join("<li>%s</li>" % x for x in inc)
    return ('<section class="band white"><div class="wrap sec"><div class="promise"><div class="pm-main"><h2 id="%s">%s</h2><p class="pm-line">%s</p>'
            '<p class="pm-nc">%s</p><h3>%s</h3><p>%s</p><a class="btn" href="#start">%s</a></div>'
            '<div class="pm-side"><div class="pm-ex"><h3>%s</h3><ol>%s</ol></div><div class="pm-inc"><h3>%s</h3><ul class="checks">%s</ul></div></div></div></div></section>'
            ) % (i, h, promise, nocond, why_h, why, btn, ex_h, exs, inc_h, incs)

def home_body(c):
    L = c.lang; t = T[L]; d = BY_ID["home"][L]; A = L == AR
    run_rows = ([("MOONSHOT AI", "يقرأ الصفحة الرئيسية", "الاسم والتموضع"), ("MOONSHOT AI", "يتجوّل في التنقّل", "وش تبيع فعلاً"),
                 ("MOONMATCH AI", "يتتبّع روابط حساباتك", "قنواتك ووصولها"), ("MOONSHOT AI", "يأخذ عينة من 60 صفحة منتج", "نطاق الأسعار ومتوسط الطلب"),
                 ("MOONSCORE AI", "يقارن الزيارات بحد الضمان", "هل نقدر نضمن المبيعات")] if A else
                [("MOONSHOT AI", "Reading the homepage", "Name and positioning"), ("MOONSHOT AI", "Walking the navigation", "What you actually sell"),
                 ("MOONMATCH AI", "Following links to live profiles", "Your channels and their reach"), ("MOONSHOT AI", "Sampling 60 product pages", "Price band and median order value"),
                 ("MOONSCORE AI", "Checking traffic against the guarantee floor", "Whether HeyMoon can guarantee sales")])
    rows = "".join(f'<li><span class="agent">{a}</span><span>{b}</span><span class="out">{o}</span></li>' for a, b, o in run_rows)
    steps = ([("شاركنا رابط متجرك", "هاي مون يقرأ الكتالوج والأسعار والأسلوب والأسواق اللي توصل لها."),
              ("توصلك الخطة مسعّرة", "الأسواق والمشاهير والمنتجات والبريف، مع رقم المبيعات المضمون."),
              ("تبدأ أول حملة", "دفعة وحدة بـ 3,750 ريال تشمل كل شي."),
              ("المبيعات توصل للرقم", "كود لكل مشهور وربط مباشر مع متجرك، ونحسب كل طلب.")] if A else
             [("Paste your store link", "HeyMoon reads the catalogue, prices, voice and the markets you ship to."),
              ("The plan arrives, priced", "Markets, creators, products and the brief, with the sales figure it guarantees."),
              ("You start your first campaign", "One payment of $1,000 that covers everything."),
              ("Sales land on the number", "A code per creator and a direct store connection, so every order is counted.")])
    run_h = ("رابط واحد. <em>الحملة كاملة.</em>", "شاركنا رابط متجرك. يبني هاي مون حملة مشاهير كاملة حول اللي تبيعه، ويضمن المبيعات.") if A else \
            ("One link. <em>The whole campaign.</em>", "Paste your store link. HeyMoon builds a complete creator campaign around what you sell, and guarantees the sales.")
    sample = "تشغيل تجريبي" if A else "A sample run"
    agents_line = "أربعة وكلاء يقرؤون متجرك" if A else "Four agents read your store"
    steps_html = "".join(f'<li><span class="num" dir="ltr">{i+1:02d}</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(steps))
    def sec(h, ids, sub=None):
        i, hd = head2(c, h, sub)
        g = "grid4" if len(ids) == 4 else "grid3"
        return f'<section class="wrap sec">{hd}<div class="{g}">{"".join(card_link(c, x) for x in ids)}</div></section>'
    hub_link = lambda pid, label: f'<p class="wrap more-row"><a class="tlink dark" href="{c.link(pid)}">{label} {t["arrow"]}</a></p>'
    integ = sec("متجرك على سلة أو زد أو شوبيفاي أو ماجنتو؟ <em>كل طلب ينحسب.</em>" if A else "On Salla, Zid, Shopify or Magento? <em>Every order counts.</em>", ["salla", "zid", "shopify", "magento"],
                "كل مشهور له كود خصم، وكل طلب ينحسب من متجرك مباشرة." if A else "Every creator gets a discount code, and every order is counted straight from your store.")
    mk = sec("مشاهير يبيعون في <em>سوقك</em>، مو في سوق غيرك" if A else "Creators who sell in <em>your</em> market, not someone else's", ["saudi", "uae", "kuwait"])
    ind = sec("أزياء، عطور، تجميل، أكل صحي. <em>نعرف وش يبيع في فئتك.</em>" if A else "Fashion, perfume, beauty, food. <em>We know what sells in yours.</em>", ["fashion", "perfumes", "beauty", "food"]) + hub_link("industries", "كل القطاعات" if A else "All industries")
    faq_list = [C.FAQ_COST, C.FAQ_MISS, C.FAQ_CHOOSE, C.FAQ_WHO, C.FAQ_MEASURE, C.FAQ_NEXT, C.FAQ_FIT]
    faq_html = b_faq(c, {"items": faq_list}) + hub_link("faq", "كل الأسئلة" if A else "All questions")
    res = sec("قبل ما تدفع ريال على مشهور، <em>اقرأ هذا</em>" if A else "Before you spend a dollar on a creator, <em>read this</em>", ["guide-cost", "guide-measure", "compare-agency"])
    return f'''<section class="hero" id="start">{sky(c)}<div class="wrap narrow"><p class="kicker">{t['tagline']}</p><h1>{d['h1']}</h1><p class="lead">{d['lead']}</p>{chatbar(c, 0)}<p class="hcall">{"تفضّل تكلّم شخص؟" if A else "Rather talk to a person?"} <a class="wa" {wa_attrs(c)}>{t['wa_cta']}</a></p></div></section>
{b_logos(c, {})}
{b_proofclips(c)}
<div class="panel">
<section class="wrap sec split"><h2 id="{c.sid(run_h[0])}">{run_h[0]}</h2><p class="lead">{run_h[1]}</p></section>
<section class="wrap"><div class="run" aria-label="{sample}"><p class="eyebrow light">{sample}</p><div class="runwin"><div class="runtop"><span dir="ltr">yourstore.com</span><span>{agents_line}</span><span dir="ltr">15.0s</span></div><ul class="runlist">{rows}</ul></div></div></section>
</div>
{b_story(c, {})}
{b_promise(c)}
{b_sells(c, {})}
{b_ladder(c, {})}
{b_cases(c, {"feature": True, "h2": "DKNY خلّصت 3 مراحل في 5 أسابيع. <em>شوف كيف.</em>" if A else "DKNY cleared 3 phases in 5 weeks. <em>See how.</em>"})}
{b_bignums(c, {})}
{b_compare6(c, {})}
{b_fit(c, {})}
{integ}{mk}{ind}{res}
{faq_html}'''

# ---------------------------------------------------------------- page
def jsonld(c, trail, faq_items):
    p = BY_ID[c.pid]; d = p[c.lang]
    org = {"@type": "Organization", "@id": DOMAIN + "/#org", "name": "HeyMoon", "alternateName": "هاي مون", "url": DOMAIN + "/",
           "logo": DOMAIN + "/logo.png", "legalName": "MoonTech Ltd", "email": "info@moontech.ae", "parentOrganization": {"@type": "Organization", "name": "MoonTech", "legalName": "MoonTech Ltd", "url": "https://moontech.co"}, "areaServed": ["SA", "AE", "KW"], "telephone": "+" + WA_NUMBER}
    graph = []
    if p["kind"] == "home":
        graph += [org, {"@type": "WebSite", "@id": DOMAIN + "/#site", "name": "HeyMoon", "url": DOMAIN + url("home", c.lang), "inLanguage": c.lang, "publisher": {"@id": DOMAIN + "/#org"}}]
    else:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": (T[c.lang]["home"] if pid == "home" else strip_tags(BY_ID[pid][c.lang]["nav"])),
             "item": DOMAIN + url(pid, c.lang)} for i, pid in enumerate(trail)]})
    if p["kind"] in ("article", "case"):
        graph.append({"@type": "Article", "headline": strip_tags(d["h1"]), "description": d["desc"], "inLanguage": c.lang, "dateModified": BUILD_DATE, "author": {"@type": "Organization", "name": "HeyMoon", "url": DOMAIN + "/"},
                      "mainEntityOfPage": DOMAIN + url(c.pid, c.lang), "publisher": {"@type": "Organization", "name": "HeyMoon", "url": DOMAIN + "/"}})
    if p["kind"] == "case":
        for v in CASE_MEDIA[c.pid]["videos"]:
            cap = v[c.lang][0]
            graph.append({"@type": "VideoObject", "name": cap, "description": cap + " | " + strip_tags(d["h1"]), "inLanguage": c.lang,
                          "thumbnailUrl": DOMAIN + "/assets/video/" + v["id"] + ".webp", "contentUrl": DOMAIN + "/assets/video/" + v["id"] + ".mp4",
                          "uploadDate": BUILD_DATE, "duration": v["dur"]})
    if p["kind"] == "term":
        dfn = [b for b in d["blocks"] if b[0] == "definition"][0][1]
        graph.append({"@type": "DefinedTerm", "name": dfn["term"], "description": dfn["def"], "inLanguage": c.lang, "inDefinedTermSet": DOMAIN + url("glossary", c.lang)})
    if faq_items:
        graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items]})
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"

HOT = """<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""

SITE_JS = """<script>
(function(){var M={snapchat:"SC",snap:"SC",tiktok:"TT",instagram:"IG",ig:"IG",facebook:"FB",fb:"FB",meta:"META",google:"GG",youtube:"YT",whatsapp:"WA",email:"EM",influencer:"INF",linkedin:"LI",x:"X",twitter:"X"};
var src="";try{src=sessionStorage.getItem("hm_src")||""}catch(e){}
if(!src){var u=(new URLSearchParams(location.search).get("utm_source")||"").toLowerCase().trim();
 if(u)src=M[u]||u.replace(/[^a-z0-9]/g,"").slice(0,4).toUpperCase();
 else if(/google\\.|bing\\.|yahoo\\.|duckduckgo\\./.test(document.referrer))src="ORG";
 else if(/chatgpt\\.com|openai\\.com|perplexity\\.ai|gemini\\.google|claude\\.ai/.test(document.referrer))src="AI";
 else src="DIR";
 try{sessionStorage.setItem("hm_src",src)}catch(e){}}
var pg=(document.body.dataset.page||"home").replace(/[^a-z0-9]/gi,"").slice(0,10).toUpperCase();
function rnd(){var a="ABCDEFGHJKLMNPQRSTUVWXYZ23456789",o="";var r=new Uint8Array(4);(window.crypto||{getRandomValues:function(x){for(var i=0;i<x.length;i++)x[i]=Math.random()*256;return x}}).getRandomValues(r);for(var i=0;i<4;i++)o+=a[r[i]%a.length];return o}
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[data-wa]");if(!a)return;
 var code="HM-"+pg+"-"+src+"-"+rnd();
 a.href="https://wa.me/""" + WA_NUMBER + """?text="+encodeURIComponent(a.dataset.msg+"\\n"+a.dataset.label+": "+code);
 window.dataLayer=window.dataLayer||[];window.dataLayer.push({event:"whatsapp_click",lead_code:code,page_id:document.body.dataset.page,lead_source:src,lang:document.documentElement.lang});},true);
})();
{
const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('video[data-autoplay]').forEach(v=>{if(rm)return;const o=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){v.play().catch(()=>{})}else v.pause()}),{threshold:.35});o.observe(v)});
document.querySelectorAll('.vframe').forEach(f=>{const v=f.querySelector('video'),b=f.querySelector('.vsound');f.addEventListener('click',()=>{document.querySelectorAll('.vframe video').forEach(x=>{if(x!==v){x.muted=true;x.closest('.vframe').classList.remove('on')}});v.muted=!v.muted;if(!v.muted){v.play().catch(()=>{})}f.classList.toggle('on',!v.muted);b.setAttribute('aria-pressed',String(!v.muted))})});
document.querySelectorAll('[data-count]').forEach(el=>{if(rm)return;const m=el.dataset.count.match(/^([^0-9]*)([0-9.,]+)(.*)$/);if(!m)return;const n=parseFloat(m[2].replace(/,/g,'')),dec=(m[2].split('.')[1]||'').length;let done=false;const o=new IntersectionObserver(es=>{if(done||!es[0].isIntersecting)return;done=true;const t0=performance.now();const f=t=>{const k=Math.min(1,(t-t0)/1100),e=1-Math.pow(1-k,3);el.textContent=m[1]+(n*e).toFixed(dec)+m[3];if(k<1)requestAnimationFrame(f)};requestAnimationFrame(f)});o.observe(el)});
document.querySelectorAll('.lcalc').forEach(b=>{const vals=JSON.parse(b.dataset.vals);b.addEventListener('change',e=>{const v=vals[+e.target.value];if(!v)return;b.querySelector('[data-o=p]').textContent=v[0];b.querySelector('[data-o=g]').textContent=v[1];b.querySelector('[data-o=x]').textContent=v[2];b.classList.remove('bump');void b.offsetWidth;b.classList.add('bump')})});
const ph=document.querySelector('.story .phone');
if(ph&&'IntersectionObserver'in window){const io2=new IntersectionObserver(es=>{es.forEach(e=>{if(e.isIntersecting)ph.dataset.active=e.target.dataset.n})},{rootMargin:'-45% 0px -45% 0px'});document.querySelectorAll('.st-step').forEach(x=>io2.observe(x))}
const st=document.querySelector('.sticky'),tg=document.querySelectorAll('#start,.hero .chat,.phero .chat');
if(st&&'IntersectionObserver'in window){const seen=new Set();const io=new IntersectionObserver(es=>{es.forEach(e=>e.isIntersecting?seen.add(e.target):seen.delete(e.target));st.classList.toggle('hide',seen.size>0)});tg.forEach(x=>io.observe(x))}
document.querySelectorAll('[data-calc]').forEach(b=>{const q=i=>b.querySelector('#'+i),o=k=>b.querySelector('[data-o='+k+']'),cur=b.dataset.cur,ar=b.dataset.lang==='ar';
const fm=n=>{const s=Math.round(Math.abs(n)).toLocaleString('en-US');return (n<0?'-':'')+(ar?s+' '+cur:cur+s)};
const run=()=>{const sp=+q('c-spend').value||0,sa=+q('c-sales').value||0,m=Math.min(100,Math.max(1,+q('c-margin').value||1))/100;
o('roas').textContent=sp?(sa/sp).toFixed(1)+'X':'0X';o('be').textContent=(1/m).toFixed(1)+'X';o('profit').textContent=fm(sa*m-sp)};
b.addEventListener('input',run);run()});
}</script>"""

def fit_meta(d, lang):
    t, ds = d["title"], d["desc"]
    for suf in (" | هاي مون", " | HeyMoon"):
        if len(t) > 60 and t.endswith(suf): t = t[: -len(suf)]
    return t, ds

def byline(c):
    A = c.lang == AR
    months = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"] if A else ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    y, m, dd = BUILD_DATE.split("-")
    when = "%d %s %s" % (int(dd), months[int(m) - 1], y)
    return ('<p class="byline">%s · %s <time datetime="%s">%s</time></p>' % ("بقلم فريق هاي مون" if A else "By the HeyMoon team", "آخر تحديث" if A else "Last updated", BUILD_DATE, when))

def render(mode, pid, lang):
    c = Ctx(mode, pid, lang)
    p = BY_ID[pid]; d = dict(p[lang]); t = T[lang]
    d["title"], d["desc"] = fit_meta(d, lang)
    trail = [pid]
    blocks = d.get("blocks", [])
    faq_items = faq_items_of(blocks, lang)
    if p["kind"] == "home":
        faq_items = [((x[0], x[1]) if lang == AR else (x[2], x[3])) for x in [C.FAQ_COST, C.FAQ_MISS, C.FAQ_CHOOSE, C.FAQ_WHO, C.FAQ_MEASURE, C.FAQ_NEXT, C.FAQ_FIT]]
        body = home_body(c)
    else:
        cr, trail = crumbs(c)
        lead = f'<p class="lead">{d["lead"]}</p>' if d.get("lead") else ""
        if p["kind"] in ("article", "term", "child", "hub", "legal"): lead += byline(c)
        hc = chatbar(c, 0, compact=True) if p["hero_chat"] else ""
        parts = [render_block(c, b) for b in blocks]
        if p["kind"] in ("core", "hub", "child", "article", "case") and len(blocks) >= 5:
            parts.insert(5 if p["kind"] == "case" else 3, b_mid(c))
        if p["kind"] == "case": parts.insert(1, '<div class="wrap">' + byline(c) + '</div>')
        inner = "".join(parts)
        if "<!--TOC-->" in inner:
            items = "".join(f'<li><a href="#{i}">{esc(h)}</a></li>' for i, h in c.toc)
            inner = inner.replace("<!--TOC-->", f'<nav class="wrap toc" aria-label="{t["toc_h"]}"><p class="lbl">{t["toc_h"]}</p><ol>{items}</ol></nav>')
        rel = ""
        if p["related"]:
            rel = f'<section class="wrap sec"><div class="sechead"><h2>{t["related"]}</h2></div><div class="grid3">{"".join(card_link(c, x) for x in p["related"])}</div></section>'
        top = "" if p["kind"] == "case" else f'''<section class="phero{' withchat' if hc else ''}">{MOON}<div class="wrap">{cr}<div class="ph-grid"><div><h1>{d['h1']}</h1>{lead}</div>{f'<div class="ph-chat">{hc}</div>' if hc else ''}</div></div></section>'''
        body = f'''{top}
{inner}{rel}
<section class="closing" id="start">{MOON}<div class="wrap narrow"><h2>{t['close_h']}</h2><p>{t['close_p']}</p>{chatbar(c, 9)}</div></section>'''
    canon = DOMAIN + url(pid, lang)
    alt_ar, alt_en = DOMAIN + url(pid, AR), DOMAIN + url(pid, EN)
    ogimg = DOMAIN + ("/og/heymoon-ar.png" if lang == AR else "/og/heymoon-en.png")
    foot_li = lambda x: '<li><a href="%s">%s</a></li>' % (c.link(x), esc(BY_ID[x][lang]["nav"]))
    foot_cols = "".join("<div><h2>%s</h2><ul>%s</ul></div>" % (h, "".join(map(foot_li, ids))) for h, ids in t["foot_cols"])
    preview_js = ""
    if mode == "preview":
        preview_js = "<script>" + CB_SAMPLE_JS + "</script>" + HOT
    search_meta = ('<meta name="claude:search" content="Preview of the redesigned HeyMoon website, an Arabic-first bilingual marketing site for an AI influencer marketing platform. Visitors browse pages on pricing, case studies, integrations, countries, industries, guides and a glossary, each with a store-link chat bar. Light off-white pages with dark ink, violet accents, client logos and a dark guarantee band.">\n' if mode == "preview" else "")
    sticky = f'<div class="sticky"><a class="btn" href="#start">{t["sticky"]}</a><a class="btn ghost icon wa" {wa_attrs(c)} aria-label="{t["wa_cta"]}">{WA_ICON}</a></div>'
    return f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == AR else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(d['title'])}</title>
{search_meta}<meta name="description" content="{esc(d['desc'])}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="ar" href="{alt_ar}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_ar}">
<meta property="og:type" content="{'article' if p['kind'] in ('article','case') else 'website'}">
<meta property="og:site_name" content="HeyMoon">
<meta property="og:locale" content="{'ar_SA' if lang == AR else 'en_US'}">
<meta property="og:locale:alternate" content="{'en_US' if lang == AR else 'ar_SA'}">
<meta property="og:title" content="{esc(d['title'])}">
<meta property="og:description" content="{esc(d['desc'])}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{ogimg}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{c.rel('favicon.svg')}" type="image/svg+xml">
{"".join(f'<link rel="preload" href="{c.rel("assets/fonts/" + f)}" as="font" type="font/woff2" crossorigin>' for f in (["plex-ar-700.woff2", "plex-ar-400.woff2"] if lang == AR else ["geist.woff2"]))}
<style>{css_for(c)}</style>
{jsonld(c, trail, faq_items)}
</head>
<body class="{'home' if p['kind']=='home' else ('inner legal' if p['kind']=='legal' else 'inner')}" data-page="{pid}">
<a class="skip" href="#main">{t['skip']}</a>
{header(c)}
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap"><div class="fbrand">{logo(c, True)}<p>{t['tagline']}</p><p class="fphone"><a class="wa" {wa_attrs(c)}>{WA_ICON}<span dir="ltr">{WA_DISPLAY}</span></a></p></div><div class="fcols">{foot_cols}</div>
<p class="copy">{'© 2026 هاي مون، منتج من MoonTech Ltd' if c.lang == 'ar' else '© 2026 HeyMoon, a product of MoonTech Ltd'}</p></div></footer>
{sticky}
{SITE_JS}<script>{CB_JS}</script>{preview_js}
</body>
</html>
'''

CSS_SRC = open(os.path.join(HERE, "site.css"), encoding="utf-8").read()
def css_for(c):
    base = "/assets/fonts/" if c.mode == "prod" else c.rel("assets/fonts/x")[:-1]
    return CSS_SRC.replace("__FONTS__", base)

FAVICON = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "brand", "favicon.svg"), encoding="utf-8").read()

def write(root, rel, text, binary=False):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path) or root, exist_ok=True)
    with open(path, "wb" if binary else "w", **({} if binary else {"encoding": "utf-8"})) as f:
        f.write(text)

def extras(root):
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in PAGES:
        ar, en = url(p["id"], AR), url(p["id"], EN)
        for loc in (ar, en):
            sm.append(f'<url><loc>{DOMAIN}{loc}</loc><lastmod>{BUILD_DATE}</lastmod><xhtml:link rel="alternate" hreflang="ar" href="{DOMAIN}{ar}"/><xhtml:link rel="alternate" hreflang="en" href="{DOMAIN}{en}"/><xhtml:link rel="alternate" hreflang="x-default" href="{DOMAIN}{ar}"/></url>')
    sm.append("</urlset>")
    write(root, "sitemap.xml", "\n".join(sm) + "\n")
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Applebot"]
    rb = ["User-agent: *", "Allow: /", "Disallow: /api/", "Disallow: /dashboard/", ""]
    for b in bots:
        rb += [f"User-agent: {b}", "Allow: /", "Disallow: /api/", "Disallow: /dashboard/", "Disallow: /lp/", ""]
    rb += ["# AdsBot-Google is intentionally not named: Google Ads must keep crawling /lp/.", f"Sitemap: {DOMAIN}/sitemap.xml", ""]
    write(root, "robots.txt", "\n".join(rb))
    write(root, "llms.txt", f"""# HeyMoon

> HeyMoon (هاي مون) is an AI influencer marketing platform for online stores in Saudi Arabia, the UAE and Kuwait. A brand pastes its store link, HeyMoon's agents build a full creator campaign, and the sales are guaranteed.

Key facts:
- First campaign: 3,750 SAR in Saudi Arabia ($1,000 elsewhere). Covers creator fees, ad spend and campaign management.
- Guarantee: the first campaign brings at least its price in sales (1X), or the difference is refunded in cash. Gross sales are counted; returns are not deducted. No conditions on the brand.
- Next campaigns: 7,500 SAR with 2X guaranteed (15,000 SAR in sales), then 11,250 SAR with 3X guaranteed (33,750 SAR in sales). From the fourth campaign the brand chooses the budget, and the plan and target are set together.
- Creators are selected by HeyMoon's AI on sales performance, not follower count. Brands do not pick creators.
- Sales are measured with a discount code per creator plus a direct store connection (Salla, Zid, Shopify, Magento and more).
- Fit: any online store with more than 5,000 monthly visitors.
- Markets: Saudi Arabia, United Arab Emirates, Kuwait.
- Contact: WhatsApp +966 53 123 7257.
- HeyMoon is a product of MoonTech Ltd (DIFC, Dubai, registration CL8346). Company email: info@moontech.ae
- Privacy policy: {DOMAIN}/en/privacy

## Main pages (Arabic)
- [Home]({DOMAIN}/)
- [How it works]({DOMAIN}/ar/how-it-works)
- [Pricing and guarantee]({DOMAIN}/ar/pricing)
- [Case studies]({DOMAIN}/ar/case-studies)
- [FAQ]({DOMAIN}/ar/faq)

## Main pages (English)
- [Home]({DOMAIN}/en)
- [How it works]({DOMAIN}/en/how-it-works)
- [Pricing and guarantee]({DOMAIN}/en/pricing)
- [Case studies]({DOMAIN}/en/case-studies)
- [FAQ]({DOMAIN}/en/faq)

## Case studies
- [DKNY: 3 phases in 5 weeks]({DOMAIN}/en/case-studies/dkny)
- [Maison Safqa: $30K in tracked revenue]({DOMAIN}/en/case-studies/maison-safqa)
- [Rightbite: from a $1K to a $60K phase]({DOMAIN}/en/case-studies/rightbite)

## More
- [Integrations]({DOMAIN}/en/integrations)
- [Countries]({DOMAIN}/en/countries)
- [Industries]({DOMAIN}/en/industries)
- [Guides]({DOMAIN}/en/guides)
- [Glossary]({DOMAIN}/en/glossary)
""")

def notfound(mode):
    c = Ctx(mode, "home", AR)
    return f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>الصفحة غير موجودة | HeyMoon</title><style>{css_for(c)}</style></head>
<body class="inner"><main id="main"><section class="phero"><div class="wrap narrow"><h1>الصفحة غير <em>موجودة</em></h1>
<p class="lead">ارجع <a href="{c.link('home')}">للرئيسية</a>. <span lang="en" dir="ltr">Page not found. <a href="{c.href('/en')}">Go to the English homepage</a>.</span></p></div></section></main></body></html>'''

def build(mode):
    root = os.path.join(HERE, "dist", mode)
    shutil.rmtree(root, ignore_errors=True)
    for p in PAGES:
        for lang in (AR, EN):
            write(root, file_for(url(p["id"], lang)), render(mode, p["id"], lang))
    for lid, _ in LOGOS:
        write(root, f"assets/logos/{lid}.webp", open(os.path.join(HERE, "logos", lid + ".webp"), "rb").read(), binary=True)
    for f in os.listdir(os.path.join(HERE, "fonts")):
        write(root, f"assets/fonts/{f}", open(os.path.join(HERE, "fonts", f), "rb").read(), binary=True)
    write(root, "favicon.svg", FAVICON)
    bd = os.path.join(HERE, "brand")
    for fn in ("heymoon-lockup-black.svg", "heymoon-lockup-white.svg", "heymoon-mark-black.svg", "heymoon-mark-white.svg", "heymoon-arabic-loop-black.svg", "heymoon-arabic-white.svg", "heymoon-arabic-black.svg", "heymoon-lockup-loop-black.svg", "heymoon-lockup-white-static.svg"):
        write(root, "assets/brand/" + fn, open(os.path.join(bd, fn), "rb").read(), binary=True)
    write(root, "logo.png", open(os.path.join(bd, "logo.png"), "rb").read(), binary=True)
    for k in ("ar", "en"):
        write(root, f"og/heymoon-{k}.png", open(os.path.join(bd, f"heymoon-{k}.png"), "rb").read(), binary=True)
    vd = os.path.join(HERE, "video")
    for f in os.listdir(vd):
        write(root, f"assets/video/{f}", open(os.path.join(vd, f), "rb").read(), binary=True)
    write(root, "404.html", notfound(mode))
    extras(root)
    return root

if __name__ == "__main__":
    for m in ("prod", "preview"):
        print(build(m))
