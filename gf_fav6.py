# gf_fav6.py —— 第六轮收藏：3D 雷达最低价 3 条 +（附）唯一实测过的低价 3D + RK3588 开发板
# 纪律同前：只点「收藏」；绝不碰「立即购买」「聊一聊」「我想要」。
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    # ---------- 3D 雷达：价格最低的 3 条 ----------
    ("D1", "¥150 速腾 RS-Bpearl V2 16线3D 拆机 17个",   "https://www.goofish.com/item?id=1081962879834"),
    ("D2", "¥160 速腾 RS-Bpearl 16线补盲 剪线不包好坏",  "https://www.goofish.com/item?id=1084959812537"),
    ("D3", "¥450 禾赛 Pandar40p 40线3D 拆车件(无配件)",  "https://www.goofish.com/item?id=956217665956"),
    # ---------- 附：唯一「已实测功能正常」的低价 3D ----------
    ("D4", "¥600 Velodyne VLP-16 已完整实测正常",       "https://www.goofish.com/item?id=1079718091359"),
    # ---------- RK3588 开发板 ----------
    ("K1", "¥780 风火轮 youyeetoo R1 V3.0 8+64G 官网资料齐全", "https://www.goofish.com/item?id=1086412382985"),
]

OUT = r"agent-browser\imgs\fav6"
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
