# heymoon.ai website: developer handover (v7.9 with the current chat box, 27 Dec 2026)

Static HTML site, Arabic is the main language. 38 pages per language (76 indexable) plus a 404. Every page is complete HTML that reads without JavaScript. `prod/` is the site to deploy; `source/` rebuilds it (`python3 build.py`, then `python3 qa.py dist/prod` must say 0 errors).

## Your task list, in order
1. **Host `prod/`** with clean URLs and no trailing slash: `/ar/pricing` serves `ar/pricing.html`, `/` serves `index.html`, `/en` serves `en.html`. Vercel: `"cleanUrls": true, "trailingSlash": false`. Serve the HTML as is (no client-side rendering of these pages).
2. **Redirects and status codes**
   - `/ar` and `/ar/` 301 to `/`. Any URL with a trailing slash 301s to the same URL without it.
   - Unknown URLs return **HTTP 404** with `404.html` (not 200).
   - UAE visitors on an Arabic page get a **302** to the matching `/en` page: IP only (no user-agent rules), first visit only, store the language in a cookie once they use the switch, keep the full query string (UTMs, gclid), never redirect away from `/en`. Saudi and everyone else: no redirect.
3. **Keep the ad landing pages**: `/lp/*` stays live exactly as today. It is not linked, not in the sitemap or llms.txt. robots.txt blocks `/lp/` for named search and AI bots only; **AdsBot-Google is not named on purpose** so Google Ads keeps crawling.
4. **Cache**: files under `/assets/` and `/og/` with `Cache-Control: public, max-age=31536000, immutable`. HTML short-cached. Gzip or Brotli on.
5. **Chat box**: this build uses the chat box from the current HeyMoon landing (`heymoon-landing`, `src/site/shell/Field.tsx`), not the store-link bar v7.9 came with. It is in the hero and at the end of every commercial page (`form[data-hm-chat-start]`, `textarea[name="store"]`). It takes a store link, a handle or plain words. Under it are the four "Try one" pills from heymoon.ai, in place of the v7.9 ticks; a tap writes the text into the box and does not send it.
   - Wire it to the existing HeyMoon chat start: listen on `document` for `hm:chat-start` and call `preventDefault()` to take over. `event.detail` has `kind` (`store`, `handle`, `creator`, `words`), `value` (cleaned), `raw`, `position` (`hero` or `closing`) and `page_path`.
   - Until it is wired, a store link or plain words submit to `/?store=...` and do not open a chat; a handle or a creator gets the "opens soon" line, as on the landing.
   - Keep UTMs and click IDs (gclid, fbclid, ttclid, ScCid) through to HubSpot/NASA, and fire the existing chat-start event with `page_path` and `position`.
   - **Not ported**: the signed-in card ("Continue chat") and its "Start with another store" flow. They need the session API; add them when wiring.
   - Files: `source/chatbox.js`, `source/chatbox.json` (copy, AR and EN), `chatbar()` in `source/build.py`, `.cb` in `source/site.css`. `source/chatbox-sample.js` is the sample reply and ships in `preview/` only.
6. **Tracking**: load GTM after first interaction or with a short delay, never synchronously in `<head>` (pixels are the main risk to speed). Add GTM triggers for:
   - `whatsapp_click` (dataLayer: `lead_code`, `page_id`, `lead_source`, `lang`), see WhatsApp below.
   - the chat-start event from step 5.
7. **Search Console and Bing Webmaster Tools**: verify the domain, submit `sitemap.xml`, give BN access.

## Done means (check on the live site)
- `curl https://heymoon.ai/` returns the full Arabic copy and H1 with `lang="ar" dir="rtl"`; `curl https://heymoon.ai/en` returns the English copy. No JavaScript needed.
- `curl -I https://heymoon.ai/ar` gives 301 to `/`; `curl -I https://heymoon.ai/ar/pricing/` gives 301 to `/ar/pricing`; `curl -I https://heymoon.ai/not-a-page` gives 404.
- From a UAE IP, `/?utm_source=test` lands on `/en?utm_source=test` with a 302; after switching to Arabic the visitor stays on Arabic. From a Saudi IP there is no redirect.
- `/lp/ar/LP6` and `/lp/ar/LP7` still load for ads.
- A WhatsApp click opens the chat with a code like `HM-HOME-SC-3VPM`, and `whatsapp_click` shows in GTM preview.
- A chat box submit reaches the chat with the UTMs kept.
- Rich Results Test passes on `/` and one FAQ page. Search Console reads the sitemap.
- PageSpeed Insights: every score and lab metric green on mobile and desktop for `/` and `/en`. Real-user Core Web Vitals confirm about 28 days after launch.

