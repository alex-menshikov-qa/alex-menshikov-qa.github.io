"""Build genre-guide.html and lqa-checklists.html from gen/guides.json (made by extract_guides.py).
Each zone's screenshots are one stitched strip; every tile is shown as its own thumbnail and opens in a lightbox.
Usage: python3 build_guides.py <site dir>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); from topbar import inject, strip
import html, json, re, sys, pathlib

SITE = pathlib.Path(sys.argv[1])
D = json.loads((pathlib.Path(__file__).resolve().parent / "guides.json").read_text(encoding="utf-8"))
W = 1200

def e(s):
    return html.escape(str(s), quote=True)

def rich(text):
    """Sheet text -> HTML: '1.' lines become <ol>, '-'/'•' lines <ul>, the rest paragraphs."""
    out, buf, kind = [], [], None
    first_n = None
    def flush():
        nonlocal buf, kind, first_n
        if not buf:
            return
        if kind == "ol":
            st = f' start="{first_n}"' if first_n and first_n != 1 else ""
            out.append(f"<ol{st}>" + "".join(f"<li>{x}</li>" for x in buf) + "</ol>")
        elif kind == "ul":
            out.append("<ul>" + "".join(f"<li>{x}</li>" for x in buf) + "</ul>")
        else:
            out.append("<p>" + "<br>".join(buf) + "</p>")
        buf, kind, first_n = [], None, None
    for line in (text or "").split("\n"):
        s = line.strip()
        if not s:
            flush(); continue
        m_ol = re.match(r"^(\d+)[.)]\s+(.*)", s)
        m_ul = re.match(r"^[-–•]\s*(.*)", s)
        k = "ol" if m_ol else "ul" if m_ul else "p"
        val = e(m_ol.group(2) if m_ol else m_ul.group(1) if m_ul else s)
        if k != kind:
            flush(); kind = k
            if m_ol: first_n = int(m_ol.group(1))
        buf.append(val)
    flush()
    return "".join(out)

def tiles(strip, label):
    """The zone's screenshots as one strip in the order of the sheet: the first one next to the text, the rest scroll to the right."""
    if not strip:
        return ""
    H, f = strip["h"], strip["file"]
    out = []
    for i, t in enumerate(strip["tiles"]):
        w, h, y = t["w"], t["h"], t["y"]
        x = (W - w) // 2
        sx = W / w * 100
        sy = H / h * 100
        px = 0 if W == w else x / (W - w) * 100
        py = 0 if H == h else y / (H - h) * 100
        style = f"--bs:{sx:.4f}% {sy:.4f}%;--bp:{px:.4f}% {py:.4f}%;--ar:{w/h:.4f};aspect-ratio:{w}/{h}"
        out.append(f'<button type="button" class="tile" data-bg="{f}" data-w="{w}" data-h="{h}" style="{style}" '
                   f'aria-label="{e(label)}: screenshot {i+1} of {len(strip["tiles"])}"></button>')
    n = len(out)
    bar = ('' if n < 2 else
           f'<div class="sbar"><button type="button" class="sb" data-s="-1" aria-label="Previous screenshot" disabled>‹</button>'
           f'<span class="sc">1 / {n}</span><button type="button" class="sb" data-s="1" aria-label="Next screenshot">›</button></div>')
    return f'<div class="sw"><div class="strip" tabindex="0" aria-label="{e(label)}: screenshots">{"".join(out)}</div>{bar}</div>'

def zone_html(z, sid, i):
    body = rich(z["text"]) + "".join(rich(x) for x in z["extra"])
    shots = tiles(z["strip"], z["zone"])
    if not shots:
        return f'<article class="zone noshots" id="{sid}-{i+1}"><h3>{e(z["zone"])}</h3><div class="ztext">{body}</div></article>'
    return (f'<article class="zone shots" id="{sid}-{i+1}"><h3>{e(z["zone"])}</h3><div class="zbody lay">'
            f'<div class="ztext">{body}</div>{shots}</div></article>')

