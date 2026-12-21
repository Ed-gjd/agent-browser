# gf_fav5.py —— 第五轮收藏：激光雷达线收紧到 ≤¥300 的「真·扫描式可建图」补货
# 纪律同前：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
# 排除：单点 TOF 测距模块（不能建图）、剪线/不包好坏赌博货（见报告）
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    ("L7",  "¥99  思岚 RPLIDAR A1M8-R4 全新库存机 有200个", "https://www.goofish.com/item?id=1076254352342"),
    ("L8",  "¥156 乐动 STL-19P dToF 360° ±10mm 5000Hz",  "https://www.goofish.com/item?id=1090459614389"),
    ("L9",  "¥250 奥比中光 lidar dToF 单线 12m ROS1/2",    "https://www.goofish.com/item?id=1085681905476"),
    ("L10", "¥135 YB27-25CE 25m 270° 以太网 AGV雷达",       "https://www.goofish.com/item?id=1074389075830"),
]

OUT = r"agent-browser\imgs\fav5"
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

META = """() => {
    const t = (document.title || '').slice(0, 60);
    const b = (document.body.innerText || '').replace(/\\s+/g, ' ').slice(0, 400);
    return {title: t, head: b};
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
        print("=" * 74)
        print(f"[{idx}] {name}\n      {url}")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(5000)
            meta = page.evaluate(META)
            print(f"      标题: {meta['title']}")
            if ("已下架" in meta["head"]) or ("已卖出" in meta["head"]) or ("宝贝已下架" in meta["head"]):
                print("      ✗ 已下架/已卖出 -> 跳过")
                results.append((idx, name, "DELISTED"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            hits = page.evaluate(FIND)
            if not hits:
                print("      ✗ 无「收藏」按钮 -> 跳过")
                results.append((idx, name, "NO_BUTTON"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            hits.sort(key=lambda d: d["x"])
            tgt = hits[0]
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

    print("\n" + "=" * 74)
    print("汇总：")
    ok = sum(1 for _,_,s in results if s in ("OK","ALREADY"))
    for idx, name, st in results:
        print(f"  [{idx:3s}] {name:46s} -> {st}")
    print(f"\n收藏在位: {ok}/{len(results)}")
    b.close()
