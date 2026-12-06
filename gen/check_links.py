"""Check every local link on the site (href, src, poster and the guides' data-bg strips):
the file exists, and the #anchor exists in it.
External links (http, mailto) are not fetched. Exit code 1 if anything is broken.
Usage: python3 gen/check_links.py site
"""
import html
import pathlib
import re
import sys
from urllib.parse import unquote, urlsplit

SITE = pathlib.Path(sys.argv[1]).resolve()
ATTR = re.compile(r'\b(?:href|src|poster|data-bg)="([^"]*)"')
IDS = re.compile(r'\bid="([^"]+)"')
SKIP = ("http:", "https:", "mailto:", "data:", "javascript:", "tel:")

ids = {}
def ids_of(path):
    if path not in ids:
        ids[path] = set(IDS.findall(path.read_text(encoding="utf-8")))
    return ids[path]

broken, checked = [], 0
for page in sorted(SITE.rglob("*.html")):
    for raw in ATTR.findall(page.read_text(encoding="utf-8")):
        link = html.unescape(raw).strip()
        # skip external links and pieces of JavaScript that build a link at runtime
        if not link or link.startswith(SKIP) or "'" in link or "+" in link:
            continue
        parts = urlsplit(link)
        if parts.path.startswith("/"):
            target = SITE / unquote(parts.path).lstrip("/")
        elif parts.path:
            target = page.parent / unquote(parts.path)
        else:
            target = page
        if target.is_dir():
            target = target / "index.html"
        checked += 1
        rel = page.relative_to(SITE)
        if not target.exists():
            broken.append(f"{rel}: {link} (no such file)")
        elif parts.fragment and target.suffix == ".html" and parts.fragment not in ids_of(target):
            broken.append(f"{rel}: {link} (no such anchor)")

print(f"{checked} local links checked, {len(broken)} broken")
for b in broken:
    print("  " + b)
sys.exit(1 if broken else 0)
