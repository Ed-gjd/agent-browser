# gf_item.py —— 逐个打开闲鱼商品页，核实标题/价格/卖家/描述全文
# 用法： python agent-browser\gf_item.py <item_url> [item_url ...]
# 只读：只导航 + 读文本。不点"我想要"、不发消息、不下单。
import sys
import io
import re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

URLS = sys.argv[1:]

with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = ctx.pages[0]

    for u in URLS:
        print("=" * 78)
        print("URL:", u)
        try:
            page.goto(u, wait_until="domcontentloaded", timeout=45000)
            page.wait_for_timeout(4000)
            title = page.title()
            body = page.inner_text("body")
            body = re.sub(r"\n{2,}", "\n", body)
            print("页面标题:", title)
            # 商品页正文很杂，只截前面一段（价格/成色/描述都在里面）
            print("--- 正文前 1200 字 ---")
            print(body[:1200])
        except Exception as e:
            print("打开失败:", type(e).__name__, e)
        print()

    b.close()   # 只断 CDP，不关浏览器
