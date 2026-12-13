"""Build vault.html: the game credits gallery. Images live in img/vault/<slug>.jpg; a missing one shows a placeholder.
Usage: python3 build_vault.py <site dir>
"""
import sys as _s, pathlib as _p; _s.path.insert(0, str(_p.Path(__file__).resolve().parent)); from topbar import inject, strip
import html, pathlib, sys
site = pathlib.Path(sys.argv[1])
GAMES = [  # (slug, game, studio, group)
 ('wow','World of Warcraft: Midnight','Blizzard Entertainment','Blizzard Entertainment'),
 ('wow-forever','World of Warcraft: Forever','Blizzard Entertainment','Blizzard Entertainment'),
 ('overwatch','Overwatch','Blizzard Entertainment','Blizzard Entertainment'),
 ('diablo-2','Diablo II: Resurrected','Blizzard Entertainment','Blizzard Entertainment'),
 ('diablo-immortal','Diablo Immortal','Blizzard Entertainment','Blizzard Entertainment'),
 ('diablo-4-loh','Diablo IV: Lord of Hatred','Blizzard Entertainment','Blizzard Entertainment'),
 ('dispatch','Dispatch','AdHoc Studio','Other studios'),
 ('aliens-dark-descent','Aliens: Dark Descent','Tindalos Interactive','Other studios'),
 ('rogue-legacy-2','Rogue Legacy 2','Cellar Door Games','Other studios'),
 ('dungeon-drafters','Dungeon Drafters','Manalith Studios','Other studios'),
 ('clawpunk','CLAWPUNK','Kittens in Timespace · Translation','Other studios'),
 ('queens-domain',"Queen's Domain",'Freshly Baked Games LLC','Other studios'),
 ('clover-pit','CloverPit','Panik Arcade','Other studios'),
 ('desolus','Desolus','Mark J. Mayers','Other studios'),
 ('gambonanza','Gambonanza','Paul Giovannini (Blukulélé)','Other studios'),
 ('perfect-pencil','The Perfect Pencil','Studio Cima','Other studios'),
 ('end-of-abyss','End of Abyss','Section 9 Interactive AB','Other studios'),
 ('defender-of-the-crown','Defender of the Crown: The Legend Returns','Black Tower Basement','Other studios'),
 ('outbound','Outbound','Square Glade Games','Other studios'),
]
src = (site/'index.html').read_text(encoding='utf-8')
head_css = src[src.index(':root{'):src.index('.hero{')]
groups = []
for g in GAMES:
    if not groups or groups[-1][0] != g[3]: groups.append((g[3], []))
    groups[-1][1].append(g)
# The placeholder is made only when a screenshot fails to load, so that text-only readers
# (search engines, link previews, AI viewers) do not see "coming" under every game.
MISSING = ("var s=this.closest('.shot'),p=document.createElement('span');s.classList.add('missing');"
           "p.className='ph';p.innerHTML='<b></b>Credits screenshot coming';"
           "p.firstChild.textContent=s.querySelector('h3').textContent;this.after(p)")
cards = []
i = 0
for name, items in groups:
    tiles = []
    for slug, game, studio, _ in items:
        e = html.escape
        tiles.append(f'<figure class="shot" data-i="{i}"><button type="button" class="frame" aria-label="Open the credits of {e(game)}"><img src="img/vault/{slug}.jpg" alt="Credits of {e(game)} with my name" loading="lazy" onerror="{MISSING}"></button><figcaption><h3>{e(game)}</h3><span>{e(studio)}</span></figcaption></figure>')
        i += 1
    cards.append(f'<section><h2>{e(name)} <small>{len(items)}</small></h2><div class="gal">{"".join(tiles)}</div></section>')
page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>The Vault</title><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600&family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:ital,wght@0,400;0,600;1,400&display=swap"><style>
{head_css}
.stats{{align-items:center}}
.moby{{font:500 14px var(--body);color:var(--fg);text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:9px 14px;background:var(--surface)}}
.moby:hover{{border-color:var(--accent);color:var(--accent)}}
h2 small{{font:600 13px var(--mono);color:var(--muted);margin-left:6px;vertical-align:middle}}
.gal{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}}
.shot{{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow:hidden;display:flex;flex-direction:column;transition:border-color .15s,transform .15s}}
.shot:hover{{border-color:var(--accent);transform:translateY(-2px)}}
.frame{{all:unset;cursor:zoom-in;display:block;position:relative;aspect-ratio:16/9;background:var(--sunk)}}
.frame:focus-visible{{outline:2px solid var(--accent);outline-offset:-2px}}
.frame img{{width:100%;height:100%;object-fit:contain;display:block}}
.ph{{display:none;position:absolute;inset:0;place-content:center;text-align:center;gap:6px;font:12px var(--mono);color:var(--muted);letter-spacing:.06em;text-transform:uppercase;
  background:repeating-linear-gradient(135deg,transparent 0 14px,color-mix(in srgb,var(--line) 45%,transparent) 14px 15px)}}
