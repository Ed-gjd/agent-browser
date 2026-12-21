# gf_fav4.py —— 收藏：激光雷达线 + Jetson 开发板线
# 纪律同 fav/fav2/fav3：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
# 每条：0) 回读标题 1) 检「已下架/已卖出」 2) 回读按钮文字 3) 点后回读 4) 截图存证
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    # ================= 激光雷达线 =================
    # --- 2D（ROS 驱动齐全，入门 2D SLAM 正路）---
    ("L1", "¥128 乐动 LD19 激光雷达",        "https://www.goofish.com/item?id=695637844061"),
    ("L2", "¥118 乐动 LD06 360度 131人想要", "https://www.goofish.com/item?id=993026195249"),
    ("L3", "¥65  乐动 LD14 激光雷达",        "https://www.goofish.com/item?id=903312321704"),
    ("L4", "¥38  YDLIDAR X2 拆机 串口 资料全", "https://www.goofish.com/item?id=1059377993388"),
    # --- 3D（真正的 3D SLAM 传感器，价格地板 ¥1500）---
    ("L5", "¥1500 速腾聚创 RS-LIDAR-16 16线(带数据盒)", "https://www.goofish.com/item?id=1056275140111"),
    ("L6", "¥1500 Livox MID-70 几乎全新",    "https://www.goofish.com/item?id=1072472654819"),

    # ================= Jetson 开发板线 =================
    # --- 现代可用板（JetPack 5/6，能跑现代 ROS2 + SLAM）---
    ("J1", "¥1200 Xavier NX 8GB 已刷JetPack5.1.3+ROS2", "https://www.goofish.com/item?id=972966556263"),
    ("J2", "¥1650 Orin Nano 4G + 256G固态",  "https://www.goofish.com/item?id=1091990532833"),
    ("J3", "¥2000 Orin Nano 8GB TE960M-A1 原装拆机", "https://www.goofish.com/item?id=1093568596412"),
    ("J4", "¥2400 Orin Nano Super 8GB 开发者套件", "https://www.goofish.com/item?id=1005695852553"),
    # --- 廉价入门（注意：EOL，仅作对比锚点）---
    ("J5", "¥300  Jetson Nano 4GB 核心板 P3448 (EOL)", "https://www.goofish.com/item?id=1090155811370"),
]

OUT = r"agent-browser\imgs\fav4"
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
        print(f"  [{idx:3s}] {name:42s} -> {st}")
    print(f"\n收藏在位: {ok}/{len(results)}")
    b.close()
