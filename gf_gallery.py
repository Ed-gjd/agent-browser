# gf_gallery.py —— 精确定位"这个商品自己的图"：按渲染尺寸+纵坐标筛，避开"为你推荐"
# 用法： python agent-browser\gf_gallery.py <item_url> [子目录名]
import sys
import io
import os

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

URL = sys.argv[1]
SUB = sys.argv[2] if len(sys.argv) > 2 else "item"
OUT = os.path.join(r"agent-browser\imgs", SUB)
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = ctx.pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(4000)
    for _ in range(6):
        page.mouse.wheel(0, 1200)
        page.wait_for_timeout(900)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(1500)

    # 找出"为你推荐"的纵坐标 —— 它以下的图都不是本商品的
    cut = page.evaluate("""() => {
        const el = Array.from(document.querySelectorAll('*'))
            .find(e => e.children.length === 0 && (e.innerText || '').trim() === '为你推荐');
        return el ? Math.round(el.getBoundingClientRect().top + window.scrollY) : 1e9;
    }""")
    print(f"'为你推荐' 出现在 y = {cut}\n")

    imgs = page.evaluate("""() => Array.from(document.images).map(i => {
        const r = i.getBoundingClientRect();
        return { src: i.currentSrc || i.src,
                 w: Math.round(r.width), h: Math.round(r.height),
                 x: Math.round(r.left), y: Math.round(r.top + window.scrollY) };
    })""")

    # 本商品图判据：在"为你推荐"之上 且 有实际显示尺寸
    mine = [d for d in imgs if d["y"] < cut and d["w"] >= 80 and d["h"] >= 80]
    mine.sort(key=lambda d: (d["y"], d["x"]))
    print(f"本商品区域内的图: {len(mine)} 张")
    for d in mine:
        print(f"  {d['w']:5d}x{d['h']:<5d} @({d['x']:5d},{d['y']:5d})  {d['src'][:118]}")

    # 把页面顶部（商品图区域）截下来
    shot = os.path.join(OUT, "_top.png")
    page.screenshot(path=shot, clip={"x": 0, "y": 0, "width": 1500,
                                     "height": min(cut + 200, 4000)})
    print(f"\n商品区截图 -> {shot}")

    b.close()
