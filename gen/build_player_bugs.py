"""Build player-bugs.html: bugs Sasha found while playing released games (not on a test task).
Usage: python3 build_player_bugs.py <site dir>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); from topbar import inject, strip
import html, re, sys, pathlib

SITE = pathlib.Path(sys.argv[1])

REPORTS = [
    dict(
        id="homescapes-cube",
        game="Homescapes", studio="Playrix",
        title="Level 7423: puzzle pieces appear on a level with no puzzle goal; after a bomb blast, one turns into a blank tile and disappears in the closed refrigerator",
        severity="Minor", sevvar="--p-low",
        env="Android, Redmi Note 10 Pro; game version not recorded. August 2022.",
        steps=["Start level 7423.", "Move the bomb up so that it explodes next to the puzzle pieces."],
        actual=("There are puzzle pieces on the board, though the level has no puzzle mechanic: neither the level goals "
                "nor the board have a puzzle for them. After the explosion, one of the pieces turns into a blank white tile "
                "that does not exist in the game; the tile flies down to the closed refrigerator and disappears in it."),
        expected="Level 7423 has no puzzle pieces: there is no puzzle among the level goals and no puzzle field on the board.",
        rep="100 %",
        videos=[("video/player/homescapes-cube", "Watch the top middle of the board at 0:03–0:06 (black bars of the screen recording trimmed)")],
    ),
    dict(
        id="homescapes-dialogue",
        game="Homescapes", studio="Playrix",
        title="Dialogues: the first line is not shown; the characters gesture as if talking, but no speech bubble appears",
        severity="Major", sevvar="--p-high",
        env="Android, Redmi Note 14 Pro+ 5G; Russian UI; game version not recorded. July 2026.",
        steps=["Complete a task that starts a dialogue between characters (in the recordings: “Fix the floor” and “Finish the flower shelf”, Day 2; “Place the glass table”, Day 1).",
               "Watch the dialogue that starts after the task animation."],
        actual=("The characters face each other and gesture as if talking, but no speech bubble appears for as long as the missing line would be shown (one to three seconds in the recordings). "
                "The first bubble shown is already a reply (“Ричард, это же только основа — нужно сделать чистовой пол.”, "
                "“Дизайн — не хобби! Это важная часть профессии дворецкого.”). The first line of the dialogue is never shown, "
                "so the player misses part of the story."),
        expected="Every line of the dialogue is shown in a speech bubble, starting with the first one.",
        rep="Intermittent: it used to happen in every dialogue, now less often",
        videos=[("video/player/homescapes-dialogue-1", "After “Fix the floor”: no bubble at 0:03–0:06, then the reply"),
                ("video/player/homescapes-dialogue-2", "After “Finish the flower shelf”: no bubble at 0:02–0:06, then the reply"),
                ("video/player/homescapes-dialogue-3", "After “Place the glass table”: no bubble at 0:06–0:07, then the next line")],
    ),    dict(
        id="homescapes-team-reward",
        game="Homescapes", studio="Playrix",
        title="Team Competition event: after the event ends, tapping “Get” does nothing and the reward is not given",
        severity="Major", sevvar="--p-high",
        env="Android, Redmi Note 14 Pro+ 5G; Russian UI; game version not recorded. August 2026.",
        steps=["Take part in the Team Competition event with your team until the event ends.",
               "Open the event window: it shows “Finished”, the team's place and its reward (in the recording: 2nd place, 1,500 coins).",
               "Tap “Get”."],
        actual="Nothing happens: the window does not change and the reward is not given.",
        expected="The reward for the team's place is given to the player and the event window can be closed.",
        rep="Once: 1 time, on 1 event",
        videos=[("video/player/homescapes-team-reward", "The “Get” button does nothing on either tab. Names of other players and teams are blurred")],
    ),    dict(
        id="homescapes-next-object",
        game="Homescapes", studio="Playrix",
        title="Clearing objects with energy: after an object is cleared, the action bubble on the next object does not become active until the player taps the floor",
        severity="Minor", sevvar="--p-low",
        env="Android, Redmi Note 14 Pro+ 5G; Russian UI; game version not recorded. August 2026.",
        steps=["Go to an area where objects are cleared with energy (in the recording: boxes in a corridor).",
               "Tap the action bubble on an object to clear it.",
               "Try to clear the next object by tapping its bubble."],
        actual=("After the object is cleared, the bubble on the next object stays inactive (grey). To clear it, the player first has to "
                "tap the floor so the character steps towards the object; only then the bubble becomes active (white) and can be tapped. "
                "In the recording this happens after every cleared object."),
        expected="As soon as an object is cleared, the bubble on the next object becomes active, so one tap on it is enough to clear it.",
        rep="Every time in the recording (3 of 3 objects)",
        videos=[("video/player/homescapes-next-object", "Grey bubble: inactive, white: active. After each cleared box the next bubble stays grey until a tap on the floor")],
    ),    dict(
        id="homescapes-loupe",
        game="Homescapes", studio="Playrix",
        title="Event window: tapping the magnifier on a task only closes the window; the next object is not highlighted and the camera does not move to it",
        severity="Minor", sevvar="--p-low",
        env="Android, Redmi Note 14 Pro+ 5G; Russian UI; game version not recorded. August 2026.",
        steps=["Open the event window (in the recording: Chapter 1/4, task “Defuse the bomb”).",
               "Tap the magnifier icon on the task."],
        actual=("The event window closes and nothing else happens: the next object for the task is not highlighted, "
                "no path to it is shown and the camera stays where it was. The player has to look for the object on their own."),
        expected=("The event window closes, the action bubble on the next object for the task is highlighted, and if the object is off-screen, "
                  "the path to it is shown and the camera moves to it."),
        rep="100 % over several days",
        videos=[("video/player/homescapes-loupe", "Taps on the magnifier at 0:07, 0:10 and 0:16. After the tap at 0:10, I found the next object and tapped it myself")],
    ),
]

def e(s):
    return html.escape(str(s), quote=True)

src = strip((SITE / "bug-reports.html").read_text(encoding="utf-8"))
STYLES = "".join(f"<style>{s}</style>" for s in re.findall(r"<style>(.*?)</style>", src, re.S))
HEAD = re.sub(r"<title>.*?</title>", "<title>Bugs I Found as a Player</title>", src[: src.index("<style>")])
EXTRA = """<style>
.rbody figure.vid{max-width:720px;margin:0 0 16px}
@media (min-width:641px){details.rep>summary{grid-template-columns:18px auto auto minmax(0,1fr);column-gap:14px}}
.rbody figure.vid video{display:block;width:100%;height:auto;border:1px solid var(--line);border-radius:8px;background:#000}
.rbody figure.vid figcaption{display:flex;align-items:center;justify-content:space-between;gap:10px}
.spd{display:inline-flex;gap:4px}
.spd button{font:600 12px var(--mono);color:var(--fg);background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:3px 9px;cursor:pointer}
.spd button[aria-pressed="true"]{border-color:var(--accent);color:var(--accent)}
.rgame{font:12px var(--mono);color:var(--muted);margin-left:auto;white-space:nowrap}
</style>"""

cards = []
for r in REPORTS:
    steps = "".join(f"<li>{e(x)}</li>" for x in r["steps"])
    vid = "".join(
           f'<figure class="vid"><video src="{v}.mp4" poster="{v}.jpg" controls loop muted playsinline preload="metadata"></video>'
           f'<figcaption><span>{e(cap)}</span><span class="spd" role="group" aria-label="Playback speed">'
           f'<button type="button" data-r="0.25">0.25×</button><button type="button" data-r="0.5">0.5×</button>'
           f'<button type="button" data-r="1" aria-pressed="true">1×</button></span></figcaption></figure>' for v, cap in r["videos"])
    cards.append(
        f'<details class="rep" id="{r["id"]}" open><summary><span class="sid">{e(r["game"])}</span><span class="prio" style="--pc:var({r["sevvar"]})">{e(r["severity"])}</span>'
        f'<span class="stitle">{e(r["title"])}</span></summary><div class="rbody">'
        f'<dl class="rmeta"><dt>Game</dt><dd>{e(r["game"])} ({e(r["studio"])})</dd><dt>Severity</dt><dd>{e(r["severity"])}</dd>'
        f'<dt>Reproducibility</dt><dd>{e(r["rep"])}</dd><dt>Environment</dt><dd>{e(r["env"])}</dd></dl>'
        f'<p><strong>Steps to reproduce</strong></p><ol>{steps}</ol>'
        f'<p><strong>Actual result.</strong></p><p>{e(r["actual"])}</p>'
        f'<p><strong>Expected result.</strong></p><p>{e(r["expected"])}</p>'
        f'<p><strong>Attachments.</strong></p>{vid}</div></details>')

page = f"""{HEAD}{STYLES}{EXTRA}</head><body><div class="wrap">
<nav class="crumbs"><a href="index.html">Alexander Menshikov</a><span>/</span><span>Game testing</span><span>/</span><span>Bugs I found as a player</span></nav>
<header class="casehead"><svg class="orbits" viewBox="0 0 300 180" aria-hidden="true"><ellipse cx="170" cy="85" rx="125" ry="48" transform="rotate(-12 170 85)" stroke-width="1"/><ellipse cx="170" cy="85" rx="80" ry="30" transform="rotate(-12 170 85)" stroke-width="1" stroke-dasharray="3 6"/><circle cx="170" cy="85" r="10" fill="var(--planet)"/><circle cx="52" cy="112" r="4" fill="var(--accent)"/></svg>
<div class="eyebrow">Game testing · Released games</div><h1 style="margin-top:10px">Bugs I Found as a Player</h1>
<p class="lead">Bugs I ran into while playing released games, for fun and not on a task. I recorded them when they happened and wrote the reports later.</p></header>
<section class="group" aria-label="Reports">{"".join(cards)}</section>
<p class="foot">More reports will be added as I dig them out of my recordings.</p>
</div>
<script>
document.querySelectorAll('.spd').forEach(function(g){{var v=g.closest('figure').querySelector('video');
  g.querySelectorAll('button').forEach(function(b){{b.addEventListener('click',function(){{v.playbackRate=+b.dataset.r;
    g.querySelectorAll('button').forEach(function(x){{x.setAttribute('aria-pressed',x===b)}});}});}});}});
document.querySelectorAll('details.rep').forEach(function(c){{c.addEventListener('toggle',function(){{if(!c.open) c.querySelectorAll('video').forEach(function(v){{v.pause();}});}});}});
</script></body></html>"""
(SITE / "player-bugs.html").write_text(inject(page), encoding="utf-8")
print("player-bugs.html", len(REPORTS), "reports")