CSS = """<style>
.navbar{position:sticky;top:0;z-index:5;background:var(--bg);margin:26px 0 0;padding-top:8px;border-bottom:1px solid var(--line)}
.tabs{display:flex;gap:6px;overflow-x:auto;scrollbar-width:thin;margin:0;padding:0 0 8px}
.where{font:12px var(--mono);color:var(--muted);letter-spacing:.04em;padding:0 2px 8px;min-height:0;display:none}
.where.on{display:block}
.where b{color:var(--fg);font-weight:600}
.zone{scroll-margin-top:110px}
.tabs button{flex:none;font:600 14px var(--body);color:var(--muted);background:none;border:1px solid transparent;border-radius:8px;padding:7px 12px;cursor:pointer}
.tabs button:hover{color:var(--fg)}
.tabs button[aria-selected="true"]{color:var(--accent);border-color:var(--line);background:var(--surface)}
.tabs button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
.tabs+.panel,section.panel{margin:0;padding-top:22px}
.panel[hidden]{display:none}
.pintro{max-width:72ch;color:var(--muted);font-size:16px;line-height:1.65;margin:0 0 18px}
.pintro p{margin:0 0 10px}
.zone{padding:22px 0;border-top:1px solid var(--line)}
.zone:first-of-type{border-top:0}
.zone h3{margin:2px 0 12px;font:600 17px/1.3 var(--display)}
.zone.noshots .ztext{max-width:80ch}
.ztext{min-width:0;font-size:15.5px;line-height:1.65}
.ztext p{margin:0 0 10px}
.ztext ol,.ztext ul{margin:0 0 10px;padding-left:2.1em}
.ztext li{margin:3px 0}
.zbody{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,46%);gap:32px;align-items:start}
.sw{min-width:0;--sh:260px}
.zbody>.sw{position:sticky;top:calc(var(--navh,60px) + 16px)}   /* the strip travels down with a long text and stops at the end of its zone */
.strip{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;overscroll-behavior-x:contain;scrollbar-width:thin;padding:2px 0 8px;border-radius:8px}
.strip:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.strip .tile{flex:none;height:var(--sh);width:auto;scroll-snap-align:start}
.sbar{display:flex;align-items:center;gap:10px;margin-top:4px;font:12px var(--mono);color:var(--muted)}
.sb{font:600 15px/1 var(--body);color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:6px;width:30px;height:26px;cursor:pointer}
.sb:hover:not(:disabled){border-color:var(--accent);color:var(--accent)}
.sb:disabled{opacity:.35;cursor:default}
.note .sw{margin-top:10px}
@media (max-width:760px){.zbody{grid-template-columns:minmax(0,1fr);gap:14px}.zbody>.sw{position:static}}
.tile{padding:0;border:1px solid var(--line);border-radius:8px;background-color:var(--sunk);background-repeat:no-repeat;background-size:var(--bs);background-position:var(--bp);cursor:zoom-in;transition:border-color .15s,transform .15s}
.tile:hover{border-color:var(--accent);transform:translateY(-1px)}
.tile:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.short{max-width:76ch;font-size:15.5px;line-height:1.65}
.short h3{font:600 17px var(--display);margin:22px 0 8px}
.short ol,.short ul{padding-left:2.1em;margin:0 0 10px}
.short li{margin:4px 0}
.note{border-left:3px solid var(--accent);background:var(--surface);border-radius:0 10px 10px 0;padding:12px 16px;color:var(--muted);font-size:15px;margin:0 0 18px;max-width:76ch}
dialog.lb{border:0;padding:0;background:transparent;max-width:96vw;max-height:96vh;color:#e4eaf1;overflow:visible}
dialog.lb::backdrop{background:rgba(4,8,16,.9)}
.lbimg{background-repeat:no-repeat;border-radius:6px;background-color:#000;margin:0 auto}
.lbbar{display:flex;align-items:center;gap:10px;margin-top:10px;font:14px var(--body)}
.lbbar .t{flex:1;min-width:0;font-family:var(--display);font-size:16px}
.lbbar .n{color:#90a2b8;font:13px var(--mono);margin-left:8px}
.lbbar button{font:600 14px var(--body);color:#e4eaf1;background:#16233a;border:1px solid #2b3d55;border-radius:8px;padding:7px 14px;cursor:pointer}
.lbbar button:hover{border-color:#7cc4ff}
@media (prefers-reduced-motion:reduce){.tile{transition:none}.tile:hover{transform:none}}
</style>"""

