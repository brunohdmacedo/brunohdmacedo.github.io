/* erro.js — página 404: mostra o endereço pedido, sugere a página mais parecida e anima um pacote de onda
   que bate numa barreira com "404" escrito e quase todo volta (ilustração, não um cálculo). */
(function () {
  'use strict';
  var PAGS = ['/', '/sobre.html', '/pesquisa.html', '/laboratorio.html', '/software.html', '/trajetoria.html', '/producao.html', '/github.html', '/contato.html', '/brumare/', '/brumare/tutorial.html', '/capivatech/'];
  function dist(a, b) {
    var m = a.length, n = b.length, d = [], i, j;
    for (i = 0; i <= m; i++) { d[i] = [i]; } for (j = 1; j <= n; j++) d[0][j] = j;
    for (i = 1; i <= m; i++) for (j = 1; j <= n; j++) d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[m][n];
  }
  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.erro = function (main) {
    var cam = decodeURIComponent(location.pathname || '/');
    if (cam === '/404.html') cam = '/' + (location.search ? location.search.slice(1) : '…');
    var curto = cam.length > 48 ? cam.slice(0, 45) + '…' : cam;
    ['#caminho404', '#caminho404b'].forEach(function (s) { var e = main.querySelector(s); if (e) e.textContent = curto; });
    // sugestão: página de nome mais parecido (ignora extensão e maiúsculas)
    var limpo = cam.toLowerCase().replace(/\.html?$/, '').replace(/\/index$/, '/'), melhor = null, dm = 1e9;
    PAGS.forEach(function (p) { var q = p.replace(/\.html$/, ''), d = dist(limpo, q); if (d < dm) { dm = d; melhor = p; } });
    if (melhor && dm <= Math.max(3, Math.floor(limpo.length / 3)) && limpo !== '/…') {
      var a = main.querySelector('#sugLink404'); a.href = melhor; a.textContent = melhor; main.querySelector('#sugestao404').hidden = false;
    }
    // animação: |ψ|² de um pacote gaussiano refletido por uma barreira; uma fração pequena atravessa
    var cv = main.querySelector('#onda404'); if (!cv) return;
    var cx = cv.getContext('2d'), red = matchMedia('(prefers-reduced-motion: reduce)').matches, raf = 0, vivo = true, W, H, t0 = performance.now();
    function medir() { var r = cv.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); W = r.width; H = r.height; cv.width = W * d; cv.height = H * d; cx.setTransform(d, 0, 0, d, 0, 0); }
    function quadro(agora) {
      raf = 0; if (!vivo) return;
      var C = window.CORES(), T = red ? 2.2 : ((agora - t0) / 1000) % 7, x0 = Math.max(W * 0.54, 780), xb = x0 + (W - x0) * 0.6, lb = Math.max(56, (W - x0) * 0.13), y0 = H * 0.7, A = H * 0.42;
      cx.clearRect(0, 0, W, H);
      // barreira com o 404
      cx.fillStyle = window.rgba(C.violeta, 0.12); cx.fillRect(xb, H * 0.14, lb, y0 - H * 0.14);
      cx.strokeStyle = window.rgba(C.violeta, 0.55); cx.lineWidth = 1.5; cx.strokeRect(xb, H * 0.14, lb, y0 - H * 0.14);
      cx.save(); cx.translate(xb + lb / 2, (H * 0.14 + y0) / 2); cx.rotate(-Math.PI / 2);
      cx.fillStyle = window.rgba(C.violeta, 0.7); cx.font = '600 ' + Math.round(lb * 0.62) + 'px "Bricolage Grotesque", sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText('404', 0, 0); cx.restore();
      // eixo
      cx.strokeStyle = window.rgba(C.suave, 0.35); cx.lineWidth = 1; cx.beginPath(); cx.moveTo(x0, y0); cx.lineTo(W, y0); cx.stroke();
      // pacote: incidente até bater (t < 3), depois refletido (R ≈ 0.94) e transmitido (T ≈ 0.06)
      var v = (xb - x0 - 60) / 3, s = Math.max(22, (W - x0) * 0.045), k = 0.25, partes = [];
      if (T < 3) partes.push({c: x0 + 60 + v * T, a: 1, dir: 1});
      else { partes.push({c: xb - v * (T - 3), a: 0.94, dir: -1}); partes.push({c: xb + lb + v * 0.8 * (T - 3), a: 0.06, dir: 1}); }
      [['ψ', C.ciano, 1], ['re', C.ouro, 0]].forEach(function (cfg) {
        cx.beginPath();
        for (var x = x0; x <= W; x += 2) {
          var y = 0;
          partes.forEach(function (p) { var g = Math.exp(-Math.pow(x - p.c, 2) / (2 * s * s)); y += cfg[2] ? p.a * g * g : Math.sqrt(p.a) * g * Math.cos(k * (x - p.c) * p.dir); });
          var py = cfg[2] ? y0 - A * y : y0 - A * 0.35 * y;
          if (x >= xb && x <= xb + lb && T >= 3 && T < 3.25) py = y0 - A * 0.02;
          x > x0 ? cx.lineTo(x, py) : cx.moveTo(x, py);
        }
        cx.strokeStyle = window.rgba(cfg[1], cfg[2] ? 0.95 : 0.45); cx.lineWidth = cfg[2] ? 2.4 : 1.4; cx.stroke();
        if (cfg[2]) { cx.lineTo(W, y0); cx.lineTo(x0, y0); cx.closePath(); cx.fillStyle = window.rgba(C.ciano, 0.12); cx.fill(); }
      });
      cx.font = 'italic 15px "STIX Two Text", Georgia, serif'; cx.fillStyle = window.rgba(C.suave, 0.85); cx.textAlign = 'left'; cx.textBaseline = 'top';
      cx.fillText('|ψ(x,t)|²', x0 + 90, H * 0.14); cx.textAlign = 'right'; cx.fillText('V₀', xb - 8, H * 0.14);
      var g = cx.createLinearGradient(x0, 0, x0 + 80, 0); g.addColorStop(0, window.rgba(C.fundo, 1)); g.addColorStop(1, window.rgba(C.fundo, 0));
      cx.globalCompositeOperation = 'destination-out'; cx.fillStyle = 'rgba(0,0,0,1)'; var gg = cx.createLinearGradient(x0, 0, x0 + 70, 0); gg.addColorStop(0, 'rgba(0,0,0,1)'); gg.addColorStop(1, 'rgba(0,0,0,0)'); cx.fillStyle = gg; cx.fillRect(x0 - 2, 0, 72, H); cx.globalCompositeOperation = 'source-over';
      if (!red) raf = requestAnimationFrame(quadro);
    }
    var aoRes = function () { medir(); if (red) quadro(0); }, aoTema = function () { if (red) quadro(0); };
    addEventListener('resize', aoRes); addEventListener('tema', aoTema);
    medir(); raf = requestAnimationFrame(quadro);
    return function () { vivo = false; cancelAnimationFrame(raf); removeEventListener('resize', aoRes); removeEventListener('tema', aoTema); };
  };
})();