.ph b{{display:block;font:600 20px var(--display);letter-spacing:.01em;text-transform:none;color:var(--fg)}}
.missing .ph{{display:grid}} .missing img{{visibility:hidden}} .missing .frame{{cursor:default}}
figcaption{{padding:14px 16px 16px;display:grid;gap:2px}}
.shot>.frame{{margin-block:auto}}
figcaption span{{font:13px var(--mono);color:var(--muted)}}
dialog{{border:0;padding:0;background:transparent;max-width:min(1400px,96vw);max-height:96vh;color:#e4eaf1}}
dialog::backdrop{{background:rgba(4,8,16,.88)}}
dialog img{{display:block;max-width:100%;max-height:calc(96vh - 64px);margin:0 auto;border-radius:6px}}
.lbbar{{display:flex;align-items:center;gap:10px;margin-top:10px;font:14px var(--body)}}
.lbbar .t{{flex:1;min-width:0}} .lbbar .t b{{font-family:var(--display);font-size:17px}} .lbbar .t span{{color:#90a2b8;margin-left:8px;font:13px var(--mono)}}
.lbbar button{{font:600 14px var(--body);color:#e4eaf1;background:#16233a;border:1px solid #2b3d55;border-radius:8px;padding:7px 14px;cursor:pointer}}
.lbbar button:hover{{border-color:#7cc4ff}}
@media (prefers-reduced-motion:reduce){{.shot{{transition:none}} .shot:hover{{transform:none}}}}
</style></head><body><div class="wrap">
<nav class="crumbs"><a href="index.html">Alexander Menshikov</a><span>/</span><span>The Vault</span></nav>
<header class="casehead"><svg class="orbits" viewBox="0 0 300 180" aria-hidden="true"><ellipse cx="170" cy="85" rx="125" ry="48" transform="rotate(-12 170 85)" stroke-width="1"/><ellipse cx="170" cy="85" rx="80" ry="30" transform="rotate(-12 170 85)" stroke-width="1" stroke-dasharray="3 6"/><circle cx="170" cy="85" r="10" fill="var(--planet)"/><circle cx="52" cy="112" r="4" fill="var(--accent)"/></svg>
<div class="eyebrow">Gameography</div>
<h1 style="margin-top:10px">The Vault</h1>
<p class="lead">Here you can find a list of incredibly wonderful companies that have credited me in their games! 💫</p>
<div class="stats"><div class="stat"><b>{len(GAMES)}</b><span>games</span></div><a class="moby" href="https://www.mobygames.com/person/311678/alexander-menshikov/credits/" target="_blank" rel="noopener">My profile on MobyGames ↗</a></div>
</header>
{"".join(cards)}
<p class="foot">Game titles and credits screens belong to their studios.</p>
</div>
<dialog id="lb" aria-label="Credits screenshot"><img alt=""><div class="lbbar"><div class="t"><b></b><span></span></div><button type="button" data-d="-1" aria-label="Previous">←</button><button type="button" data-d="1" aria-label="Next">→</button><button type="button" data-x aria-label="Close">Close</button></div></dialog>
<script>
(function(){{
  var shots=[].slice.call(document.querySelectorAll('.shot')), lb=document.getElementById('lb'), img=lb.querySelector('img'), cur=0;
  function ok(){{return shots.filter(function(s){{return !s.classList.contains('missing')}})}}
  function show(s){{cur=ok().indexOf(s); var i=s.querySelector('img'); img.src=i.src; img.alt=i.alt; lb.querySelector('.t b').textContent=s.querySelector('h3').textContent; lb.querySelector('.t span').textContent=s.querySelector('figcaption span').textContent; if(!lb.open) lb.showModal();}}
  shots.forEach(function(s){{s.querySelector('.frame').addEventListener('click',function(){{ if(!s.classList.contains('missing')) show(s); }});}});
  lb.addEventListener('click',function(e){{ var b=e.target.closest('button'); if(e.target===lb||(b&&b.hasAttribute('data-x'))) lb.close(); else if(b){{ var a=ok(); show(a[(cur+ +b.dataset.d+a.length)%a.length]); }} }});
  document.addEventListener('keydown',function(e){{ if(!lb.open) return; var a=ok(); if(e.key==='ArrowRight') show(a[(cur+1)%a.length]); if(e.key==='ArrowLeft') show(a[(cur-1+a.length)%a.length]); }});
}})();
</script></body></html>'''
(site/'vault.html').write_text(inject(page), encoding='utf-8')
print('ok', len(GAMES))