## What is in `prod/`
- One `.html` per URL, `sitemap.xml` (76 URLs with ar/en/x-default alternates and lastmod), `robots.txt`, `llms.txt`, `404.html` (noindex), `favicon.svg`, `logo.png` (for Google), `og/heymoon-ar.png` and `og/heymoon-en.png` (1200x630 share images).
- `assets/brand/`: official HeyMoon.AI logos from the design system. Header uses the animated logo (`heymoon-arabic-loop-black.svg` on Arabic pages, `heymoon-lockup-loop-black.svg` on English pages); footer uses the static white versions. The animation is CSS inside the SVG and stops under reduced motion. Never recolour the logo violet.
- `assets/fonts/` (self-hosted), `assets/logos/` (client logos, WebP), `assets/video/` (case clips, MP4 plus WebP posters).
- Per page: one H1, no skipped heading levels, unique title (60 max) and description (155 max), self canonical, hreflang ar/en/x-default (x-default = Arabic), Open Graph and Twitter card, JSON-LD (Organization and WebSite on home; BreadcrumbList on inner pages; FAQPage where a FAQ shows; Article on guides, comparisons and case studies; DefinedTerm on glossary; VideoObject on case pages).

## WhatsApp
- All contact buttons open WhatsApp to +966 53 123 7257 (hero line, mid-page CTA, mobile sticky bar, contact page, footer, terms). No call buttons remain.
- Each click builds a unique code in the prefilled message: `HM-<PAGE>-<SOURCE>-<4 random>`. SOURCE is first-touch for the session: mapped utm_source (SC, TT, IG, META, GG...), ORG for search engines, AI for ChatGPT/Perplexity/Gemini/Claude, DIR otherwise.
- Without JavaScript the link still opens WhatsApp with the message, without a code.
- Sales must log the code from each chat in NASA/HubSpot so chats can be tied to paying brands.

## Speed (Lighthouse mobile, 27 Dec, re-run with the chat box on a local server: 100 for performance, best practices and SEO on 7 pages: home AR/EN, pricing, Salla, DKNY, cost guide, industries; LCP 0.8 s, CLS 0)
Do not undo: inlined CSS (no render-blocking stylesheet); self-hosted fonts with `font-display: swap` and the preloads in each page head; CSS-only motion (transform/opacity); `content-visibility: auto` on off-screen sections (not on the story band, it breaks the pinned phone); videos `preload="none"`, playing muted only when on screen; images with width and height set.

## Case study videos
H.264, 480px wide, 30 to 35 s, with WebP posters. One clip was cropped to hide a creator's phone number; one was left out because it carries TikTok's AI-generated label. Keep files and posters at the same paths (VideoObject JSON-LD points to them).

## Before public launch (content, not tech: the build can go to staging now)
| Item | Where | Owner |
|---|---|---|
| Creator consent to reuse their clips on the site | Home proof clips, case pages | Mansour / brand team |
| Case studies under the HeyMoon brand, and their figures | Case pages, home, teasers | Mansour |
| Client logo permissions (10 logos) | Logo strips, case cards | Mansour |
| Terms: lawyer review, plus campaign length and refund timing, cancellation before launch, content rights after the campaign. Company details (MoonTech Ltd, DIFC, CL8346, DIFC law) are now filled in | `/ar/terms`, `/en/terms` (box at the bottom) | BN / legal |
| Privacy policy: final text adapted from moontech.co/privacy-policy (MoonTech Ltd as controller, DIFC Data Protection Law 2020). Advise a quick legal read, mainly on adding Saudi PDPL wording for KSA visitors | `/ar/privacy`, `/en/privacy` | BN / legal |
| About and Contact: company block now shows MoonTech Ltd, info@moontech.ae, +971 4 440 3815. Street address and working hours still not published (moontech.co does not state an address) | About, Contact | Mansour / BN |
| Maison Safqa "client dashboard" and Rightbite creator pre-approval wording vs offer facts | Those case pages | BN |
| "80% of target, next phase lined up" line; Saudi advertiser licence line; Shopify status | How it works, FAQ, cost guide, Shopify page | BN |
| Market price ranges with a source | Cost guide | Content team |

