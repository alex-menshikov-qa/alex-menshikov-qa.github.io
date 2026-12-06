"""Thin bar at the top of every inner page: appears once the page title scrolls away.
   '← Alexander Menshikov / Game testing / <b>Page title</b>'. Built from the page's own crumbs and <h1>.
Usage: python3 topbar.py <file.html> ...   (idempotent; generators call inject() too)
"""
import re, sys, pathlib

MARK = "<!--topbar-->"
SNIPPET = MARK + r"""<style>
.tbar{position:fixed;top:0;left:0;right:0;z-index:20;background:var(--bg);
  border-bottom:1px solid var(--line);transform:translateY(-100%);transition:transform .18s ease;visibility:hidden}
.tbar.on{transform:none;visibility:visible}
.tbar .in{max-width:1080px;margin:0 auto;padding:9px max(16px,env(safe-area-inset-right,0px)) 9px max(16px,env(safe-area-inset-left,0px));display:flex;gap:8px;align-items:center;
  font:13px var(--mono);color:var(--muted);white-space:nowrap;overflow:hidden}
.tbar a{color:var(--muted);text-decoration:none}
.tbar a:hover{color:var(--accent)}
.tbar .home{font-weight:600}
.tbar b{font:600 14px var(--display);color:var(--fg);overflow:hidden;text-overflow:ellipsis;min-width:0}
.tbar .mid{overflow:hidden;text-overflow:ellipsis;min-width:0;flex-shrink:1}
body.tb-on .navbar,body.tb-on .filters{top:var(--tbh,40px)!important;box-shadow:0 -24px 0 var(--bg)}  /* while scrolling the sticky bar can trail the fixed one by a few px: paint the seam */
body.tb-on .zbody>.sw{top:calc(var(--navh,60px) + var(--tbh,40px) + 16px)!important}
@media (max-width:760px){.tbar .mid{display:none}}
@media (prefers-reduced-motion:reduce){.tbar{transition:none}}
</style>
<script>
(function(){
  var cr=document.querySelector('nav.crumbs'), h1=document.querySelector('h1'); if(!cr||!h1) return;
  var links=[].slice.call(cr.children).filter(function(x){return x.tagName==='A'||(x.tagName==='SPAN'&&x.textContent.trim()!=='/');});
  var home=links.shift(), mid=links.slice(0,-1).map(function(x){return x.textContent.trim();});
  var bar=document.createElement('div'); bar.className='tbar'; bar.setAttribute('aria-hidden','true');
  bar.innerHTML='<div class="in"><a class="home" href="'+home.getAttribute('href')+'" tabindex="-1">← '+home.textContent.trim()+'</a>'
    +(mid.length?'<span class="mid">/ '+mid.join(' / ')+'</span>':'')+'<span>/</span><b></b></div>';
  bar.querySelector('b').textContent=h1.textContent.trim();
  document.body.appendChild(bar);
  function h(){document.documentElement.style.setProperty('--tbh',bar.offsetHeight+'px');}
  h(); window.addEventListener('resize',h);
  if(window.ResizeObserver) new ResizeObserver(h).observe(bar);          // the font arrives later and makes the bar taller
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(h);
  new IntersectionObserver(function(e){var on=!e[0].isIntersecting&&e[0].boundingClientRect.top<0;
    bar.classList.toggle('on',on); document.body.classList.toggle('tb-on',on);}).observe(h1);
})();
</script>"""

def strip(html):
    return re.sub(re.escape(MARK) + r".*?</script>", "", html, flags=re.S)

def inject(html):
    html = strip(html)
    i = html.rindex("</body>")
    return html[:i] + SNIPPET + html[i:]

if __name__ == "__main__":
    for f in sys.argv[1:]:
        p = pathlib.Path(f); p.write_text(inject(p.read_text(encoding="utf-8")), encoding="utf-8"); print("topbar:", p.name)
