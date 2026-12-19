/* Visor «hojear»: páginas como imágenes con marca de agua (opuscula)
   o dibujadas desde el PDF con pdf.js (documenta). Con zoom. */
(function () {
  var v = document.querySelector('.viewer'); if (!v) return;
  var dir = v.dataset.dir, n = +v.dataset.n, pdfUrl = v.dataset.pdf, skip = +(v.dataset.skip || 0), wm = v.dataset.wm;
  var L = v.querySelector('.leaf.l'), R = v.querySelector('.leaf.r');
  var count = v.querySelector('.vcount'), range = v.querySelector('.vrange');
  var st = v.querySelector('.stage'), sc = v.querySelector('.scroll') || st, sp = v.querySelector('.spread');
  var ZS = [1, 1.5, 2, 2.5, 3], zi = 0, page = 1, doc = null, cache = {};
  function zoom() { return ZS[zi]; }

  // --- fuente de las páginas ---
  function jpg(i) { return dir + String(i).padStart(3, '0') + '.jpg'; }
  function render(i) {          // devuelve una promesa con la URL de la página i
    var key = i + '@' + zoom();
    if (cache[key]) return cache[key];
    cache[key] = doc.getPage(i + skip).then(function (pg) {
      var h = Math.min(window.innerHeight * 0.78, 992) * zoom() * Math.min(window.devicePixelRatio || 1, 2);
      var vp0 = pg.getViewport({ scale: 1 }), vp = pg.getViewport({ scale: Math.max(1, h / vp0.height) });
      var cv = document.createElement('canvas'); cv.width = vp.width; cv.height = vp.height;
      return pg.render({ canvasContext: cv.getContext('2d'), viewport: vp }).promise.then(function () {
        if (wm) mark(cv);
        return new Promise(function (ok) { cv.toBlob(function (b) { ok(URL.createObjectURL(b)); }, 'image/jpeg', 0.9); });
      });
    });
    return cache[key];
  }
  // marca de agua (opuscula vistos desde el PDF): la misma que _build/pages.py quema en los JPG
  function mark(cv) {
    var c = cv.getContext('2d'), w = cv.width, h = cv.height;
    c.save(); c.translate(w / 2, h / 2); c.rotate(-55 * Math.PI / 180);
    c.font = Math.round(w * 0.075) + 'px Cinzel, serif'; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = wm; c.globalAlpha = 30 / 255; c.fillText('BIBLIOTHECA · RELIGIOSA', 0, 0); c.restore();
    c.save(); c.font = Math.round(w * 0.018) + 'px Cinzel, serif'; c.textAlign = 'center'; c.fillStyle = wm; c.globalAlpha = 70 / 255;
    c.fillText('bibliotheca-religiosa.github.io', w / 2, h - w * 0.02); c.restore();
  }
  function src(i) { return pdfUrl ? render(i) : Promise.resolve(jpg(i)); }
  function preload(i) { if (pdfUrl) render(i); else new Image().src = jpg(i); }

  function wide() { return window.innerWidth >= 900 && zoom() === 1; }
  // En doble página: la 1 sola a la derecha, luego 2-3, 4-5...
  function spread(p) {
    if (!wide()) return [p];
    if (p === 1) return [null, 1];
    var a = p % 2 === 0 ? p : p - 1;
    return [a, a + 1 <= n ? a + 1 : null];
  }
  var tick = 0;
  function set(img, i, t) {
    if (!i) { img.removeAttribute('src'); img.style.visibility = 'hidden'; return; }
    src(i).then(function (u) { if (t !== tick) return; img.src = u; img.style.visibility = 'visible'; img.alt = String(i); });
  }
  function show() {
    var t = ++tick, s = spread(page);
    v.classList.toggle('zoomed', zoom() > 1);
    sp.style.height = zoom() > 1 ? 'calc(min(78vh, 62rem) * ' + zoom() + ')' : '';
    if (s.length === 1) { set(L, s[0], t); R.style.display = 'none'; L.style.display = ''; }
    else { R.style.display = ''; L.style.display = ''; set(L, s[0], t); set(R, s[1], t); }
    var shown = s.filter(Boolean);
    count.textContent = shown.join('–') + ' / ' + n;
    range.max = n; range.value = page;
    [shown[0] - 1, shown[shown.length - 1] + 1, shown[shown.length - 1] + 2].forEach(function (i) {
      if (i >= 1 && i <= n) preload(i);
    });
    if (history.replaceState) history.replaceState(null, '', '#' + page);
  }
  function step(d) {
    var s = spread(page).filter(Boolean);
    page = d > 0 ? s[s.length - 1] + 1 : s[0] - 1;
    if (wide() && d < 0 && page > 1 && page % 2 === 1) page -= 1;
    page = Math.max(1, Math.min(n, page)); sc.scrollTop = 0; show();
  }
  function setZoom(k) {
    k = Math.max(0, Math.min(ZS.length - 1, k)); if (k === zi) return;
    var fx = sc.scrollWidth > sc.clientWidth ? (sc.scrollLeft + sc.clientWidth / 2) / sc.scrollWidth : 0.5;
    var fy = sc.scrollHeight > sc.clientHeight ? (sc.scrollTop + sc.clientHeight / 2) / sc.scrollHeight : 0;
    zi = k; show();
    sc.scrollLeft = fx * sc.scrollWidth - sc.clientWidth / 2;
    sc.scrollTop = fy * sc.scrollHeight - (fy ? sc.clientHeight / 2 : 0);
  }

  v.querySelector('.vprev').onclick = function () { step(-1); };
  v.querySelector('.vnext').onclick = function () { step(1); };
  var zin = v.querySelector('.vzin'), zout = v.querySelector('.vzout');
  if (zin) zin.onclick = function () { setZoom(zi + 1); };
  if (zout) zout.onclick = function () { setZoom(zi - 1); };
  range.oninput = function () { page = +range.value; show(); };
  document.addEventListener('keydown', function (e) {
    var fw = document.documentElement.dir === 'rtl' ? 'ArrowLeft' : 'ArrowRight', bw = fw === 'ArrowLeft' ? 'ArrowRight' : 'ArrowLeft';
    if (e.key === fw) step(1); else if (e.key === bw) step(-1);
    else if (e.key === '+' || e.key === '=') setZoom(zi + 1); else if (e.key === '-') setZoom(zi - 1);
  });
  // gesto: deslizar para pasar página (sin zoom); arrastrar para mover la página ampliada
  var x0 = null;
  st.addEventListener('touchstart', function (e) { x0 = zoom() > 1 || e.touches.length > 1 ? null : e.touches[0].clientX; }, { passive: true });
  st.addEventListener('touchend', function (e) {
    if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
  });
  var drag = null;
  sc.addEventListener('mousedown', function (e) { if (zoom() > 1) { drag = [e.clientX, e.clientY, sc.scrollLeft, sc.scrollTop]; e.preventDefault(); } });
  window.addEventListener('mousemove', function (e) { if (drag) { sc.scrollLeft = drag[2] - (e.clientX - drag[0]); sc.scrollTop = drag[3] - (e.clientY - drag[1]); } });
  window.addEventListener('mouseup', function () { drag = null; });
  st.addEventListener('dragstart', function (e) { e.preventDefault(); });
  sc.addEventListener('dblclick', function () { setZoom(zoom() > 1 ? 0 : 2); });
  var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { cache = {}; show(); }, 200); });

  function start() {
    var h = parseInt(location.hash.slice(1), 10); if (h >= 1 && h <= n) page = h;
    show();
  }
  if (!pdfUrl) return start();
  count.textContent = '…';
  var lib = v.dataset.lib, s = document.createElement('script');
  s.src = lib + 'pdf.min.js';
  s.onload = function () {
    pdfjsLib.GlobalWorkerOptions.workerSrc = lib + 'pdf.worker.min.js';
    var go = function () { pdfjsLib.getDocument(pdfUrl).promise.then(function (d) { doc = d; n = d.numPages - skip; start(); }); };
    if (wm && document.fonts && document.fonts.load) document.fonts.load('40px Cinzel').then(go, go); else go();
  };
  document.head.appendChild(s);
})();