## URL list
| Page | Arabic | English | Type |
|---|---|---|---|
| Home | `/` | `/en` | home |
| How it works | `/ar/how-it-works` | `/en/how-it-works` | core |
| Pricing and guarantee | `/ar/pricing` | `/en/pricing` | core |
| FAQ | `/ar/faq` | `/en/faq` | core |
| About | `/ar/about` | `/en/about` | core |
| Contact | `/ar/contact` | `/en/contact` | core |
| Privacy policy | `/ar/privacy` | `/en/privacy` | legal |
| Terms and conditions | `/ar/terms` | `/en/terms` | legal |
| Integrations | `/ar/integrations` | `/en/integrations` | hub |
| Salla | `/ar/integrations/salla` | `/en/integrations/salla` | child |
| Zid | `/ar/integrations/zid` | `/en/integrations/zid` | child |
| Shopify | `/ar/integrations/shopify` | `/en/integrations/shopify` | child |
| Magento | `/ar/integrations/magento` | `/en/integrations/magento` | child |
| Countries | `/ar/countries` | `/en/countries` | hub |
| Saudi Arabia | `/ar/countries/saudi-arabia` | `/en/countries/saudi-arabia` | child |
| the UAE | `/ar/countries/uae` | `/en/countries/uae` | child |
| Kuwait | `/ar/countries/kuwait` | `/en/countries/kuwait` | child |
| Industries | `/ar/industries` | `/en/industries` | hub |
| Fashion and abayas | `/ar/industries/fashion` | `/en/industries/fashion` | child |
| Perfume and oud | `/ar/industries/perfumes` | `/en/industries/perfumes` | child |
| Beauty and skincare | `/ar/industries/beauty` | `/en/industries/beauty` | child |
| Healthy food and meal delivery | `/ar/industries/healthy-food` | `/en/industries/healthy-food` | child |
| Case studies | `/ar/case-studies` | `/en/case-studies` | hub |
| DKNY | `/ar/case-studies/dkny` | `/en/case-studies/dkny` | case |
| Maison Safqa | `/ar/case-studies/maison-safqa` | `/en/case-studies/maison-safqa` | case |
| Rightbite | `/ar/case-studies/rightbite` | `/en/case-studies/rightbite` | case |
| Guides | `/ar/guides` | `/en/guides` | hub |
| What do influencer ads cost in Saudi Arabia? | `/ar/guides/influencer-ad-cost-saudi` | `/en/guides/influencer-ad-cost-saudi` | article |
| How to measure influencer sales | `/ar/guides/measure-influencer-sales` | `/en/guides/measure-influencer-sales` | article |
| Compare | `/ar/compare` | `/en/compare` | hub |
| HeyMoon vs a marketing agency | `/ar/compare/heymoon-vs-agency` | `/en/compare/heymoon-vs-agency` | article |
| HeyMoon vs booking creators yourself | `/ar/compare/heymoon-vs-booking-creators-directly` | `/en/compare/heymoon-vs-booking-creators-directly` | article |
| Glossary | `/ar/glossary` | `/en/glossary` | hub |
| ROAS (return on ad spend) | `/ar/glossary/roas` | `/en/glossary/roas` | term |
| UGC (user-generated content) | `/ar/glossary/ugc` | `/en/glossary/ugc` | term |
| Creator discount code | `/ar/glossary/creator-discount-code` | `/en/glossary/creator-discount-code` | term |
| Influencer marketing | `/ar/glossary/influencer-marketing` | `/en/glossary/influencer-marketing` | term |
| Conversion rate | `/ar/glossary/conversion-rate` | `/en/glossary/conversion-rate` | term |

## Adding a page
Content lives in `source/content*.py`; `python3 build.py` writes `dist/prod` and `dist/preview`; `python3 qa.py dist/prod` checks H1, titles, descriptions, hreflang, JSON-LD, links, dashes, noindex and word counts. Slugs: lowercase Latin, same in both languages, one folder per page type, never change a published slug without a 301.

## Opening the pages on your computer
- `prod/` is for the server. Its links start with `/assets/...`, so images, videos and logos only load when served from a web server at the domain root (for example `cd prod && python3 -m http.server`, then open http://localhost:8000). Double-clicking a file in `prod/` shows text without media. This is expected.
- `preview/` is the same site with relative links. Double-click `preview/index.html` (Arabic) or `preview/en.html` (English) to browse it offline with all images and videos. Do not deploy `preview/`.

## Design polish (27 Dec 2026)
Look only: the wording and HTML structure of every page are unchanged. All fixes are in the last block of `source/site.css` ("design polish"), plus two cover images: `assets/video/rightbite-1.webp` (was squashed) and `assets/video/dkny-1.webp`, both now clean frames from the same clips.

The campaign clips and the "How it works" steps sit in one phone mockup, an iPhone 18 Pro in silver drawn in CSS from Apple's published front view. No image files and no HTML changes.

## Price ladder (28 Dec 2026)
The ladder has a fourth card ("Fourth and beyond", budget chosen by the brand, target set together) and new wording, in Arabic and English, on all 32 pages that show it. Unlike the design polish, this changes copy and HTML: `b_ladder()` and the `ladder_*` texts in `source/build.py`. `llms.txt` says the same.

## Arabic wording: مؤثرين, not مشاهير (28 Dec 2026)
Team rule for all Arabic copy: مؤثرين / مؤثر in place of مشاهير / مشهور, including titles, descriptions, terms and the Arabic share image. Kept on purpose: "مو اللي مشهور" (it means "famous"), and the glossary lines that name إعلانات المشاهير as the other common term. SEO to check: search demand for each word.
