# 用途: CI 上用 Playwright(移动 UA) 探测 Instagram 注册入口并截图取证
import os, pathlib
from playwright.sync_api import sync_playwright

out = pathlib.Path("artifacts"); out.mkdir(exist_ok=True)
UA = ("Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="en-US", user_agent=UA,
                        viewport={"width": 412, "height": 915},
                        is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto("https://www.instagram.com/", wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(5000)
    page.screenshot(path=str(out / "m1_home.png"), full_page=True)
    (out / "m1_home.html").write_text(page.content(), encoding="utf-8")
    print("home URL:", page.url, flush=True)

    clicked = "none"
    for sel in ["text=Create new account", "a[href*='emailsignup']", "text=Sign up"]:
        loc = page.locator(sel).first
        if loc.count():
            loc.click()
            page.wait_for_timeout(6000)
            clicked = sel
            break
    page.screenshot(path=str(out / "m2_signup.png"), full_page=True)
    (out / "m2_signup.html").write_text(page.content(), encoding="utf-8")
    print("clicked:", clicked, flush=True)
    print("signup URL:", page.url, flush=True)
    b.close()
