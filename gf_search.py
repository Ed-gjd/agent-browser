# gf_search.py —— 闲鱼只读搜索：给关键词 + 价格上限，抓标题/价格/卖家/链接
# 用法： python agent-browser\gf_search.py "双目摄像头" [价格上限] [滚动轮数]
# 只读：只导航、滚动、读 DOM。不点任何按钮、不发消息、不下单。
import sys
import io
import re
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

KW = sys.argv[1] if len(sys.argv) > 1 else "双目摄像头"
CAP = float(sys.argv[2]) if len(sys.argv) > 2 else 100.0
ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
URL = "https://www.goofish.com/search?q=" + urllib.parse.quote(KW)

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = ctx.pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3500)

    # 闲鱼是长列表 + 懒加载，往下滚几屏把商品卡都逼出来
    for _ in range(ROUNDS):
        page.mouse.wheel(0, 2000)
        page.wait_for_timeout(1200)

    cards = page.query_selector_all("a[href*='item']")
    print(f"关键词: {KW}   价格上限: ¥{CAP:g}   抓到候选卡片: {len(cards)}\n")

    seen, hits = set(), []
    for a in cards:
        try:
            txt = a.inner_text()
        except Exception:
            continue
        if not txt.strip():
            continue
        # 商品卡里价格是 ¥ 开头的数字
        prices = re.findall(r"¥\s*([0-9]+(?:\.[0-9]+)?)", txt)
        if not prices:
            continue
        price = min(float(x) for x in prices)
        href = a.get_attribute("href") or ""
        if href.startswith("/"):
            href = "https://www.goofish.com" + href
        title = " ".join(txt.split())[:110]
        key = (title[:40], price)
        if key in seen:
            continue
        seen.add(key)
        hits.append((price, title, href))

    hits.sort()
    print(f"=== 全部抓到 {len(hits)} 条，按价从低到高 ===")
    for price, title, href in hits[:40]:
        flag = "  ★符合" if price <= CAP else ""
        print(f"¥{price:<8g} {title}{flag}")
        print(f"          {href}")

    under = [h for h in hits if h[0] <= CAP]
    print(f"\n=== ¥{CAP:g} 以下共 {len(under)} 条 ===")
    for price, title, href in under:
        print(f"¥{price:<8g} {title}")
        print(f"          {href}")

    b.close()   # 只断 CDP，不关浏览器
