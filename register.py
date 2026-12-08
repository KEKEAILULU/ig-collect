# 用途: CI 上用 Playwright 打开 Instagram 注册页并填表, 截图取证 (不含验证码步骤)
import os, pathlib
from playwright.sync_api import sync_playwright

EMAIL = os.environ["IG_EMAIL"]
USERNAME = os.environ["IG_NEW_USERNAME"]
PASSWORD = os.environ["IG_NEW_PASSWORD"]
FULLNAME = os.environ.get("IG_FULLNAME", "Keke Ai")

out = pathlib.Path("artifacts"); out.mkdir(exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="en-US", viewport={"width": 1280, "height": 900})
    page = ctx.new_page()
    page.goto("https://www.instagram.com/accounts/emailsignup/",
              wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(4000)
    page.screenshot(path=str(out / "1_signup.png"), full_page=True)
    (out / "1_signup.html").write_text(page.content(), encoding="utf-8")
    print("URL after open:", page.url, flush=True)

    if page.locator("input[name='email']").count() == 0:
        print("NO SIGNUP FORM - page content saved, stopping", flush=True)
        ctx.storage_state(path=str(out / "state.json"))
        b.close()
        raise SystemExit(0)

    def fill(sel, val):
        el = page.locator(sel).first
        el.wait_for(timeout=20000)
        el.fill(val)

    fill("input[name='email']", EMAIL)
    fill("input[name='password']", PASSWORD)
    fill("input[name='username']", USERNAME)
    fill("input[name='fullname']", FULLNAME)
    page.wait_for_timeout(1000)
    page.screenshot(path=str(out / "2_filled.png"), full_page=True)

    page.locator("button[type='submit']").first.click()
    page.wait_for_timeout(10000)
    page.screenshot(path=str(out / "3_after_submit.png"), full_page=True)
    (out / "3_after_submit.html").write_text(page.content(), encoding="utf-8")
    print("URL after submit:", page.url, flush=True)
    ctx.storage_state(path=str(out / "state.json"))
    b.close()
