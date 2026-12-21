# gf_fav_probe.py —— 只探不点：看闲鱼商品页「收藏」按钮的真实结构（标签/类名/坐标）
# 目的：在真正点击前确认选择器，避免误点「立即购买」「聊一聊」
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://www.goofish.com/item?id=1084117656670"

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = None
    for pg in ctx.pages:
        if "goofish.com" in pg.url:
            page = pg
            break
    if page is None:
        page = ctx.pages[0]

    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(5000)
    print("URL :", page.url)
    print("标题:", page.title())

    # 找出所有「文字里含 收藏」的元素，按尺寸过滤掉导航/推荐位
    info = page.evaluate("""() => {
        const out = [];
        document.querySelectorAll('*').forEach(e => {
            const t = (e.innerText || '').trim();
            if (t === '收藏' || t === '已收藏' || t.startsWith('收藏') && t.length <= 6) {
                const r = e.getBoundingClientRect();
                if (r.width > 0 && r.height > 0 && r.width < 400) {
                    out.push({
                        tag: e.tagName, cls: (e.className || '').toString().slice(0, 90),
                        text: t, x: Math.round(r.left), y: Math.round(r.top),
                        w: Math.round(r.width), h: Math.round(r.height),
                        kids: e.children.length
                    });
                }
            }
        });
        return out;
    }""")
    print(f"\n含「收藏」字样的候选元素: {len(info)} 个")
    for d in info:
        print(f"  <{d['tag']}> {d['text']!r} {d['w']}x{d['h']} @({d['x']},{d['y']}) kids={d['kids']}")
        print(f"      class={d['cls']}")

    # 顺便看「立即购买 / 聊一聊」在哪，确认收藏按钮跟它们的关系
    acts = page.evaluate("""() => {
        const out = [];
        ['立即购买','聊一聊','我想要'].forEach(t => {
            document.querySelectorAll('*').forEach(e => {
                if ((e.innerText||'').trim() === t) {
                    const r = e.getBoundingClientRect();
                    if (r.width>0 && r.height>0 && r.width<400)
                        out.push({t, x:Math.round(r.left), y:Math.round(r.top), w:Math.round(r.width)});
                }
            });
        });
        return out;
    }""")
    print("\n邻近动作按钮（用于对照坐标）:")
    for d in acts[:8]:
        print(f"  {d['t']} @({d['x']},{d['y']}) w={d['w']}")

    page.screenshot(path=r"agent-browser\imgs\_fav_probe.png")
    print("\n截图 -> agent-browser\\imgs\\_fav_probe.png")
    b.close()
