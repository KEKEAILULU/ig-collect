# 用途: 在 GitHub Actions 服务器上请求 Google 搜索 .NET 11 文章, 提取标题+链接
import html as htmlmod
import pathlib
import re

import requests

QUERIES = [
    ".NET 11 what's new",
    ".NET 11 ASP.NET Core new features",
    "C# 15 new features .NET 11",
]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
out = pathlib.Path("google_out")
out.mkdir(exist_ok=True)

for i, q in enumerate(QUERIES):
    try:
        r = requests.get("https://www.google.com/search",
                         params={"q": q, "hl": "en", "num": 20, "gbv": "1"},
                         headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"},
                         cookies={"CONSENT": "YES+"}, timeout=60)
        status, body = r.status_code, r.text
    except Exception as e:
        status, body = f"ERR {type(e).__name__}", str(e)
    (out / f"q{i}.html").write_text(body, encoding="utf-8")
    links = re.findall(r'href="/url\?q=(https?://[^&"]+)', body)
    titles = re.findall(r"<h3[^>]*>(.*?)</h3>", body, re.S)
    with open(out / f"q{i}.md", "w", encoding="utf-8") as f:
        f.write(f"# {q}\nstatus: {status}\n\n")
        seen = set()
        for t, l in zip(titles, links):
            t = htmlmod.unescape(re.sub("<[^>]+>", "", t)).strip()
            if l in seen:
                continue
            seen.add(l)
            f.write(f"- {t}\n  {l}\n")
        if not titles:
            f.write(f"(no results parsed) html length: {len(body)}\n")
    print(f"q{i}: status={status} titles={len(titles)} links={len(links)}", flush=True)
