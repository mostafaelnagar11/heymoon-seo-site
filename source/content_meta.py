# Hand-written titles (60 max) and descriptions (155 max) where defaults ran long. Per the SEO content brief.
_M = {
 "home": ("HeyMoon: influencer marketing with guaranteed sales", "Share your store link and HeyMoon's AI builds a full creator campaign. First campaign $1,000, sales guaranteed or the difference back in cash."),
 "compare-direct": (None, "Book creators yourself, or let HeyMoon pick them and guarantee the sales? Search, risk, briefs, measurement and time compared side by side."),
 "countries": (None, "Creator campaigns with guaranteed sales for online stores in Saudi Arabia, the UAE and Kuwait, with creators whose audience is in your market."),
 "faq": (None, "Straight answers: what the first campaign costs, what happens if the guarantee is missed, who picks the creators and how sales are measured."),
 "guide-cost": ("Influencer ad prices in Saudi Arabia, and are they worth it?", "How influencer ads are priced in Saudi Arabia, how to work out break-even before you pay, and the alternative to paying upfront."),
 "industries": ("Influencer marketing by industry: fashion, perfume, beauty", "See how HeyMoon builds the creator campaign for your category, with results from brands like yours. For online stores with 5,000+ monthly visits."),
 "fashion": ("Influencer marketing for fashion and abaya stores", None),
 "beauty": ("Influencer marketing for beauty and skincare stores", None),
 "perfumes": ("Influencer marketing for perfume and oud stores", None),
 "food": ("Influencer marketing for healthy food stores", None),
}
for _c in ("saudi", "uae", "kuwait"):
    _n = {"saudi": "Saudi Arabia", "uae": "the UAE", "kuwait": "Kuwait"}[_c]
    _M[_c] = (None, f"Creator campaigns for online stores in {_n}: AI picks the creators who sell, and first-campaign sales are guaranteed or refunded in cash.")
for _c in ("salla", "zid", "shopify", "magento"):
    _M[_c] = (None, f"Selling on {_c.capitalize()}? HeyMoon connects to your store, AI picks the creators who sell, and your first campaign's sales are guaranteed.")
_G = {"creator discount code": ("What is a creator discount code? Meaning and example", "A creator discount code is unique to one creator. Every order that uses it is credited to that creator, the simplest way to measure influencer sales."),
      "influencer marketing": (None, "Influencer marketing means working with creators to put your product in front of their audience. In the Gulf it is often called celebrity ads."),
      "ugc": (None, "User-generated content is filmed by everyday people or creators in a natural style, not a studio ad, so it reads like a real experience.")}
for _p in PAGES:
    _o = _M.get(_p["id"])
    if not _o and _p["kind"] == "term":
        _k = _p["en"]["nav"].lower()
        _o = next((v for k, v in _G.items() if _k.startswith(k)), None)
    if _o:
        if _o[0]: _p["en"]["title"] = _o[0]
        if _o[1]: _p["en"]["desc"] = _o[1]