JS = """<script>
(function(){
  var tabs=[].slice.call(document.querySelectorAll('.tabs [role=tab]')), panels=[].slice.call(document.querySelectorAll('.panel'));
  var io='IntersectionObserver' in window ? new IntersectionObserver(function(es){es.forEach(function(x){if(x.isIntersecting){load(x.target);io.unobserve(x.target);}});},{rootMargin:'400px'}) : null;
  function load(t){if(!t.style.backgroundImage) t.style.backgroundImage='url("'+t.dataset.bg+'")';}
  function watch(p){p.querySelectorAll('.tile').forEach(function(t){io?io.observe(t):load(t);});}

  /* Screenshot strips: one height per strip, chosen so the first screenshot fills the column next to the text
     and the edge of the next one shows; the rest scroll to the right, as in the sheet. */
  function layout(box){var sw=box.querySelector('.sw'); if(!sw) return; var w=sw.clientWidth; if(!w) return;
    var tl=sw.querySelectorAll('.tile'), a0=parseFloat(tl[0].style.getPropertyValue('--ar'))||1.6;
    var h=(tl.length>1?w-56:w)/a0; h=Math.max(170,Math.min(320,h));
    sw.style.setProperty('--sh',Math.round(h)+'px'); sync(sw);}
  function sync(sw){var st=sw.querySelector('.strip'), tl=[].slice.call(st.querySelectorAll('.tile')), bar=sw.querySelector('.sbar'); if(!bar) return;
    var x=st.scrollLeft, i=0; tl.forEach(function(t,k){if(t.offsetLeft-st.offsetLeft<=x+4) i=k;});
    bar.hidden=st.scrollWidth<=st.clientWidth+4;                    // everything fits: nothing to scroll
    var end=x+st.clientWidth>=st.scrollWidth-4; if(end) i=tl.length-1;
    bar.querySelector('.sc').textContent=(i+1)+' / '+tl.length;
    bar.querySelector('[data-s="-1"]').disabled=x<=2; bar.querySelector('[data-s="1"]').disabled=end;}
  document.querySelectorAll('.sw').forEach(function(sw){var st=sw.querySelector('.strip'), t;
    st.addEventListener('scroll',function(){clearTimeout(t); t=setTimeout(function(){sync(sw);},60);});
    sw.querySelectorAll('.sb').forEach(function(b){b.addEventListener('click',function(){
      var tl=[].slice.call(st.querySelectorAll('.tile')), x=st.scrollLeft, d=+b.dataset.s, to=null;
      if(d>0){for(var k=0;k<tl.length;k++){var l=tl[k].offsetLeft-st.offsetLeft; if(l>x+4){to=l;break;}}}
      else{for(var k=tl.length-1;k>=0;k--){var l=tl[k].offsetLeft-st.offsetLeft; if(l<x-4){to=l;break;}}}
      if(to!==null) st.scrollTo({left:to});});});});
  function layoutIn(root){root.querySelectorAll('.lay,.note').forEach(layout);}
  var rz; window.addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(function(){panels.forEach(function(p){if(!p.hidden) layoutIn(p);});},150);});
  var nav=document.querySelector('.navbar'), where=nav.querySelector('.where');
  var mark=document.createElement('div'); nav.parentNode.insertBefore(mark,nav);   // where the tab bar sits before it sticks
  function navh(){document.documentElement.style.setProperty('--navh',nav.offsetHeight+'px');}
  /* "RPG · Character Creation": the tab is always visible; the line under it names the zone at the top of the screen. */
  var wt=null;
  function updWhere(){wt=null; var p=panels.filter(function(x){return !x.hidden;})[0]; if(!p) return;
    var top=nav.getBoundingClientRect().bottom+8, cur=null;
    p.querySelectorAll('.zone').forEach(function(z){if(z.getBoundingClientRect().top<=top) cur=z;});
    var tab=document.getElementById('t-'+p.id);
    if(cur){where.innerHTML='<b>'+tab.textContent+'</b> · '+cur.querySelector('h3').textContent; where.classList.add('on');}
    else{where.textContent=''; where.classList.remove('on');}
    navh();}
  window.addEventListener('scroll',function(){if(!wt) wt=requestAnimationFrame(updWhere);},{passive:true});
  window.addEventListener('resize',navh);
  function show(id,push){
    tabs.forEach(function(t){var on=t.getAttribute('aria-controls')===id; t.setAttribute('aria-selected',on); t.tabIndex=on?0:-1;});
    panels.forEach(function(p){p.hidden=p.id!==id; if(!p.hidden){layoutIn(p); watch(p);}});
    var sel=document.getElementById('t-'+id); if(sel&&sel.scrollIntoView) sel.scrollIntoView({block:'nearest',inline:'nearest'});
    if(push) history.replaceState(null,'','#'+id);
    updWhere();
  }
  tabs.forEach(function(t,i){
    t.addEventListener('click',function(){show(t.getAttribute('aria-controls'),true); var tb=document.querySelector('.tbar'), off=tb?tb.offsetHeight:0; var y=mark.getBoundingClientRect().top+window.scrollY+parseFloat(getComputedStyle(nav).marginTop)-off; if(window.scrollY>y){ where.classList.remove('on'); where.textContent=''; window.scrollTo(0,y); var d=nav.getBoundingClientRect().top-off; if(d>0.5) window.scrollBy(0,d); }});
    t.addEventListener('keydown',function(ev){var d=ev.key==='ArrowRight'?1:ev.key==='ArrowLeft'?-1:0; if(!d) return; var n=tabs[(i+d+tabs.length)%tabs.length]; n.focus(); n.click();});
  });
  var h=location.hash.slice(1), start=panels[0].id;
  if(h){var p=document.getElementById(h); if(p&&p.classList.contains('panel')) start=h; else if(p){var pp=p.closest('.panel'); if(pp) start=pp.id;}}
  show(start,false);
  if(h&&document.getElementById(h)&&!document.getElementById(h).classList.contains('panel')) document.getElementById(h).scrollIntoView();
  var lb=document.getElementById('lb'), box=lb.querySelector('.lbimg'), set=[], cur=0;
  function open(i){cur=(i+set.length)%set.length; var t=set[cur], w=+t.dataset.w, h=+t.dataset.h;
    var vw=window.innerWidth*0.94, vh=window.innerHeight*0.84, s=Math.min(1, vw/w, vh/h);
    box.style.width=Math.round(w*s)+'px'; box.style.height=Math.round(h*s)+'px';
    box.style.backgroundImage='url("'+t.dataset.bg+'")'; box.style.backgroundSize=getComputedStyle(t).getPropertyValue('--bs'); box.style.backgroundPosition=getComputedStyle(t).getPropertyValue('--bp');
    lb.querySelector('.t').textContent=t.closest('.zone')?t.closest('.zone').querySelector('h3').textContent:'';
    lb.querySelector('.n').textContent=(cur+1)+' / '+set.length;
    if(!lb.open) lb.showModal();}
  document.addEventListener('click',function(ev){var t=ev.target.closest('.tile'); if(!t) return; set=[].slice.call(t.closest('.sw').querySelectorAll('.tile')); open(set.indexOf(t));});
  lb.addEventListener('click',function(ev){var b=ev.target.closest('button'); if(ev.target===lb||(b&&b.hasAttribute('data-x'))) lb.close(); else if(b) open(cur+ +b.dataset.d);});
  document.addEventListener('keydown',function(ev){if(!lb.open) return; if(ev.key==='ArrowRight') open(cur+1); if(ev.key==='ArrowLeft') open(cur-1);});
})();
</script>"""

