# 用途: Actions 上搜索 .NET 11 文章, 多引擎兜底 (google -> bing -> duckduckgo), 保存 HTML 便于诊断
import html as H
import base64
import pathlib
import re
import urllib.parse

import requests

QUERIES = [
    '".NET 11" preview what is new',
    'ASP.NET Core 11 preview new features',
    'C# 15 preview new features',
]
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
out = pathlib.Path("google_out")
out.mkdir(exist_ok=True)


def google(q):
    r = requests.get("https://www.google.com/search",
                     params={"q": q, "hl": "en", "num": 20},
                     headers={"User-Agent": UA}, cookies={"CONSENT": "YES+"}, timeout=60)
    return r.text


def bing(q):
    r = requests.get("https://www.bing.com/search", params={"q": q, "setlang": "en"},
                     headers={"User-Agent": UA}, timeout=60)
    return r.text


def ddg(q):
    r = requests.post("https://html.duckduckgo.com/html/", data={"q": q},
                      headers={"User-Agent": UA}, timeout=60)
    return r.text


def clean(t):
    return H.unescape(re.sub("<[^>]+>", "", t)).strip()


def parse_google(h):
    pairs = re.findall(r'<a href="(/url\?q=[^"]+)"[^>]*>.*?<h3[^>]*>(.*?)</h3>', h, re.S)
    return [(clean(t), urllib.parse.parse_qs(urllib.parse.urlparse(l).query).get("q", [""])[0])
            for l, t in pairs]


def bing_real(href):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
    u = q.get("u", [""])[0]
    if u.startswith("a1"):
        b = u[2:]
        b += "=" * (-len(b) % 4)
        try:
            return base64.urlsafe_b64decode(b).decode("utf-8", "ignore")
        except Exception:
            return href
    return href


def parse_bing(h):
    pairs = re.findall(r'<h2><a[^>]*href="([^"]+)"[^>]*>(.*?)</a></h2>', h, re.S)
    return [(clean(t), bing_real(H.unescape(l))) for l, t in pairs]


def parse_ddg(h):
    pairs = re.findall(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', h, re.S)
    res = []
    for l, t in pairs:
        u = urllib.parse.parse_qs(urllib.parse.urlparse(l).query).get("uddg", [l])[0]
        res.append((clean(t), u))
    return res


for i, q in enumerate(QUERIES):
    results, src = [], ""
    for name, fn, parser in (("google", google, parse_google),
                             ("bing", bing, parse_bing),
                             ("ddg", ddg, parse_ddg)):
        try:
            h = fn(q)
            (out / f"q{i}_{name}.html").write_text(h, encoding="utf-8")
            results = parser(h)
            src = name
            if results:
                break
        except Exception as e:
            print(f"q{i} {name} error: {type(e).__name__} {e}", flush=True)
    with open(out / f"q{i}.md", "w", encoding="utf-8") as f:
        f.write(f"# {q}\nengine: {src} count={len(results)}\n\n")
        for t, u in results[:15]:
            f.write(f"- {t}\n  {u}\n")
    print(f"q{i}: {src} results={len(results)}", flush=True)
