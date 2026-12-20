"""Build poker-bugs.html: selected reports from the 2023 poker game bug table.
Source: Alexander_Menshikov._Mobile_Game_Bug_Reports.xlsx (sheet "Bugs"), media in img/poker and video/poker.
Usage: python3 build_poker.py <bugs.xlsx> <site dir>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); from topbar import inject, strip
import html, re, sys, pathlib, collections
import openpyxl

XLSX, SITE = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])

# Which reports go on the site, in which group, and the media for each (published names).
GROUPS = [
    ("func", "Functionality", "The game does something it should not, or does not do what it should.",
     [1, 16, 19, 10, 11, 12, 2, 52, 53, 3, 9, 7, 8, 17]),
    ("ui", "Interface", "Numbers and text that do not fit, overlap or are hard to read.",
     [14, 25, 50, 70, 54, 64]),
    ("data", "Wrong data on screen", "The screen shows a wrong number, language or text.",
     [13, 18, 55]),
]
MEDIA = {
    1: ["v:lesson2_blocker"], 2: ["webcam"], 3: ["streak_day2"], 4: ["v:purchase_1", "v:purchase_2"],
    5: ["v:tabs_error"], 6: ["sitngo", "shootout"], 7: ["v:lesson3_cursor"], 8: ["v:lesson1_cursor"],
    9: ["v:lesson1_notice"], 10: ["chip_reward", "coin_reward"], 11: ["coin_cost", "chip_cost"],
    12: ["coin_chips"], 13: ["weekly_chips_1", "weekly_chips_2", "weekly_chips_3"], 14: ["weekly_slider"],
    16: ["v:wheel_minigame"], 17: ["empty_field"], 18: ["language"], 19: ["v:wheel_main"],
    25: ["omaha_numbers"], 50: ["tournaments_font"], 52: ["lesson_combos", "lesson_betting"],
    53: ["omaha_filter"], 54: ["v:smartfold_cursor"], 55: ["profile_tech"], 62: ["leaderboard_month"],
    64: ["smartfold_break"], 70: ["wheel_cutoff"], 72: ["gift_self"], 90: ["v:chat_send"],
}
TITLES = {
    1: 'Tutorial, "Respects" lesson: clicking the respect icon does nothing, the lesson cannot be continued',
    72: 'Gifts: sending a gift to yourself fails with an error',
    90: 'Chat: a sent message does not appear and no reason is shown',
    6: '"Sit-n-Go" and "Shootout Tournament" tabs: the content never loads',
    62: 'Global Top, "Month" tab: the leaderboard never loads',
    4: 'Shop: the "Coin Purchase" and "Chip Purchase" tabs fail to load about half the time',
    5: 'Lobby: switching between game tabs throws a connection error',
    16: 'Mini-games: "Wheel of Fortune" sometimes does not open',
    19: 'Main screen: clicking the "Wheel of Fortune" icon does nothing',
    10: 'Shop: the reward for a manually entered amount differs from the same amount picked from the list',
    11: 'Shop, top purchase option: the price in the input field is four times lower than in the list',
    12: 'Shop, "Coin Purchase": the input field shows fewer bonus chips than the list',
    2: 'Game launch: the game asks for webcam access, though no feature needs it',
    52: 'Tutorial: the "Combinations" and "Betting Basics" lessons show the same tutorial',
    53: 'Omaha Rooms: the "Fast only" filter still lists regular tables',
    3: 'Daily bonus: on day 2 the streak bonus is too high',
    9: 'Tutorial, "Friends" lesson: clicking the friend\'s avatar does not close the notification, the lesson stops',
    7: 'Tutorial, "Dealer" lesson: the cursor turns into a pointer over a non-clickable area',
    8: 'Tutorial, "Friends" lesson: the cursor turns into a pointer over a non-clickable area',
    17: 'Game window: an empty gray strip at the bottom makes the window scroll',
    14: 'Weekly tournament leaders: chip counts of 11+ digits are cut off and covered by the slider',
    25: 'Omaha Rooms, dealer list: respect counts of 7+ digits overflow their area',
    50: '"Tournaments" tab: large chip counts shrink to an unreadable font',
    70: 'Wheel of Fortune: the last digit of the maximum bet is clipped',
    54: 'Tutorial, "Smart Fold" lesson: the tooltip opens under the cursor, and the cursor covers the text',
    64: 'Tutorial, "Smart Fold" lesson: "фишек" wraps to the next line, away from its number',
    13: 'Weekly tournament: the entry tooltip shows 0 chips for every option',
    18: 'Game window menu: choosing English translates the window menu but not the game',
    55: 'Player profile, "History" tab: Scratchers purchases show a technical key instead of a reason',
}
SEV = ["Blocker", "Critical", "Major", "Minor", "Trivial"]
SEVC = {"Blocker": "--p-blocker", "Critical": "--p-critical", "Major": "--p-high", "Minor": "--p-low", "Trivial": "--p-trivial"}

ws = openpyxl.load_workbook(XLSX)["Bugs"]
B = {}
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[0] is None:
        continue
    B[int(r[0])] = dict(shot=r[1], cat=r[2], typ=r[3], steps=r[4], actual=r[5], expected=r[6],
                        sev=r[7], prio=r[8], rep=r[9], comment=r[10], env=r[11])

def e(s):
    return html.escape(str(s), quote=True)

def title_of(b):
    first = re.split(r"\s*\n+\s*", (b["shot"] or "").strip())[0]
    t = re.sub(r"\.(png|wmv)$", "", first, flags=re.I)
    t = re.sub(r"\(\d+\)$", "", t).replace("_", " ").strip()
    t = re.sub(r"(?<=[a-z])(\d)", r" \1", t)  # Lesson2 -> Lesson 2
    return t[:1].upper() + t[1:]

def para(s):
    """Plain text from the sheet: numbered lines become a list, blank lines split paragraphs."""
    s = (s or "").strip()
    lines = [l.strip() for l in s.split("\n")]
    if lines and all(re.match(r"\d+\.\s", l) for l in lines if l):
        items = [e(re.sub(r"^\d+\.\s*", "", l)) for l in lines if l]  # outside the f-string: Python 3.10+
        return "<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"
    blocks = [b for b in re.split(r"\n\s*\n", s) if b.strip()]
    return "".join("<p>" + "<br>".join(e(x.strip()) for x in b.split("\n")) + "</p>" for b in blocks)

def media(m, alt):
    if m.startswith("v:"):
        k = m[2:]
        return (f'<figure class="vid"><video src="video/poker/{k}.mp4" poster="video/poker/{k}.jpg" controls loop muted playsinline preload="metadata"></video>'
                f'<figcaption><span>{e(alt)}</span><span class="spd" role="group" aria-label="Playback speed">'
                f'<button type="button" data-r="0.5">0.5×</button><button type="button" data-r="1" aria-pressed="true">1×</button></span></figcaption></figure>')
    return (f'<figure><a href="img/poker/{m}.jpg" target="_blank" rel="noopener"><img src="img/poker/{m}.jpg" alt="{e(alt)}" loading="lazy"></a></figure>')

cards, counts, sevcount = [], collections.Counter(), collections.Counter()
for gkey, gname, gdesc, ids in GROUPS:
    items = []
    for i in ids:
        b = B[i]
        t = TITLES[i]
        alt = title_of(b)
        sev = b["sev"]
        sevcount[sev] += 1
        counts[gkey] += 1
        rep = f'{int(b["rep"])} %' if b["rep"] is not None else "—"
        body = [f'<dl class="rmeta"><dt>Type</dt><dd>{e(b["cat"])}, {e(b["typ"]).lower()}</dd>'
                f'<dt>Severity</dt><dd>{e(sev)}</dd><dt>Priority</dt><dd>{e(b["prio"])}</dd>'
                f'<dt>Reproducibility</dt><dd>{rep}</dd><dt>Environment</dt><dd>{e(b["env"])}</dd></dl>']
        if b["steps"]:
            body.append("<p><strong>Steps to reproduce</strong></p>" + para(b["steps"]))
        body.append("<p><strong>Actual result.</strong></p>" + para(b["actual"]))
        body.append("<p><strong>Expected result.</strong></p>" + para(b["expected"]))
        if b["comment"]:
            body.append('<p><strong>Comment.</strong></p>' + para(b["comment"]))
        ms = MEDIA.get(i, [])
        if ms:
            body.append("<p><strong>Attachments.</strong></p>" + "".join(media(m, alt) for m in ms))
        text = " ".join(str(x) for x in (i, t, b["cat"], b["typ"], b["steps"], b["actual"], b["expected"], b["comment"]) if x).lower()
        items.append(
            f'<details class="rep" id="b{i}" data-g="{gkey}" data-sev="{e(sev)}" data-text="{e(text)}">'
            f'<summary><span class="sid">#{i}</span><span class="prio" style="--pc:var({SEVC[sev]})">{e(sev)}</span>'
            f'<span class="stitle">{e(t)}</span></summary><div class="rbody">{"".join(body)}</div></details>')
    cards.append(f'<section class="group" data-group="{gkey}" aria-labelledby="g-{gkey}"><header><h2 id="g-{gkey}">{gname}</h2>'
                 f'<span class="from">{len(ids)} reports · {gdesc}</span></header>{"".join(items)}</section>')

total = sum(counts.values())
src = strip((SITE / "bug-reports.html").read_text(encoding="utf-8"))
styles = "".join(f"<style>{s}</style>" for s in re.findall(r"<style>(.*?)</style>", src, re.S))
head = src[: src.index("<style>")]
head = re.sub(r"<title>.*?</title>", "<title>Poker Bug Reports</title>", head)
extra = """<style>
.rbody figure.vid video{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#000}
.rbody figure.vid figcaption{display:flex;align-items:center;justify-content:space-between;gap:10px}
.spd{display:inline-flex;gap:4px}
.spd button{font:600 12px var(--mono);color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:3px 9px;cursor:pointer}
.spd button[aria-pressed="true"]{border-color:var(--accent);color:var(--accent)}
.rbody figure+figure{margin-top:12px}
.privacy{font-size:14px;color:var(--muted);margin-top:10px}
</style>"""

def fbtn(f, v, label, n, pressed=False, pc=None):
    style = f' style="--pc:var({pc})"' if pc else ""
    dot = '<span class="pd"></span>' if pc else ""
    return (f'<button type="button" class="fbtn" data-f="{f}" data-v="{v}" aria-pressed="{str(pressed).lower()}"{style}>'
            f'{dot}{label} <span class="c">{n}</span></button>')

filters = ('<div class="filters" role="search"><div class="frow"><span class="lbl">Area</span>'
           + fbtn("g", "", "All", total, True)
           + "".join(fbtn("g", k, n, counts[k]) for k, n, _, _ in GROUPS)
           + '</div><div class="frow"><span class="lbl">Severity</span>'
           + "".join(fbtn("sev", s, s, sevcount[s], pc=SEVC[s]) for s in SEV if sevcount[s])
           + '</div><div class="frow"><input class="search" id="q" type="search" placeholder="Search the reports" aria-label="Search the reports">'
           + '<button type="button" class="fbtn" id="f-open" aria-pressed="false">Expand all</button>'
           + f'<span class="shown" id="shown" aria-live="polite">{total} of {total}</span></div></div>')

page = f"""{head}{styles}{extra}</head><body><div class="wrap">
<nav class="crumbs"><a href="index.html">Alexander Menshikov</a><span>/</span><span>Game testing</span><span>/</span><span>Poker game bug reports</span></nav>
<header class="casehead"><svg class="orbits" viewBox="0 0 300 180" aria-hidden="true"><ellipse cx="170" cy="85" rx="125" ry="48" transform="rotate(-12 170 85)" stroke-width="1"/><ellipse cx="170" cy="85" rx="80" ry="30" transform="rotate(-12 170 85)" stroke-width="1" stroke-dasharray="3 6"/><circle cx="170" cy="85" r="10" fill="var(--planet)"/><circle cx="52" cy="112" r="4" fill="var(--accent)"/></svg><div class="eyebrow">Game testing · Poker game · 2023</div>
<h1 style="margin-top:10px">Poker Game Bug Reports</h1>
<p class="lead">Bugs I found in the PC build of a released poker game (it is also out on Android), tested without a spec. Here are {total} of my 90 reports: functionality, interface and wrong data on screen. Text and punctuation reports are left out.</p>
<p class="privacy">Other players' names, avatars and chat messages are blurred on the screenshots and videos.</p></header>
<div class="stats">
  <div class="stat"><b>{total}</b><span>reports</span></div>
  <div class="stat"><b>{sevcount['Blocker']}</b><span>{'blocker' if sevcount['Blocker'] == 1 else 'blockers'}</span></div>
  <div class="stat"><b>{sevcount['Critical']}</b><span>critical</span></div>
  <div class="stat"><b>{sum(1 for _, _, _, ids in GROUPS for i in ids for m in MEDIA.get(i, []) if m.startswith('v:'))}</b><span>screencasts</span></div>
</div>
{filters}
{"".join(cards)}
<p class="empty" id="empty" hidden>No reports match.</p>
<p class="foot">From my bug table of 2023: steps, results and attachments as written then. The table had no summaries; the titles were added in 2026.</p>
</div>
<script>
(function(){{
  var cards=[].slice.call(document.querySelectorAll('details.rep')), groups=[].slice.call(document.querySelectorAll('.group'));
  var st={{g:'',sev:{{}},q:''}};
  function apply(){{
    var n=0, any=Object.keys(st.sev).length>0;
    cards.forEach(function(c){{
      var ok=(!st.g||c.dataset.g===st.g)&&(!any||st.sev[c.dataset.sev])&&(!st.q||c.dataset.text.indexOf(st.q)>=0);
      c.hidden=!ok; if(ok) n++;
    }});
    groups.forEach(function(g){{g.hidden=!g.querySelector('details.rep:not([hidden])');}});
    document.getElementById('shown').textContent=n+' of '+cards.length;
    document.getElementById('empty').hidden=n>0;
  }}
  document.querySelectorAll('.fbtn[data-f="g"]').forEach(function(b){{b.addEventListener('click',function(){{
    st.g=b.dataset.v; document.querySelectorAll('.fbtn[data-f="g"]').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}}); apply();}});}});
  document.querySelectorAll('.fbtn[data-f="sev"]').forEach(function(b){{b.addEventListener('click',function(){{
    var v=b.dataset.v; if(st.sev[v]) delete st.sev[v]; else st.sev[v]=1; b.setAttribute('aria-pressed',!!st.sev[v]); apply();}});}});
  // a typed "#70" finds report 70; a copied non-breaking hyphen matches an ordinary one
  function norm(s){{ return s.toLowerCase().replace(/[\\u2010-\\u2015\\u2212]/g,'-').replace(/\\u00a0/g,' '); }}
  cards.forEach(function(c){{ c.dataset.text=norm(c.dataset.text); }});
  document.getElementById('q').addEventListener('input',function(e){{st.q=norm(e.target.value.trim()).replace(/^#/,''); apply();}});
  var ob=document.getElementById('f-open');
  ob.addEventListener('click',function(){{var on=ob.getAttribute('aria-pressed')!=='true'; ob.setAttribute('aria-pressed',on); ob.textContent=on?'Collapse all':'Expand all';
    cards.forEach(function(c){{if(!c.hidden) c.open=on;}});}});
  document.querySelectorAll('.spd').forEach(function(g){{var v=g.closest('figure').querySelector('video');
    g.querySelectorAll('button').forEach(function(b){{b.addEventListener('click',function(){{v.playbackRate=+b.dataset.r;
      g.querySelectorAll('button').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});}});}});}});
  cards.forEach(function(c){{c.addEventListener('toggle',function(){{if(!c.open) c.querySelectorAll('video').forEach(function(v){{v.pause();}});}});}});
  function fromHash(){{var h=location.hash.slice(1), c=h&&document.getElementById(h); if(c&&c.matches('details.rep')){{c.open=true; c.scrollIntoView({{block:'start'}});}}}}
  window.addEventListener('hashchange',fromHash); fromHash();
}})();
</script></body></html>"""
(SITE / "poker-bugs.html").write_text(inject(page), encoding="utf-8")
print("reports", total, dict(counts), dict(sevcount))
missing = [m for _, _, _, ids in GROUPS for i in ids for m in MEDIA.get(i, [])
           if not (SITE / ("video/poker/" + m[2:] + ".mp4" if m.startswith("v:") else "img/poker/" + m + ".jpg")).exists()]
assert not missing, missing
