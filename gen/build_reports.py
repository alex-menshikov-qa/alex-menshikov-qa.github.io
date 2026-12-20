"""Bug-report page for the portfolio site, built from docs/bug-reports/*.md of the stand repo.

Usage: python3 build_reports.py <stand repo> <site dir>
Writes <site dir>/bug-reports.html and copies the screenshots to <site dir>/img/.
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); from topbar import inject, strip
import html
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import markdown

REPO = Path(sys.argv[1])
SITE = Path(sys.argv[2])
DOCS = REPO / "docs/bug-reports"
GH = "https://github.com/alex-menshikov-qa/space-shuttle-qa-stand"

AREAS = [
    ("status", "web-order-status.md", "Order status page", "Check List Web", "check-list-web.html"),
    ("form", "web-order-form.md", "Order form", [("Mind Map", "mind-map.html"), ("Field Validation", "field-validation.html")], None),
    ("api", "api.md", "API", "Check List API", "check-list-api.html"),
    ("mobile", "mobile.md", "Mobile app", "Test Cases Mobile", "test-cases-mobile.html"),
]
PRIO = ["Blocker", "Critical", "High", "Medium", "Low", "Trivial"]

# ---------- seeded / not seeded, from docs/defects.md (README before PR #27) ----------
_defects = REPO / "docs" / "defects.md"
readme = (_defects if _defects.exists() else REPO / "README.md").read_text(encoding="utf-8")
flag_of = {}
for line in readme.splitlines():
    m = re.match(r"\| `(BUG_[A-Z0-9_]+)` \| (.*?) \|", line)
    if not m:
        continue
    flag, origin = m.groups()
    for a, b in re.findall(r"SSI-(\d+)(?:…SSI-(\d+))?", origin):
        for n in range(int(a), int(b or a) + 1):
            flag_of[n] = flag
not_seeded = {}
# the heading is "## Not seeded" since PR #29 (it was "### Not seeded" before)
ns = re.split(r"^#{2,3} Not seeded\s*$", readme, maxsplit=1, flags=re.M)[1]
ns = re.split(r"^#{2,3} ", ns, maxsplit=1, flags=re.M)[0]
for line in ns.splitlines():
    m = re.match(r"\| \[SSI-(\d+)(?:…SSI-(\d+))?\]\(.*?\) \| .*? \| (.*) \|$", line)
    if m:
        a, b, why = m.groups()
        for n in range(int(a), int(b or a) + 1):
            not_seeded[n] = why


_TAGS = {"a", "br", "img", "details", "summary", "sub", "sup", "kbd", "figure", "figcaption", "b", "i", "em", "strong", "code", "u"}
def escape_stray_tags(text):
    """Turn <placeholder> outside code into &lt;placeholder&gt; so the browser shows it instead of eating it."""
    out = []
    for block in re.split(r"(```.*?```)", text, flags=re.S):
        if block.startswith("```"):
            out.append(block); continue
        parts = re.split(r"(`[^`\n]*`)", block)
        for i, part in enumerate(parts):
            if i % 2 == 0:
                part = re.sub(r"<(/?)([A-Za-z][^<>]*)>",
                              lambda m: m.group(0) if m.group(2).split()[0].lower().rstrip("/") in _TAGS
                              else "&lt;" + m.group(1) + m.group(2) + "&gt;", part)
            out.append(part)
    return "".join(out)

# ---------- reports ----------
md = markdown.Markdown(extensions=["fenced_code", "tables"])
reports = []
for key, fname, area, case, case_href in AREAS:
    text = (DOCS / fname).read_text(encoding="utf-8")
    parts = re.split(r'<a id="ssi-(\d+)"></a>\s*', text)[1:]
    for num, chunk in zip(parts[0::2], parts[1::2]):
        n = int(num)
        chunk = chunk.split("\n---", 1)[0].strip()
        head, rest = chunk.split("\n", 1)
        title = re.match(r"## SSI-\d+: (.*)", head).group(1).strip()
        meta = {}
        body_lines = []
        for line in rest.strip().splitlines():
            m = re.match(r"\| \*\*(.+?)\*\* \| (.*) \|$", line)
            if m:
                meta[m.group(1)] = m.group(2)
            elif line.startswith("| |") or line.startswith("|---"):
                continue
            else:
                body_lines.append(line)
        body = "\n".join(body_lines).strip()
        md.reset()
        body_html = md.convert(escape_stray_tags(body))
        imgs = re.findall(r'src="img/([^"]+)"', body_html)
        def _orig(m):
            what = m.group(1).strip().rstrip(".")
            what = what[0].lower() + what[1:]
            return f'<p class="att-orig"><strong>Attachments.</strong> Attached to the original report and not published here: {what}.</p>'
        body_html = re.sub(r"<p><strong>Attachments\.</strong> (?!<img)(.+?)</p>", _orig, body_html)
        body_html = re.sub(r'<p><img alt="([^"]*)" src="(img/[^"]+)" ?/?></p>',
                           r'<figure><a href="\2" target="_blank" rel="noopener"><img src="\2" alt="\1" loading="lazy"></a><figcaption>\1</figcaption></figure>',
                           body_html)
        reports.append({"n": n, "title": title, "prio": meta.get("Priority", ""), "area": key, "area_name": area,
                        "where": meta.get("Area", ""), "env": meta.get("Environment", ""), "body": body_html,
                        "imgs": imgs, "flag": flag_of.get(n), "why": not_seeded.get(n)})

assert len(reports) == 98, len(reports)
assert len({r["n"] for r in reports}) == 98
seeded = [r for r in reports if r["flag"]]
assert len(seeded) == 78, len(seeded)
for r in reports:
    assert r["flag"] or r["why"], r["n"]
    assert r["prio"] in PRIO, (r["n"], r["prio"])
imgs = sorted({i for r in reports for i in r["imgs"]})
(SITE / "img").mkdir(exist_ok=True)
for i in imgs:
    shutil.copy(DOCS / "img" / i, SITE / "img" / i)

prio_count = Counter(r["prio"] for r in reports)
area_count = Counter(r["area"] for r in reports)


def inline(s):
    s = html.escape(s, quote=False)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


# ---------- page ----------
src = (SITE / "check-list-web.html").read_text(encoding="utf-8")
head = src[:src.index("</head>")]
head = re.sub(r"<title>.*?</title>", "<title>Bug Reports</title>", head)

CSS = """
<style>
:root{--p-blocker:#7a1020;--p-critical:#c4321f;--p-high:#a7590d;--p-medium:#89680d;--p-low:#3f6fb0;--p-trivial:#6b7886}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--p-blocker:#ff8fa3;--p-critical:#ff8a7d;--p-high:#ffb36b;--p-medium:#e9c46a;--p-low:#8fb8ff;--p-trivial:#a7b3c0}}
:root[data-theme="dark"]{--p-blocker:#ff8fa3;--p-critical:#ff8a7d;--p-high:#ffb36b;--p-medium:#e9c46a;--p-low:#8fb8ff;--p-trivial:#a7b3c0}
.filters{position:sticky;top:env(safe-area-inset-top,0px);z-index:5;background:var(--bg);padding:12px 0;display:grid;gap:10px;border-bottom:1px solid var(--line)}
.frow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.frow .lbl{font:600 11px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-right:4px;min-width:64px}
.fbtn{font:600 13px var(--body);color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:5px 12px;cursor:pointer;display:inline-flex;gap:6px;align-items:center}
.fbtn .c{font:12px var(--mono);color:var(--muted)}
.fbtn[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.fbtn[aria-pressed="true"] .c{color:inherit;opacity:.8}
.fbtn .pd{width:8px;height:8px;border-radius:50%;background:var(--pc)}
.search{flex:1 1 220px;min-width:0;font:15px var(--body);color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:7px 12px}
.search:focus{outline:2px solid var(--accent);outline-offset:1px}
.shown{font:13px var(--mono);color:var(--muted);margin-left:auto}
.group{margin-top:34px}
.group>header{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;margin-bottom:12px}
.group>header h2{margin:0}
.group>header .from{color:var(--muted);font-size:14px}
details.rep{background:var(--surface);border:1px solid var(--line);border-radius:10px;margin-bottom:8px;overflow:hidden;scroll-margin-top:170px}
.group>header h2{scroll-margin-top:190px}
details.rep[open]{border-color:color-mix(in srgb,var(--accent) 45%,var(--line))}
details.rep>summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:8px 62px 84px minmax(0,1fr);gap:12px;align-items:baseline;padding:13px 16px}
details.rep>summary::-webkit-details-marker{display:none}
details.rep>summary::before{content:"";align-self:center;width:8px;height:8px;border-right:2px solid var(--muted);border-bottom:2px solid var(--muted);transform:rotate(-45deg);transition:transform .15s}
details.rep[open]>summary::before{transform:rotate(45deg)}
.sid{font:600 13px var(--mono);color:var(--muted);white-space:nowrap}
.stitle{font-weight:600;min-width:0}
.stitle code,.rbody code{font:13px var(--mono);background:var(--sunk);padding:1px 5px;border-radius:4px}
.tags{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.prio{display:inline-flex;align-items:center;gap:6px;font:600 12px var(--mono);color:var(--pc);white-space:nowrap}
.prio::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--pc)}
.onstand{font:600 11px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--accent);border:1px solid color-mix(in srgb,var(--accent) 40%,transparent);border-radius:999px;padding:2px 8px;white-space:nowrap}
@media (max-width:640px){details.rep>summary{grid-template-columns:8px auto minmax(0,1fr);row-gap:4px}.stitle{grid-column:2/-1}}
@media (max-width:760px){.filters{position:static}}
.rbody{border-top:1px solid var(--line);padding:16px 20px 20px;display:grid;gap:4px}
.rmeta{display:grid;grid-template-columns:max-content minmax(0,1fr);gap:4px 16px;font-size:14px;margin-bottom:10px}
.rmeta dt{font:600 11px var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);padding-top:3px}
.rmeta dd{margin:0}
.stand{font-size:14px;border-radius:8px;padding:8px 12px;background:var(--sunk);margin-bottom:6px}
.stand code{font:12.5px var(--mono)}
.rbody p{margin:6px 0}
.rbody ol,.rbody ul{margin:4px 0 8px;padding-left:22px}
.rbody pre{background:var(--sunk);border-radius:8px;padding:10px 14px;overflow-x:auto;margin:6px 0}
.rbody pre code{background:none;padding:0;font-size:13px}
.rbody figure{margin:10px 0 0}
.rbody figure img{display:block;max-width:100%;height:auto;border:1px solid var(--line);border-radius:8px}
.rbody figcaption{font-size:13px;color:var(--muted);margin-top:6px}
.att-orig{color:var(--muted)}
.att-orig strong{color:var(--fg)}
.empty{color:var(--muted);padding:30px 0;text-align:center}
@media (prefers-reduced-motion:reduce){details.rep>summary::before{transition:none}}
</style>"""

ORBITS = ('<svg class="orbits" viewBox="0 0 300 180" aria-hidden="true">'
          '<ellipse cx="170" cy="85" rx="125" ry="48" transform="rotate(-12 170 85)" stroke-width="1"/>'
          '<ellipse cx="170" cy="85" rx="80" ry="30" transform="rotate(-12 170 85)" stroke-width="1" stroke-dasharray="3 6"/>'
          '<circle cx="170" cy="85" r="10" fill="var(--planet)"/><circle cx="52" cy="112" r="4" fill="var(--accent)"/></svg>')


def card(r):
    pc = f"var(--p-{r['prio'].lower()})"
    on = f'<span class="onstand" title="Reproduced on the test stand with {r["flag"]}">On the stand</span>' if r["flag"] else ""
    if r["flag"]:
        stand = (f'<div class="stand">Reproduced on the <a href="{GH}/blob/main/docs/defects.md#known-defects" target="_blank" rel="noopener">test stand</a> '
                 f'with <code>{r["flag"]}=1</code>.</div>')
    else:
        stand = f'<div class="stand">Not reproduced on the test stand: {inline(r["why"])}.</div>'
    search = html.escape(f'ssi-{r["n"]} {r["title"]} {r["where"]} {re.sub("<[^>]+>", " ", r["body"])}'.lower())
    return (f'<details class="rep" id="ssi-{r["n"]}" data-area="{r["area"]}" data-prio="{r["prio"]}" data-stand="{1 if r["flag"] else 0}" data-text="{search}">'
            f'<summary><span class="sid">SSI&#8209;{r["n"]}</span><span class="prio" style="--pc:{pc}">{r["prio"]}</span>'
            f'<span class="stitle">{inline(r["title"])}</span></summary>'
            f'<div class="rbody"><dl class="rmeta"><dt>Area</dt><dd>{inline(r["where"])}</dd><dt>Environment</dt><dd>{inline(r["env"])}</dd></dl>'
            f'{stand}{r["body"]}</div></details>')


def case_links(case, href):
    """One case page, or several (the order form was tested with the mind map and field validation)."""
    pairs = case if isinstance(case, list) else [(case, href)]
    return " and ".join(f'<a href="{h}">{t}</a>' for t, h in pairs)


groups = []
for key, fname, area, case, case_href in AREAS:
    rs = sorted([r for r in reports if r["area"] == key], key=lambda r: r["n"])
    groups.append(f'<section class="group" data-group="{key}" aria-labelledby="g-{key}"><header><h2 id="g-{key}">{area}</h2>'
                  f'<span class="from">{len(rs)} reports · found with {case_links(case, case_href)}</span></header>'
                  + "".join(card(r) for r in rs) + "</section>")

area_btns = '<button type="button" class="fbtn" data-f="area" data-v="" aria-pressed="true">All <span class="c">98</span></button>' + "".join(
    f'<button type="button" class="fbtn" data-f="area" data-v="{k}" aria-pressed="false">{a} <span class="c">{area_count[k]}</span></button>'
    for k, _, a, _, _ in AREAS)
prio_btns = "".join(
    f'<button type="button" class="fbtn" data-f="prio" data-v="{p}" aria-pressed="false" style="--pc:var(--p-{p.lower()})"><span class="pd"></span>{p} <span class="c">{prio_count[p]}</span></button>'
    for p in PRIO if prio_count[p])

body = f'''<body><div class="wrap">
<nav class="crumbs"><a href="index.html">Alexander Menshikov</a><span>/</span><span>Manual testing</span><span>/</span><span>Bug reports</span></nav>
<header class="casehead">{ORBITS}<div class="eyebrow">Manual testing · Space Shuttle Inc · 2023</div>
<h1 style="margin-top:10px">Bug Reports</h1>
<p class="lead">Every bug I found in the five Space Shuttle Inc cases, with steps to reproduce, expected and actual results, and, where there are any, screenshots retaken on my test stand.</p></header>
<div class="stats">
  <div class="stat"><b>98</b><span>reports</span></div>
  <div class="stat"><b>{prio_count["Blocker"]}</b><span>blockers</span></div>
  <div class="stat"><b>{prio_count["Critical"]}</b><span>critical</span></div>
  <div class="stat"><b>{len(seeded)}</b><span>reproduced on the stand</span></div>
</div>
<div class="filters" role="search">
  <div class="frow"><span class="lbl">Area</span>{area_btns}</div>
  <div class="frow"><span class="lbl">Priority</span>{prio_btns}</div>
  <div class="frow"><label class="lbl" for="q">Find</label><input class="search" id="q" type="search" placeholder="Words, an SSI number, an endpoint…" autocomplete="off">
  <button type="button" class="fbtn" id="f-stand" aria-pressed="false">On the stand only</button>
  <button type="button" class="fbtn" id="f-open" aria-pressed="false">Expand all</button>
  <span class="shown" id="shown" aria-live="polite">98 of 98</span></div>
</div>
{"".join(groups)}
<p class="empty" id="empty" hidden>No reports match. Clear a filter to see more.</p>
<p class="foot">Portfolio project, 2023. Space Shuttle Inc is a fictional product I built my QA portfolio around. Screenshots were retaken on the test stand in 2026 with one defect switched on.</p>
</div>
<script>
(function(){{
  var cards=[].slice.call(document.querySelectorAll('details.rep')), groups=[].slice.call(document.querySelectorAll('.group'));
  var st={{area:'',prio:{{}},stand:false,q:''}};
  var q=document.getElementById('q'), shown=document.getElementById('shown'), empty=document.getElementById('empty');
  function apply(){{
    var any=Object.keys(st.prio).length>0, n=0;
    cards.forEach(function(c){{
      var ok=(!st.area||c.dataset.area===st.area)&&(!any||st.prio[c.dataset.prio])&&(!st.stand||c.dataset.stand==='1')&&(!st.q||c.dataset.text.indexOf(st.q)>=0);
      c.hidden=!ok; if(ok)n++;
    }});
    groups.forEach(function(g){{ g.hidden=!g.querySelector('details.rep:not([hidden])'); }});
    shown.textContent=n+' of '+cards.length; empty.hidden=n>0;
  }}
  document.querySelectorAll('.fbtn[data-f="area"]').forEach(function(b){{ b.addEventListener('click',function(){{
    st.area=b.dataset.v; document.querySelectorAll('.fbtn[data-f="area"]').forEach(function(x){{x.setAttribute('aria-pressed',x===b);}}); apply(); }}); }});
  document.querySelectorAll('.fbtn[data-f="prio"]').forEach(function(b){{ b.addEventListener('click',function(){{
    var v=b.dataset.v, on=!st.prio[v]; if(on)st.prio[v]=1; else delete st.prio[v]; b.setAttribute('aria-pressed',on); apply(); }}); }});
  var fs=document.getElementById('f-stand'); fs.addEventListener('click',function(){{ st.stand=!st.stand; fs.setAttribute('aria-pressed',st.stand); apply(); }});
  var fo=document.getElementById('f-open'); fo.addEventListener('click',function(){{ var ex=fo.getAttribute('aria-pressed')!=='true';
    cards.forEach(function(c){{ if(!c.hidden)c.open=ex; }}); fo.setAttribute('aria-pressed',ex); fo.textContent=ex?'Collapse all':'Expand all'; }});
  // the page shows SSI numbers with a non-breaking hyphen; a copied number must still match
  function norm(s){{ return s.toLowerCase().replace(/[\\u2010-\\u2015\\u2212]/g,'-').replace(/\\u00a0/g,' '); }}
  cards.forEach(function(c){{ c.dataset.text=norm(c.dataset.text); }});
  q.addEventListener('input',function(){{ st.q=norm(q.value.trim()); apply(); }});
  function openHash(){{ var h=(location.hash||'').slice(1); if(!/^ssi-\\d+$/.test(h))return; var c=document.getElementById(h); if(!c)return;
    if(c.hidden){{ st={{area:'',prio:{{}},stand:false,q:''}}; q.value=''; document.querySelectorAll('.fbtn').forEach(function(x){{ if(x.dataset.f==='area')x.setAttribute('aria-pressed',x.dataset.v===''); else if(x.dataset.f==='prio'||x.id==='f-stand')x.setAttribute('aria-pressed',false); }}); apply(); }}
    c.open=true; setTimeout(function(){{ c.scrollIntoView({{block:'start'}}); }},30); }}
  window.addEventListener('hashchange',openHash); openHash();
}})();
</script></body></html>'''

(SITE / "bug-reports.html").write_text(inject(head + CSS + "</head>" + body), encoding="utf-8")
print("reports", len(reports), "seeded", len(seeded), "images", len(imgs), dict(prio_count), dict(area_count))
