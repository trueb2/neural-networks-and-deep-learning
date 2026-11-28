import sys, asyncio
from playwright.async_api import async_playwright
async def main(ch, ids):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1400,"height":1000}, device_scale_factor=2)
        await pg.goto(f"https://web.archive.org/web/20260808075217/http://neuralnetworksanddeeplearning.com/{ch}.html", wait_until="networkidle", timeout=240000)
        await pg.wait_for_timeout(8000)
        await pg.add_style_tag(content="#wm-ipp-base,#wm-ipp,#donato{display:none!important}")
        for i in ids:
            el=pg.locator('#'+i).first
            await el.scroll_into_view_if_needed(); await pg.wait_for_timeout(800)
            print(i, await el.bounding_box())
            await el.screenshot(path=f"widgets/{ch}_{i}.png")
        await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2:]))
