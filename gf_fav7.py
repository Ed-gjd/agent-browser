# gf_fav7.py —— 第七轮收藏：电脑 USB 摄像头一批（单价 ≤¥50）
# 纪律同前：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
# 已排除：WiFi/IP 监控摄像头（不是电脑摄像头）、有已知缺陷的（如 C270 开图白屏 20 秒）
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    # ---- A. 拿来干活的：Linux 支持 + 手动对焦 + 模块化 ----
    ("C1", "¥25  OV2710 USB摄像头模组 107°小畸变/Linux/库存2000只", "https://www.goofish.com/item?id=1058711049585"),
    # ---- B. 品牌现货，免驱即用 ----
    ("C2", "¥30  罗技 C110 全新未拆封 带麦免驱",  "https://www.goofish.com/item?id=1067901726681"),
    ("C3", "¥28  罗技 C210 带麦免驱即插即用",     "https://www.goofish.com/item?id=1072127625957"),
    # ---- C. 白菜 1080P 走量款 ----
    ("C4", "¥16  全新1080P USB 自动对焦 带麦克风", "https://www.goofish.com/item?id=1065436760398"),
    ("C5", "¥23  九目1080P 免驱 库存清仓",        "https://www.goofish.com/item?id=1066760520686"),
    ("C6", "¥19  全新包邮1080P 线长1.5米",        "https://www.goofish.com/item?id=1078045549000"),
    # ---- D. 特殊发现：RGB-D 线，比之前收藏的都便宜 ----
    ("C7", "¥35  奥比中光 Astra Pro 3D体感摄像头", "https://www.goofish.com/item?id=1073998845801"),
]

OUT = r"agent-browser\imgs\fav7"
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
        print(f"  [{idx:3s}] {name:50s} -> {st}")
    print(f"\n收藏在位: {ok}/{len(results)}")
    b.close()
