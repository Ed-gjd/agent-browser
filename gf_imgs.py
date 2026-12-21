# gf_imgs.py —— 把闲鱼商品页的图片全部抓下来（尽量取原图），外加一张整页截图
# 用法： python agent-browser\gf_imgs.py <item_url> [子目录名]
import sys
import io
import os
import re
import urllib.request

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from playwright.sync_api import sync_playwright

URL = sys.argv[1]
SUB = sys.argv[2] if len(sys.argv) > 2 else "item"
OUT = os.path.join(r"agent-browser\imgs", SUB)
os.makedirs(OUT, exist_ok=True)


def original(u):
    """alicdn 的缩略图是 原图URL + 后缀（如 _460x460q90.jpg），切掉后缀拿原图。"""
    m = re.match(r"(https?://[^\"'\s]*?\.(?:jpg|jpeg|png|webp))(_[^\"'\s]*)$", u)
    return m.group(1) if m else u


with sync_playwright() as p:
    b = p.chromium.connect_over_cdp("http://127.0.0.1:9222")
    ctx = b.contexts[0]
    page = ctx.pages[0]
    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(4000)

    # 往下滚，把懒加载的图逼出来
    for _ in range(6):
        page.mouse.wheel(0, 1200)
        page.wait_for_timeout(900)

    # 1) 先来一张整页截图（能看到缩略图排列和布局）
    shot = os.path.join(OUT, "_page.png")
    try:
        page.screenshot(path=shot, full_page=True)
        print("整页截图:", shot)
    except Exception as e:
        print("整页截图失败:", e)

    # 2) 收集所有图片 URL：DOM 里的 <img> + HTML 里出现过的 alicdn 链接
    urls = set()
    try:
        for s in page.evaluate(
            "() => Array.from(document.images).map(i => i.currentSrc || i.src)"
        ):
            if s and "alicdn" in s:
                urls.add(original(s))
    except Exception as e:
        print("读 DOM 图片失败:", e)

    html = page.content()
    for u in re.findall(r"https://[^\"'\s\\]*?alicdn\.com/[^\"'\s\\]+?\.(?:jpg|jpeg|png|webp)", html):
        urls.add(original(u))

    print(f"发现 {len(urls)} 个候选图片链接\n")

    # 3) 下载，按 URL 里的文件名排序（闲鱼的图按上传顺序编号）
    ok = 0
    for i, u in enumerate(sorted(urls), 1):
        ext = os.path.splitext(u)[1] or ".jpg"
        path = os.path.join(OUT, f"img_{i:02d}{ext}")
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=25).read()
            if len(data) < 3000:      # 太小的多半是图标/占位
                continue
            with open(path, "wb") as f:
                f.write(data)
            print(f"  {os.path.basename(path):14s} {len(data)/1024:8.1f} KB   {u[:110]}")
            ok += 1
        except Exception as e:
            print(f"  (失败 {type(e).__name__})  {u[:90]}")
    print(f"\n成功下载 {ok} 张 -> {OUT}")

    b.close()
