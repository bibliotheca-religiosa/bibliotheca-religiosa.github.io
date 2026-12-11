/* Visor para hojear un opúsculo: páginas como imágenes con marca de agua. */
(function () {
  var v = document.querySelector('.viewer'); if (!v) return;
  var dir = v.dataset.dir, n = +v.dataset.n;
  var L = v.querySelector('.leaf.l'), R = v.querySelector('.leaf.r');
  var count = v.querySelector('.vcount'), range = v.querySelector('.vrange');
  var page = 1;
  function src(i) { return dir + String(i).padStart(3, '0') + '.jpg'; }
  function wide() { return window.innerWidth >= 900; }
  // En doble página: la 1 sola a la derecha, luego 2-3, 4-5...
  function spread(p) {
    if (!wide()) return [p];
    if (p === 1) return [null, 1];
    var a = p % 2 === 0 ? p : p - 1;
    return [a, a + 1 <= n ? a + 1 : null];
  }
  function set(img, i) {
    if (i) { img.src = src(i); img.style.visibility = 'visible'; img.alt = String(i); }
    else { img.removeAttribute('src'); img.style.visibility = 'hidden'; }
  }
  function show() {
    var s = spread(page);
    if (s.length === 1) { set(L, s[0]); R.style.display = 'none'; L.style.display = ''; }
    else { R.style.display = ''; L.style.display = ''; set(L, s[0]); set(R, s[1]); }
    var shown = s.filter(Boolean);
    count.textContent = shown.join('–') + ' / ' + n;
    range.value = page;
    [shown[0] - 2, shown[0] - 1, shown[shown.length - 1] + 1, shown[shown.length - 1] + 2].forEach(function (i) {
      if (i >= 1 && i <= n) new Image().src = src(i);
    });
    if (history.replaceState) history.replaceState(null, '', '#' + page);
  }
  function step(d) {
    var s = spread(page).filter(Boolean);
    page = d > 0 ? s[s.length - 1] + 1 : s[0] - 1;
    if (wide() && d < 0 && page > 1 && page % 2 === 1) page -= 1;
    page = Math.max(1, Math.min(n, page)); show();
  }
  v.querySelector('.vprev').onclick = function () { step(-1); };
  v.querySelector('.vnext').onclick = function () { step(1); };
  range.oninput = function () { page = +range.value; show(); };
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') step(1); else if (e.key === 'ArrowLeft') step(-1);
  });
  var x0 = null, st = v.querySelector('.stage');
  st.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  st.addEventListener('touchend', function (e) {
    if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
  });
  st.addEventListener('dragstart', function (e) { e.preventDefault(); });
  window.addEventListener('resize', show);
  var h = parseInt(location.hash.slice(1), 10); if (h >= 1 && h <= n) page = h;
  show();
})();
