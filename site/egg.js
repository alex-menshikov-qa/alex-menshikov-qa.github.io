/* Easter eggs, on every page:
   - a hello for whoever opens the browser console;
   - the SSI-1 shuttle flies across the screen after the Konami code (↑↑↓↓←→←→BA)
     or, on a phone, after five quick taps on the hint at the bottom of the home page. */
(function () {
  var accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#7cc4ff';

  console.log(
    '%cFellow QA, huh? Well hello.%c\nNo bugs on this page, I checked. Probably.\nFound one anyway? You know where to find me: menshikovwork@gmail.com',
    'font:600 15px/1.6 sans-serif;color:' + accent,
    'font:13px/1.6 sans-serif'
  );

  var LINE = '#8794a6';
  var SHUTTLE =
    '<svg viewBox="0 0 220 90" width="220" height="90" aria-hidden="true">' +
    '<defs><linearGradient id="egg-flame" x1="1" x2="0"><stop offset="0" stop-color="#fff6c8"/><stop offset=".35" stop-color="#ffb347"/><stop offset="1" stop-color="#ff5e3a" stop-opacity="0"/></linearGradient></defs>' +
    '<g class="egg-flame"><path d="M36 38 L0 45 L36 52 Z" fill="url(#egg-flame)"/></g>' +
    '<g stroke="' + LINE + '" stroke-width="1.2" stroke-linejoin="round">' +
    '<path d="M86 52 L60 80 L104 80 L128 52 Z" fill="#c9d3e0"/>' +                        // wing
    '<path d="M58 30 L44 6 L62 6 L86 30 Z" fill="#c9d3e0"/>' +                            // tail fin
    '<rect x="34" y="34" width="10" height="22" rx="2" fill="#5b6778"/>' +                // engine
    '<path d="M42 30 H160 C190 30 210 40 214 45 C210 50 190 60 160 60 H42 Z" fill="#f4f7fb"/>' + // body
    '</g>' +
    '<path d="M43 49 H190 C184 54 174 58 160 59 H43 Z" fill="#dde4ee"/>' +                // belly shade
    '<path d="M182 36 C196 38 206 42 210 45 L184 45 Z" fill="#1d3a5c"/>' +                // cockpit
    '<rect x="60" y="40" width="96" height="4" rx="2" fill="' + accent + '"/>' +          // stripe
    '<text x="104" y="56" font-family="monospace" font-size="7" fill="#7b8797" text-anchor="middle">SSI-1</text>' +
    '</svg>';

  var css = document.createElement('style');
  css.textContent =
    '.egg-ship{position:fixed;left:0;top:0;z-index:2147483000;pointer-events:none;will-change:transform;transform-origin:110px 45px}' +
    '.egg-flame{transform-origin:36px 45px;animation:egg-flick .09s infinite alternate}' +
    '@keyframes egg-flick{from{transform:scaleX(.8)}to{transform:scaleX(1.15)}}' +
    '@media (prefers-reduced-motion:reduce){.egg-flame{animation:none}}' +
    '.egg-trail{position:fixed;left:0;top:0;z-index:2147482999;pointer-events:none;width:100vw;height:100vh}' +
    '.egg-trail path{fill:none;stroke:' + accent + ';stroke-width:2;stroke-dasharray:2 10;stroke-linecap:round}';
  document.head.appendChild(css);

  var flying = false;

  function fly() {
    if (flying) return;
    flying = true;
    var w = innerWidth, h = innerHeight, size = w < 600 ? .6 : 1; // smaller on phones
    var ship = document.createElement('div');
    ship.className = 'egg-ship';
    ship.innerHTML = SHUTTLE;
    document.body.appendChild(ship);

    // Reduced motion: the shuttle just appears in the middle for a moment, no flight.
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) {
      ship.style.transform = 'translate(' + (w / 2 - 110) + 'px,' + (h / 2 - 45) + 'px) scale(' + size + ')';
      ship.animate([{ opacity: 0 }, { opacity: 1, offset: .2 }, { opacity: 1, offset: .8 }, { opacity: 0 }], { duration: 2000 })
        .onfinish = function () { ship.remove(); flying = false; };
      return;
    }

    var svgNS = 'http://www.w3.org/2000/svg';
    var trail = document.createElementNS(svgNS, 'svg');
    trail.setAttribute('class', 'egg-trail');
    var path = document.createElementNS(svgNS, 'path');
    trail.appendChild(path);
    document.body.insertBefore(trail, ship);

    // A gentle arc from the bottom left to the top right.
    var p0 = [-240, h * .82], p1 = [w * .45, h * .95], p2 = [w * .6, h * .1], p3 = [w + 60, h * .18];
    function at(t) {
      var u = 1 - t;
      return [0, 1].map(function (i) {
        return u * u * u * p0[i] + 3 * u * u * t * p1[i] + 3 * u * t * t * p2[i] + t * t * t * p3[i];
      });
    }

    var points = [], duration = Math.max(2400, Math.min(3600, w * 2.6)), start = performance.now();
    function frame(now) {
      var t = Math.min(1, (now - start) / duration);
      var e = t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; // ease in and out
      var a = at(e), b = at(Math.min(1, e + .01));
      var angle = Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI;
      ship.style.transform = 'translate(' + (a[0] - 110) + 'px,' + (a[1] - 45) + 'px) rotate(' + angle + 'deg) scale(' + size + ')';
      points.push(a[0] + ',' + a[1]);
      path.setAttribute('d', 'M' + points.join(' L'));
      if (t < 1) return requestAnimationFrame(frame);
      ship.remove();
      trail.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 1200 }).onfinish = function () {
        trail.remove();
        flying = false;
      };
    }
    requestAnimationFrame(frame);
  }

  // Konami code by physical keys (e.code), so the keyboard layout and Caps Lock do not matter.
  var konami = 'ArrowUp ArrowUp ArrowDown ArrowDown ArrowLeft ArrowRight ArrowLeft ArrowRight KeyB KeyA', keys = [];
  document.addEventListener('keydown', function (e) {
    keys.push(e.code);
    if (keys.length > 10) keys.shift();
    if (keys.join(' ') === konami) { keys = []; fly(); }
  });

  // Five quick taps on an element marked data-egg-tap (the phone hint on the home page).
  var taps = [];
  document.addEventListener('click', function (e) {
    if (!e.target.closest('[data-egg-tap]')) return;
    var now = Date.now();
    taps = taps.filter(function (t) { return now - t < 2000; });
    taps.push(now);
    if (taps.length >= 5) { taps = []; fly(); }
  });
})();