LB = ('<dialog class="lb" id="lb" aria-label="Screenshot"><div class="lbimg" role="img" aria-label="Screenshot"></div>'
      '<div class="lbbar"><div class="t"></div><span class="n"></span><button type="button" data-d="-1" aria-label="Previous">←</button>'
      '<button type="button" data-d="1" aria-label="Next">→</button><button type="button" data-x aria-label="Close">Close</button></div></dialog>')

src = strip((SITE / "bug-reports.html").read_text(encoding="utf-8"))
STYLES = "".join(f"<style>{s}</style>" for s in re.findall(r"<style>(.*?)</style>", src, re.S))
HEAD = src[: src.index("<style>")]

def page(fn, title, crumb, eyebrow, h1, lead, tabs_html, panels_html, stats, foot):
    head = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", HEAD)
    st = "".join(f'<div class="stat"><b>{v}</b><span>{k}</span></div>' for k, v in stats)
    body = f"""{head}{STYLES}{CSS}</head><body><div class="wrap">
<nav class="crumbs"><a href="index.html">Alexander Menshikov</a><span>/</span><span>Game testing</span><span>/</span><span>{e(crumb)}</span></nav>
<header class="casehead"><svg class="orbits" viewBox="0 0 300 180" aria-hidden="true"><ellipse cx="170" cy="85" rx="125" ry="48" transform="rotate(-12 170 85)" stroke-width="1"/><ellipse cx="170" cy="85" rx="80" ry="30" transform="rotate(-12 170 85)" stroke-width="1" stroke-dasharray="3 6"/><circle cx="170" cy="85" r="10" fill="var(--planet)"/><circle cx="52" cy="112" r="4" fill="var(--accent)"/></svg>
<div class="eyebrow">{e(eyebrow)}</div><h1 style="margin-top:10px">{e(h1)}</h1>{lead}</header>
<div class="stats">{st}</div>
<div class="navbar"><div class="tabs" role="tablist" aria-label="Sections">{tabs_html}</div><div class="where" aria-live="polite"></div></div>
{panels_html}
<p class="foot">{foot}</p>
</div>{LB}{JS}</body></html>"""
    (SITE / fn).write_text(inject(body), encoding="utf-8")

