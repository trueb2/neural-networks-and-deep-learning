import asyncio
from playwright.async_api import async_playwright
URL="https://web.archive.org/web/20260808075217/http://neuralnetworksanddeeplearning.com/chap4.html"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        pg=await b.new_page(viewport={"width":1400,"height":1000}, device_scale_factor=2)
        await pg.goto(URL, wait_until="networkidle", timeout=240000)
        await pg.wait_for_timeout(8000)
        await pg.add_style_tag(content="#wm-ipp-base,#wm-ipp,#donato{display:none!important}")
        info=await pg.evaluate("""()=>{const r=[];document.querySelectorAll('canvas[id]').forEach(c=>{const p=c.parentElement;const sp=p.querySelector('span[id]');if(sp)r.push([c.id,sp.id,sp.innerHTML.length])});return r}""")
        print(info)
        for cid,sid,_ in info:
            await pg.locator('#'+cid).scroll_into_view_if_needed()
            await pg.evaluate("id=>window.scrollBy(0,-150)", cid)
            await pg.wait_for_timeout(1500)
            a=await pg.locator('#'+cid).bounding_box(); s=await pg.locator('#'+sid).bounding_box()
            # span may have child canvas
            s2=await pg.evaluate("id=>{const e=document.getElementById(id);let r=e.getBoundingClientRect();let x0=r.left,y0=r.top,x1=r.right,y1=r.bottom;e.querySelectorAll('*').forEach(c=>{const q=c.getBoundingClientRect();if(q.width>0){x0=Math.min(x0,q.left);y0=Math.min(y0,q.top);x1=Math.max(x1,q.right);y1=Math.max(y1,q.bottom)}});return [x0,y0,x1,y1]}", sid)
            x0=min(a['x'],s2[0]);y0=min(a['y'],s2[1]);x1=max(a['x']+a['width'],s2[2]);y1=max(a['y']+a['height'],s2[3])
            print(cid,a,s2)
            await pg.screenshot(path=f"widgets/chap4_{cid}.png",clip={"x":x0,"y":y0,"width":x1-x0,"height":y1-y0})
        await b.close()
asyncio.run(main())
