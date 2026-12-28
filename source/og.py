import asyncio
from playwright.async_api import async_playwright
arw=open("brand/heymoon-arabic-white.svg").read().replace('width="498.50" height="123.97"','')
enw=open("brand/heymoon-lockup-white-static.svg").read().replace('width="739.8" height="105.37"','')
css = """@font-face{font-family:G;src:url(fonts/geist.woff2)}@font-face{font-family:P;font-weight:700;src:url(fonts/plex-ar-700.woff2)}@font-face{font-family:P;font-weight:400;src:url(fonts/plex-ar-400.woff2)}
*{margin:0;box-sizing:border-box}html,body{width:1200px;height:630px;overflow:hidden}body{background:#0e0c1d;color:#fff;font-family:G,P;position:relative}
.dots{position:absolute;left:-140px;top:-160px;width:620px;height:620px;border-radius:50%;background:radial-gradient(circle,#b9a6ff 2px,transparent 2.6px) 0 0/22px 22px;-webkit-mask:radial-gradient(circle at 30% 40%,transparent 44%,#000 45%);opacity:.45}
html[dir=ltr] .dots{left:auto;right:-140px;-webkit-mask:radial-gradient(circle at 70% 40%,transparent 44%,#000 45%)}
.w{position:absolute;top:60px;bottom:60px;left:80px;right:80px;display:flex;flex-direction:column;justify-content:space-between;align-items:flex-start}
.brand svg{display:block;height:46px;width:auto} html[dir=ltr] .brand svg{height:40px}
.tag{font-size:26px;color:#c4b5fd;font-weight:700;margin-bottom:10px}
h1{font-weight:700;font-size:72px;line-height:1.25} h1 em{font-style:normal;background:linear-gradient(90deg,#c4b5fd,#a855f7);-webkit-background-clip:text;color:transparent;padding-bottom:10px;box-decoration-break:clone}
p.sub{font-size:28px;color:#cfc9ee}"""
pages = {"ar": ('rtl', arw, 'خل مبيعاتك توصل القمر', 'حملة مؤثرين في 15 ثانية.<br><em>ومبيعات مضمونة.</em>','أول حملة بـ 3,750 ريال. ما وصلت المبيعات؟ نرجّع الفرق كاش.'),
         "en": ('ltr', enw, 'Take your sales to the moon.', 'A creator campaign in 15 seconds.<br><em>And guaranteed sales.</em>','First campaign $1,000. Less in sales? We refund the difference in cash.')}
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for k,(d,brand,tag,h,sub) in pages.items():
            open("_og.html","w").write(f'<html dir="{d}" lang="{k}"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="dots"></div><div class="w"><div class="brand">{brand}</div><div><p class="tag">{tag}</p><h1>{h}</h1></div><p class="sub">{sub}</p></div></body></html>')
            pg = await b.new_page(viewport={"width":1200,"height":630})
            await pg.goto("file:///home/claude/heymoon-site/_og.html"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f"brand/heymoon-{k}.png")
        await b.close()
asyncio.run(m())
