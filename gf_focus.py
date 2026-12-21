# gf_focus.py —— 把 agent Chrome 窗口顶到最前 + 导航到指定商品页，便于肉眼确认脚本在动
# 纪律：只导航 + 截图；不点任何按钮。
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else "https://www.goofish.com/item?id=1076254352342"
OUT = r"agent-browser\imgs\fav5\_focus.png"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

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
    print("原页面:", page.url)
    page.bring_to_front()          # 把窗口抬到最前
    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(4000)
    print("现页面:", page.url)
    print("标题  :", page.title())
    page.screenshot(path=OUT)
    print("截图  ->", OUT)
    b.close()
