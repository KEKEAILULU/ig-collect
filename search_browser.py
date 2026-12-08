# 用途: Actions 上用 Chromium 打开 Google 搜索并提取结果, 失败自动回退 Bing
import pathlib
import urllib.parse

from playwright.sync_api import sync_playwright

QUERIES = [
    ".NET 11 what's new",
    ".NET 11 ASP.NET Core new features",
    "C# 15 new features .NET 11",
]
out = pathlib.Path("google_out")
out.mkdir(exist_ok=True)

EXTRACT = """() => {
  const out = [];
  document.querySelectorAll('a h3').forEach(h => {
    const a = h.closest('a');
    out.push({title: h.innerText, href: a ? a.href : ''});
  });
  return out;
}"""

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(
        locale="en-US",
        user_agent=("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"),
        viewport={"width": 1366, "height": 900},
    )
    page = ctx.new_page()
    for i, q in enumerate(QUERIES):
        src, items = "google", []
        try:
            page.goto("https://www.google.com/search?q=" + urllib.parse.quote(q) + "&hl=en",
                      wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)
            items = page.evaluate(EXTRACT)
            if not items:
                raise RuntimeError("no google results parsed")
        except Exception as e:
            src = f"bing (google failed: {e})"
            page.goto("https://www.bing.com/search?q=" + urllib.parse.quote(q),
                      wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(5000)
            items = page.evaluate(EXTRACT)
        page.screenshot(path=str(out / f"q{i}.png"), full_page=False)
        with open(out / f"q{i}.md", "w", encoding="utf-8") as f:
            f.write(f"# {q}\nengine: {src}\n\n")
            for it in items:
                f.write(f"- {it['title']}\n  {it['href']}\n")
        print(f"q{i}: {src} results={len(items)}", flush=True)
    b.close()
