# gf_fav3.py —— 最终清单「全部重新加」：≤¥150 / 双目+RGB-D 两线 / 排除红外人脸考勤模组 / 低价优先
# 纪律同前：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
# 每条：0) 回读标题确认是这条 1) 检「已下架」 2) 回读按钮文字 3) 截图存证
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    # ---------- 双目线（真立体，被动，零红外投射）----------
    ("S1", "¥129 CoolEye D1 双目惯性相机+IMU", "https://www.goofish.com/item?id=925565491988"),
    # ---------- RGB-D 线（结构光，ORB-SLAM RGB-D 经典机）----------
    ("R1",  "¥50  Astra Pro SM 拆机九新(8只)",    "https://www.goofish.com/item?id=843179160008"),
    ("R2",  "¥55  Astra Pro SM 拆机 功能正常",     "https://www.goofish.com/item?id=1060057581148"),
    ("R3",  "¥60  Astra Pro 全新未拆封 配件齐",     "https://www.goofish.com/item?id=1092539757663"),
    ("R4",  "¥60  Astra Pro 免驱带线带支架",        "https://www.goofish.com/item?id=1067272987866"),
    ("R5",  "¥68  奥比中光 Astra 拆机 带线",        "https://www.goofish.com/item?id=1051366009337"),
    ("R6",  "¥69  Astra Pro 全新原装未拆封 带盒",    "https://www.goofish.com/item?id=1047999038721"),
    ("R7",  "¥69  Astra Pro 批量库存 送驱动软件",    "https://www.goofish.com/item?id=822092032368"),
    ("R8",  "¥78  Astra Pro 全新 支持ROS1/2",      "https://www.goofish.com/item?id=948690678234"),
    ("R9",  "¥85  Astra Pro 全新 假一赔一百",       "https://www.goofish.com/item?id=968697127246"),
    ("R10", "¥98  乐视 LeTMC-520(=Astra Pro贴牌)", "https://www.goofish.com/item?id=1090979180554"),
    ("R11", "¥120 Astra Pro 全新 骨折价",          "https://www.goofish.com/item?id=694368152982"),
    ("R12", "¥125 Astra Pro 帮跑ORB-SLAM2/3",     "https://www.goofish.com/item?id=781207793383"),
    ("R13", "¥125 Astra Pro 带SLAM技术支持",       "https://www.goofish.com/item?id=767962013233"),
    ("R14", "¥145 DaBai Pro 双目结构光",           "https://www.goofish.com/item?id=1087077146653"),
]

OUT = r"agent-browser\imgs\fav3"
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
        print(f"  [{idx:3s}] {name:38s} -> {st}")
    print(f"\n收藏在位: {ok}/{len(results)}")
    b.close()
