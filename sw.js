/* sw.js — brunohdmacedo.tech: visitas seguintes mais rápidas e leitura sem internet.
   Páginas e dados: rede primeiro (sempre a versão nova), cópia guardada se não houver rede.
   CSS, JS, fontes e imagens: cópia guardada na hora e atualizada em segundo plano.
   O BrUMaRe (/brumare/) e outros sites não passam por aqui. */
var VERSAO = 'site-f408b88162';
var BASE = ['./', 'index.html', 'sobre.html', 'pesquisa.html', 'laboratorio.html', 'software.html', 'trajetoria.html',
  'producao.html', 'github.html', 'contato.html', 'log.html', '404.html', 'assets/site.css', 'assets/favicon.svg',
  'assets/js/i18n.js', 'assets/js/site.js', 'assets/js/terminal.js', 'assets/js/campo.js', 'assets/js/cristal.js',
  'assets/js/lab.js', 'assets/js/github.js', 'assets/js/log.js', 'assets/js/erro.js',
  'assets/fonts/IBMPlexSans-400.woff2', 'assets/fonts/BricolageGrotesque-wght.woff2', 'assets/fonts/JetBrainsMono.woff2'];

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(VERSAO).then(function (c) { return c.addAll(BASE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k !== VERSAO; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});
self.addEventListener('fetch', function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || u.pathname.indexOf('/brumare/') === 0) return;
  var pagina = r.mode === 'navigate' || /\.html$|\/$|\.json$|\.txt$/.test(u.pathname);
  if (pagina) {
    e.respondWith(fetch(r).then(function (resp) {
      if (resp.ok) { var cp = resp.clone(); caches.open(VERSAO).then(function (c) { c.put(r, cp); }); }
      return resp;
    }).catch(function () {
      return caches.match(r).then(function (m) { return m || caches.match('404.html'); });
    }));
    return;
  }
  e.respondWith(caches.match(r).then(function (m) {
    var rede = fetch(r).then(function (resp) {
      if (resp.ok) { var cp = resp.clone(); caches.open(VERSAO).then(function (c) { c.put(r, cp); }); }
      return resp;
    });
    return m || rede;
  }));
});
