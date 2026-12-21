# gf_fav.py —— 把排好序的候选逐个「加入收藏」
# 纪律：只点「收藏」按钮；绝不碰「立即购买」「聊一聊」「我想要」。
# 每条点完都：① 回读按钮文字 ② 截图存证。任何一条异常就跳过并如实报告。
import sys, io, os, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

ITEMS = [
    ("1", "RealSense D435 ¥670",   "https://www.goofish.com/item?id=1084117656670"),
    ("2", "CoolEye D1 ¥129",       "https://www.goofish.com/item?id=925565491988"),
    ("3", "RealSense D435 ¥800带支架", "https://www.goofish.com/item?id=1089268199047"),
    ("4", "RealSense D435 ¥880两台",  "https://www.goofish.com/item?id=1093299280469"),
    ("5", "RealSense D435i ¥1080",  "https://www.goofish.com/item?id=1090877414290"),
    ("6", "Astra Pro ¥60免驱带线",   "https://www.goofish.com/item?id=1067272987866"),
    ("7", "Astra Pro ¥125带SLAM支持", "https://www.goofish.com/item?id=767962013233"),
    ("8", "海康 MV-DB1612-05H ¥900", "https://www.goofish.com/item?id=1051140266689"),
]

OUT = r"agent-browser\imgs\fav"
os.makedirs(OUT, exist_ok=True)

# 定位「收藏」按钮：文字等于 收藏/已收藏，宽度 100~200（排除导航/推荐位的窄元素）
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
        print("=" * 70)
        print(f"[{idx}] {name}\n     {url}")
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(5000)

            hits = page.evaluate(FIND)
            if not hits:
                print("     ✗ 没找到「收藏」按钮 -> 跳过")
                results.append((idx, name, "NO_BUTTON"))
                continue

            # 选最靠左的那个（收藏按钮在动作条里，推荐位的不会满足宽度条件）
            hits.sort(key=lambda d: d["x"])
            tgt = hits[0]
            print(f"     按钮: {tgt['text']!r} {tgt['w']}x{tgt['h']} @({tgt['x']},{tgt['y']})  (共 {len(hits)} 个候选)")

            if tgt["text"] == "已收藏":
                print("     = 已是收藏状态，无需再点")
                results.append((idx, name, "ALREADY"))
                page.screenshot(path=os.path.join(OUT, f"{idx}.png"))
                continue

            page.mouse.click(tgt["x"], tgt["y"])
            page.wait_for_timeout(2500)

            after = page.evaluate(FIND)
            after.sort(key=lambda d: d["x"])
            now = after[0]["text"] if after else "(读不到)"
            shot = os.path.join(OUT, f"{idx}.png")
            page.screenshot(path=shot)
            ok = (now == "已收藏")
            print(f"     点击后按钮文字 = {now!r}  ->  {'✓ 收藏成功' if ok else '✗ 未确认'}")
            results.append((idx, name, "OK" if ok else f"UNCONFIRMED:{now}"))
        except Exception as e:
            print(f"     ✗ 异常 {type(e).__name__}: {e}")
            results.append((idx, name, f"ERR:{type(e).__name__}"))

    print("\n" + "=" * 70)
    print("汇总：")
    for idx, name, st in results:
        print(f"  [{idx}] {name:28s} -> {st}")
    b.close()
