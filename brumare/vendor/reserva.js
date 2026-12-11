/* BrUMaRe 3.0.6 — reserva das bibliotecas de gráficos.
   O Plotly e o JSZip vêm do CDN com "defer": a página aparece antes deles (3,5 MB). Este arquivo roda logo
   depois e, se o CDN falhou, carrega o segundo CDN ou as cópias da pasta vendor/ antes do resto do programa. */
(function () {
  function sinc(u) {                                   // carrega na hora (servidor http/https)
    try {
      var x = new XMLHttpRequest(); x.open('GET', u, false); x.send();
      if ((x.status === 200 || x.status === 0) && x.responseText) { (0, eval)(x.responseText); return true; }
    } catch (e) {}
    return false;
  }
  function depois(u) { var s = document.createElement('script'); s.src = u; document.head.appendChild(s); }   // file://
  if (!window.Plotly && !sinc('https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.27.0/plotly.min.js') && !sinc('vendor/plotly.min.js')) depois('vendor/plotly.min.js');
  if (!window.JSZip && !sinc('vendor/jszip.min.js')) depois('vendor/jszip.min.js');
  addEventListener('load', function () {
    setTimeout(function () {
      if (window.Plotly) return;
      var d = document.createElement('div');
      d.style.cssText = 'position:fixed;top:0;left:0;right:0;z-index:9999;padding:10px 16px;background:#b00020;color:#fff;font:14px system-ui';
      d.textContent = 'Não foi possível carregar a biblioteca de gráficos (Plotly): sem internet e sem a pasta vendor/. Abra o index.html de dentro da pasta do BrUMaRe ou conecte-se à internet.';
      document.body.appendChild(d);
    }, 1500);
  });
})();