def tab(pid, label, first):
    return f'<button type="button" role="tab" id="t-{pid}" aria-controls="{pid}" aria-selected="{str(first).lower()}">{e(label)}</button>'

def panel(pid, inner):
    return f'<section class="panel" id="{pid}" role="tabpanel" aria-labelledby="t-{pid}">{inner}</section>'

def sheet_panel(s, sid, skip_zone=None):
    intro = ""
    for it in s["intro"]:
        if it["strip"]:
            intro += f'<div class="note">{rich(it["text"])}{tiles(it["strip"], s["title"])}</div>'
        else:
            intro += f'<div class="pintro">{rich(it["text"])}</div>'
    zones = [z for z in s["zones"] if not (skip_zone and z["zone"].startswith(skip_zone))]
    return panel(sid, intro + "".join(zone_html(z, sid, i) for i, z in enumerate(zones))), zones

def count(sheets, skip=None):
    n = 0
    for s in sheets:
        for z in s["zones"] + s["intro"]:
            if z.get("strip") and not (skip and z.get("zone", "").startswith(skip)):
                n += len(z["strip"]["tiles"])
    return n

# ---------- genre guide ----------
SHORT = """<div class="short">
<p class="note">The condensed version I published in Confluence for the team. The tabs after it are the full guide, genre by genre, with screenshots.</p>
<h3>Before Starting</h3>
<ol><li>Clarify the game genre.</li><li>Familiarize yourself with the completed Pretesting Analysis (PTA) file.</li><li>Determine the cheats available in the game (if any).
<ul><li>If no cheats are available, consider which cheats would be useful for this game and try requesting them from the client.</li></ul></li>
<li>Search for a game walkthrough online.<ul><li>If no walkthrough is available online, try asking the client for one.</li></ul></li></ol>
<h3>Launching the Build</h3>
<ol><li>Ensure that the build launches without any issues.<ul><li>In case of problems, notify the manager.</li></ul></li>
<li>Determine if additional steps are required to launch the build.<ul><li>If needed, include these steps in the checklist.</li></ul></li>
<li>Identify how and when the language changes in the game.</li></ol>
<h3>General Guidelines</h3>
<ol><li>Assess the overall scope of work - whether it requires documenting the game walkthrough or if it is fairly obvious. Determine which aspects require attention from testers and the extent of these aspects. For example:
<ul><li>If the game is linear and only dialogues change in the text, a detailed checklist may not be necessary. General aspects would be sufficient.</li>
<li>However, if it is an adventure game where the gameplay itself can be challenging, documenting the entire game walkthrough may be required.</li>
<li>Or it could be a platformer game where new narrative text appears at specific points, in which case it would be useful to specify these moments.</li></ul></li>
<li>Identify specific areas that require special attention from testers. For example:
<ul><li>Text that is easily overlooked (e.g., small buttons "?" or "i" in the corner of the screen, which provide additional information when clicked).</li>
<li>Text that is difficult to obtain (e.g., messages when losing internet connection or alternative text in settings when switching from keyboard to another controller).</li>
<li>Text that can easily be missed (e.g., tutorial pop-up messages that appear for a second upon launching the game and then disappear).</li></ul></li>
<li>Monitor the sequence of actions and optimize the gameplay to allow players to cover as much text as possible in the shortest amount of time.</li>
<li>Ensure that the checklist items are easy to follow. Testers should be able to navigate through the steps effortlessly. If cheats can be used to quickly access certain windows, include those cheats in the steps.</li>
<li>Structure the steps and sections. Determine what can be combined into one checklist item and what needs to be divided into multiple items.
<ul><li>For example, if the game's main menu has few windows with minimal text, it is unnecessary to list each window separately. Combining them into one item like "Main Menu" would suffice. Or if the beginning of each new chapter in the game displays its title, it can be combined into one item like "New Chapter".</li>
<li>However, avoid including too many windows in a single item. For instance, if the main menu has large subsections like achievements or credits, it is better to list them separately.</li></ul></li>
<li>Attach a corresponding screenshot from the game to each checklist item. The screenshot should be of good quality and not cropped, so that the entire area being checked is clearly visible.</li></ol></div>"""

