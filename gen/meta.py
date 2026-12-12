"""Head tags for every page: description, link preview (Open Graph), favicon, canonical address,
and the easter eggs script (egg.js).
The description is the page's own lead paragraph (the first <p> after the <h1>), cut to about 200 characters.
Idempotent: the block sits between <!--meta--> and <!--/meta--> right after <title> and is rebuilt on every run.
Run it last, after any generator: python3 gen/meta.py site/*.html
"""
import html
import pathlib
import re
import sys

BASE = "https://alex-menshikov-qa.github.io/"
SITE_NAME = "Alexander Menshikov QA"
BLOCK = re.compile(r"<!--meta-->.*?<!--/meta-->", re.S)
# 404.html is served at any missing address, so its links must not depend on the folder.
FIXED = {"404.html": "Our autopilots searched every sector. This page isn't in any of them."}


def text(fragment):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def description(page, name):
    if name in FIXED:
        return FIXED[name]
    m = re.search(r"<h1[^>]*>.*?</h1>\s*(?:<[^>]+>\s*)*?<p[^>]*>(.*?)</p>", page, re.S)
    d = text(m.group(1)) if m else ""
    if len(d) > 200:
        # prefer whole sentences (up to 260 characters), so a preview does not stop mid-name
        ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", d[:261])]
        if ends and ends[-1] >= 120:
            d = d[:ends[-1]]
        else:
            d = d[:200].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return d


def apply(page, name):
    page = BLOCK.sub("", page)
    title = text(re.search(r"<title>(.*?)</title>", page, re.S).group(1))
    og_title = title if name == "index.html" else f"{title} · {SITE_NAME}"
    url = BASE if name == "index.html" else BASE + name
    esc = lambda s: html.escape(s, quote=True)
    tags = [
        f'<meta name="description" content="{esc(description(page, name))}">',
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{SITE_NAME}">',
        f'<meta property="og:title" content="{esc(og_title)}">',
        f'<meta property="og:description" content="{esc(description(page, name))}">',
        f'<meta property="og:image" content="{BASE}thumb.png">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<script src="/egg.js" defer></script>',
    ]
    if name != "404.html":
        tags += [f'<meta property="og:url" content="{url}">', f'<link rel="canonical" href="{url}">']
    block = "<!--meta-->" + "".join(tags) + "<!--/meta-->"
    return re.sub(r"(</title>)", lambda m: m.group(1) + block, page, count=1)


if __name__ == "__main__":
    for f in map(pathlib.Path, sys.argv[1:]):
        f.write_text(apply(f.read_text(encoding="utf-8"), f.name), encoding="utf-8")
        print("meta", f.name)
