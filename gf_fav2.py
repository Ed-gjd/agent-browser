# gf_fav2.py —— 第二轮收藏：按「≤¥100 + 靠谱 + 低价优先」重排后的名单
# 纪律同第一轮：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
# 每条：① 回读按钮文字 ② 截图存证。异常一律如实报告，不猜。
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    ("A1", "¥50 Astra Pro SM 拆机九新(8只)",     "https://www.goofish.com/item?id=843179160008"),
    ("A2", "¥55 Astra Pro SM 拆机 功能正常",      "https://www.goofish.com/item?id=1060057581148"),
    ("A3", "¥60 Astra Pro 全新未拆封 配件齐",      "https://www.goofish.com/item?id=1092539757663"),
    ("A4", "¥60 Astra Pro 免驱带线带支架(已收藏)",  "https://www.goofish.com/item?id=1067272987866"),
    ("A5", "¥69 Astra Pro 全新原装未拆封 带盒",     "https://www.goofish.com/item?id=1047999038721"),
    ("A6", "¥69 Astra Pro 批量库存 送驱动软件",     "https://www.goofish.com/item?id=822092032368"),
    ("A7", "¥78 Astra Pro 全新未拆封 支持ROS1/2",  "https://www.goofish.com/item?id=948690678234"),
    ("A8", "¥85 Astra Pro 全新未拆封 假一赔一百",   "https://www.goofish.com/item?id=968697127246"),
    ("B1", "¥129 CoolEye D1 真双目+IMU(已收藏)",   "https://www.goofish.com/item?id=925565491988"),
]

OUT = r"agent-browser\imgs\fav2"
os.makedirs(OUT, exist_ok=True)

FIND = """() => {
    const hits = [];
    document.querySelectorAll('div,button,span,a').forEach(e => {
        const t = (e.innerText || '').trim();
        if (t !== '收藏' && t !== '已收藏') return;
        const r = e.getBoundingClientRect();
        if (r.width >= 100 && r.width <= 220 && r.height >= 30 && r.height <= 80) {
            hits.push({text: t, x: Math.round(r.left + r.width/2),
                       y: Math.round(r.top + r.height/2),
                       w: Math.round(r.width), h: Math.round(r.height)});
        }
    });
    return hits;
}"""

# 顺便读一眼标题+价格，确认「页面就是我以为的那条」（防止 id 串了）
META = """() => {
    const t = (document.title || '').slice(0, 70);
    const b = (document.body.innerText || '').split('\\n').slice(0, 40).join(' | ');
    return {title: t, head: b.slice(0, 300)};
}"""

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

    results = []
    for idx, name, url in ITEMS:
        print("=" * 72)
        print(f"[{idx}] {name}\n      {url}")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(5000)

            meta = page.evaluate(META)
            print(f"      标题: {meta['title']}")
            dead = "已下架" in meta["head"] or "已卖出" in meta["head"]
            if dead:
                print("      ✗ 页面含『已下架/已卖出』-> 跳过")
                results.append((idx, name, "DELISTED"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            hits = page.evaluate(FIND)
            if not hits:
                print("      ✗ 没找到「收藏」按钮 -> 跳过")
                results.append((idx, name, "NO_BUTTON"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            hits.sort(key=lambda d: d["x"])
            tgt = hits[0]
            print(f"      按钮: {tgt['text']!r} {tgt['w']}x{tgt['h']} @({tgt['x']},{tgt['y']})")
            if tgt["text"] == "已收藏":
                print("      = 已是收藏状态")
                results.append((idx, name, "ALREADY"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            page.mouse.click(tgt["x"], tgt["y"])
            page.wait_for_timeout(2500)
            after = page.evaluate(FIND)
            after.sort(key=lambda d: d["x"])
            now = after[0]["text"] if after else "(读不到)"
            page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
            ok = (now == "已收藏")
            print(f"      点击后 = {now!r} -> {'✓ 收藏成功' if ok else '✗ 未确认'}")
            results.append((idx, name, "OK" if ok else f"UNCONFIRMED:{now}"))
        except Exception as e:
            print(f"      ✗ 异常 {type(e).__name__}: {e}")
            results.append((idx, name, f"ERR:{type(e).__name__}"))

    print("\n" + "=" * 72)
    print("汇总：")
    for idx, name, st in results:
        print(f"  [{idx}] {name:36s} -> {st}")
    b.close()
