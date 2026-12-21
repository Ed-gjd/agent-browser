# probe_gf.py —— 只读体检：CDP 挂上闲鱼后，看自动化指纹和登录状态
# 不点任何按钮、不填任何表单，只读。
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = ctx.pages[0]
    print("URL   :", page.url)
    print("Title :", page.title())
    print()
    try:
        wd = page.evaluate("navigator.webdriver")
        print("navigator.webdriver =", wd, "  <-- False 才好")
    except Exception as e:
        print("evaluate 失败:", e)
    try:
        ua = page.evaluate("navigator.userAgent")
        print("userAgent 含 Headless =", "Headless" in ua)
    except Exception:
        pass
    try:
        print("cookies 数量 =", len(ctx.cookies()))
    except Exception as e:
        print("cookies 读不到:", e)
    print()
    print("--- 页面可见文字前 700 字 ---")
    try:
        print(page.inner_text("body")[:700])
    except Exception as e:
        print("读不到文字:", e)
    # 不关闭浏览器！CDP 连接断开不会关掉 Chrome
    b.close()
