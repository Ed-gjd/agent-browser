# gf_pre.py —— 只读体检：CDP 挂上闲鱼，确认「我在哪 / 登录没登录 / 有没有被反自动化」
# 不点按钮、不填表、不发消息。以截图为准（铁律：判定生效与否看截图，不看 DOM 查询）。
import sys, io, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

OUT = r"agent-browser\imgs"
os.makedirs(OUT, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    # 找到闲鱼那个 tab（不是 chrome:// 或 xdomain frame）
    page = None
    for pg in ctx.pages:
        if "goofish.com" in pg.url:
            page = pg
            break
    if page is None:
        page = ctx.pages[0]
    print("当前 URL :", page.url)
    print("标题     :", page.title())
    print()
    try:
        print("navigator.webdriver =", page.evaluate("navigator.webdriver"), " <-- False 才好")
    except Exception as e:
        print("webdriver 读不到:", e)
    try:
        print("cookies 数量 =", len(ctx.cookies()))
    except Exception as e:
        print("cookies 读不到:", e)

    body = ""
    try:
        body = page.inner_text("body")
    except Exception as e:
        print("正文读不到:", e)

    # 登录态判据：出现「登录」入口 = 未登录；出现「消息/我的/发布」等 = 已登录
    flat = " ".join(body.split())
    signs_out = [s for s in ["请登录", "登录/注册", "立即登录", "扫码登录"] if s in flat]
    signs_in = [s for s in ["发布", "消息", "我的闲鱼", "退出登录", "卖家中心"] if s in flat]
    print("未登录信号:", signs_out if signs_out else "（无）")
    print("已登录信号:", signs_in if signs_in else "（无）")
    print()
    print("--- 页面正文前 500 字 ---")
    print(flat[:500])

    shot = os.path.join(OUT, "_preflight.png")
    try:
        page.screenshot(path=shot)
        print("\n截图 ->", shot)
    except Exception as e:
        print("截图失败:", e)
    b.close()   # 只断 CDP，不关浏览器