LABEL = {"Common WindowsMechanics": "Common windows & mechanics"}
g = D["genre"]
tabs_html = tab("short", "Short version", True)
panels_html = panel("short", SHORT)
nz = 0
for s in g:
    sid = s["id"] if s["id"] != "general" else "general"
    tabs_html += tab(sid, LABEL.get(s["title"], s["title"]), False)
    p, zones = sheet_panel(s, sid)
    panels_html += p
    nz += len(zones)
genres = [s for s in g if s["title"] not in ("General", "Common WindowsMechanics")]
lead = ('<p class="lead">A guide I wrote as LQA Lead (2021–2022) for the core testers on my team: how to write a checklist that walks language testers '
        'through a game, genre by genre, so that no text is left unseen. The task had passed from hand to hand for months; '
        'I gathered the requirements, drafted the structure, checked it with the team and wrote it.</p>'
        '<p class="privacy" style="font-size:14px;color:var(--muted)">The game examples come from games in open access, not from client projects.</p>')
page("genre-guide.html", "Genre Checklists Guide", "Genre-specific checklists guide", "Game testing · Guide · Portfolio edition, 2023",
     "Genre-Specific Checklists Guide", lead, tabs_html, panels_html,
     [("genres", len(genres)), ("game areas", nz), ("screenshots", count(g))],
     "From my guide as written then (LQA Lead, 2021–2022; portfolio edition, 2023).")
print("genre-guide.html", len(g) + 1, "tabs", nz, "zones", count(g), "screenshots")

# ---------- LQA checklists ----------
l = D["lqa"]
SKIP = "Please go to the next tab"
tabs_html, panels_html, nz = "", "", 0
for i, s in enumerate(l):
    tabs_html += tab(s["id"], s["title"], i == 0)
    p, zones = sheet_panel(s, s["id"], SKIP)
    panels_html += p
    nz += len(zones)
lead = ('<p class="lead">Checklists I wrote for language testers on four games: what to open and in which order, '
        'which cheats get there faster, and a screenshot for every step, so that testers spend their time on the text '
        'and not on looking for it.</p>'
        '<p class="privacy" style="font-size:14px;color:var(--muted)">Shown with permission.</p>')
page("lqa-checklists.html", "LQA Checklists", "LQA checklists", "Game testing · Checklists · 2023",
     "LQA Checklists", lead, tabs_html, panels_html,
     [("games", len(l)), ("checklist items", nz), ("screenshots", count(l, SKIP))],
     "From my checklists of 2023, as written then.")
print("lqa-checklists.html", len(l), "tabs", nz, "items", count(l, SKIP), "screenshots")
