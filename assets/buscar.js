/* Buscador de texto completo de los Documenta (índice estático generado por _build/search_index.py). */
(function () {
  var box = document.querySelector('.sresults'); if (!box) return;
  var T = JSON.parse(box.dataset.t), base = box.dataset.index, root = box.dataset.root;
  var form = document.querySelector('.dsearch.big'), qi = form.q, li = form.l;
  var cache = {}, PAGE = 50;

  // Normaliza carácter por carácter (minúsculas, sin acentos) para que las posiciones coincidan con el original.
  function norm(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s[i].normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
      if (c === '‐' || c === '‑') c = '-';
      out += c.length === 1 ? c : s[i].toLowerCase()[0] || ' ';
    }
    return out;
  }
  function terms(q) {
    var t = [], re = /["«“„]([^"»”“]+)["»”“]|(\S+)/g, m;
    while ((m = re.exec(q))) {
      var w = norm((m[1] || m[2]).trim()).replace(/^[.,;:!?()]+|[.,;:!?()]+$/g, '');
      if (w.length > 1 || /\d/.test(w)) t.push(w);
    }
    return t;
  }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function load(l) {
    if (cache[l]) return Promise.resolve(cache[l]);
    return fetch(base + 'index-' + l + '.json').then(function (r) { return r.json(); }).then(function (ix) {
      ix.n = ix.e.map(function (e) { return norm(e[3]); });
      return (cache[l] = ix);
    });
  }
  function snippet(text, ntext, ts) {
    var first = text.length;
    ts.forEach(function (t) { var i = ntext.indexOf(t); if (i >= 0 && i < first) first = i; });
    var a = Math.max(0, first - 110), b = Math.min(text.length, first + 230);
    if (a > 0) { var sp = text.indexOf(' ', a); if (sp > 0 && sp < first) a = sp + 1; }
    if (b < text.length) { var sp2 = text.lastIndexOf(' ', b); if (sp2 > first) b = sp2; }
    var seg = text.slice(a, b), nseg = ntext.slice(a, b), marks = [];
    ts.forEach(function (t) { var i = 0; while ((i = nseg.indexOf(t, i)) >= 0) { marks.push([i, i + t.length]); i += t.length; } });
    marks.sort(function (x, y) { return x[0] - y[0]; });
    var html = '', pos = 0;
    marks.forEach(function (m) { if (m[0] < pos) return; html += esc(seg.slice(pos, m[0])) + '<mark>' + esc(seg.slice(m[0], m[1])) + '</mark>'; pos = m[1]; });
    html += esc(seg.slice(pos));
    return (a > 0 ? '… ' : '') + html + (b < text.length ? ' …' : '');
  }
  function run() {
    var q = qi.value.trim(), l = li.value, ts = terms(q);
    if (!ts.length) { box.innerHTML = ''; return; }
    box.innerHTML = '<p class="small">' + T.loading + '</p>';
    load(l).then(function (ix) {
      var hits = [];
      for (var i = 0; i < ix.e.length; i++) {
        var n = ix.n[i], ok = true;
        for (var k = 0; k < ts.length; k++) if (n.indexOf(ts[k]) < 0) { ok = false; break; }
        if (ok) hits.push(i);
      }
      if (!hits.length) { box.innerHTML = '<p class="snone">' + T.none + '</p>'; return; }
      var docs = {}; hits.forEach(function (i) { docs[ix.e[i][0]] = 1; });
      var nd = Object.keys(docs).length;
      var head = '<p class="scount">' + hits.length + ' ' + (hits.length === 1 ? T.n1 : T.nn) + ' ' + T['in'] + ' ' + nd + ' ' + (nd === 1 ? T.docs1 : T.docsn) + '</p>';
      var shown = 0, list = document.createElement('ol'); list.className = 'slist';
      box.innerHTML = head; box.appendChild(list);
      var more = document.createElement('button'); more.className = 'button ghost smore'; more.textContent = T.more;
      function render() {
        var lastDoc = list.dataset.last, html = '';
        hits.slice(shown, shown + PAGE).forEach(function (i) {
          var e = ix.e[i], d = ix.docs[e[0]], href = root + d[1] + 'hojear/#' + e[1];
          if (String(e[0]) !== lastDoc) { html += '<li class="sdoc"><a href="' + root + d[1] + '">' + esc(d[0]) + '</a></li>'; lastDoc = String(e[0]); }
          html += '<li class="shit"><a href="' + href + '"><span class="sref">' + (e[2] ? T.para + ' ' + e[2] + ' · ' : '') + T.page + ' ' + e[1] + '</span>' +
                  '<span class="stext">' + snippet(e[3], ix.n[i], ts) + '</span></a></li>';
        });
        list.dataset.last = lastDoc; list.insertAdjacentHTML('beforeend', html);
        shown += PAGE;
        if (shown < hits.length) box.appendChild(more); else if (more.parentNode) more.remove();
      }
      more.onclick = render; render();
    }).catch(function () { box.innerHTML = '<p class="snone">—</p>'; });
  }
  var p = new URLSearchParams(location.search);
  if (p.get('q')) qi.value = p.get('q');
  if (p.get('l') && [].some.call(li.options, function (o) { return o.value === p.get('l'); })) li.value = p.get('l');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    history.replaceState(null, '', '?q=' + encodeURIComponent(qi.value) + '&l=' + li.value);
    run();
  });
  li.addEventListener('change', run);
  run();
})();
