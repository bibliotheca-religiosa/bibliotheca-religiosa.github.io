/* Contador de visitas (GoatCounter: sin cookies, no identifica a nadie).
   Único sitio donde se escribe el nombre de la cuenta: cambiarlo aquí basta.
   Las páginas se cuentan solas; cada descarga de un PDF, como evento «PDF: archivo».
   Para no contar las visitas propias, abrir una vez el sitio con #toggle-goatcounter al final. */
(function () {
  var CUENTA = 'bibliotheca-religiosa';
  window.goatcounter = { endpoint: 'https://' + CUENTA + '.goatcounter.com/count' };
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://gc.zgo.at/count.js';
  document.head.appendChild(s);

  function pdf(ev) {
    if (ev.type === 'auxclick' && ev.button !== 1) return;
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a || !/\.pdf$/i.test(a.pathname) || !window.goatcounter.count) return;
    var f = a.pathname.split('/').pop();
    try { f = decodeURIComponent(f); } catch (e) { /* se deja tal cual */ }
    window.goatcounter.count({ path: 'PDF: ' + f, title: document.title, event: true });
  }
  document.addEventListener('click', pdf);
  document.addEventListener('auxclick', pdf);
})();

/* Sitio oculto a los buscadores: respaldo por si alguna página se publicara sin la
   etiqueta «noindex» que pone _build/build.py. Quitar si se abre el sitio a Google. */
(function () {
  if (document.querySelector('meta[name="robots"]')) return;
  var m = document.createElement('meta');
  m.name = 'robots';
  m.content = 'noindex, nofollow, noarchive, noimageindex';
  document.head.appendChild(m);
})();
