import sys, asyncio, json
from playwright.async_api import async_playwright
TS="20260808075217"
DIVS=["sigmoid_graph","step_graph","polynomial_fit","linear_fit","wide_gaussian","narrow_gaussian","tanh","relu"]
async def main(chaps):
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
        pg=await b.new_page(viewport={"width":1400,"height":1000}, device_scale_factor=2)
        report={}
        for ch in chaps:
            url=f"https://web.archive.org/web/{TS}/http://neuralnetworksanddeeplearning.com/{ch}.html"
            for attempt in range(3):
                try:
                    await pg.goto(url, wait_until="networkidle", timeout=180000); break
                except Exception as e:
                    print("retry",ch,e); await asyncio.sleep(10)
            await pg.wait_for_timeout(8000)
            # hide wayback toolbar
            await pg.add_style_tag(content="#wm-ipp-base,#wm-ipp,#donato{display:none!important}")
            ids=await pg.evaluate("""(divs)=>{const r=[];document.querySelectorAll('canvas[id], video[id]').forEach(e=>r.push(e.id));divs.forEach(d=>{if(document.getElementById(d))r.push(d)});if(document.getElementById('slider1'))r.push('__softmax');return r}""", DIVS)
            report[ch]=[]
            for i in ids:
                if i.startswith('smG'): continue
                sel = "table:has(#slider1)" if i=='__softmax' else f"#{i}"
                el=pg.locator(sel).first
                try:
                    await el.scroll_into_view_if_needed(timeout=10000)
                    await pg.wait_for_timeout(700)
                    bb=await el.bounding_box()
                    name=f"{ch}_{i.strip('_')}.png"
                    await el.screenshot(path=f"widgets/{name}", timeout=20000)
                    report[ch].append([i,name,bb])
                    print(ch,i,bb,flush=True)
                except Exception as e:
                    print("fail",ch,i,e,flush=True)
        json.dump(report,open(f"widgets/report_{'_'.join(chaps)}.json","w"),indent=1)
        await b.close()
asyncio.run(main(sys.argv[1:]))
