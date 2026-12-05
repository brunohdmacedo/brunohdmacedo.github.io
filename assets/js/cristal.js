/* cristal.js — página de pesquisa: supercélula 2×2×2 de MgH₂ rutilo (P4₂/mnm) com um dopante no sítio central de Mg.
   Projeção em perspectiva leve, arraste para girar. */
(function () {
  'use strict';
  var a = 4.517, c = 3.021, u = 0.304;
  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.pesquisa = function (main) {
    var cv = main.querySelector('#cristal'); if (!cv) return;
    var cx = cv.getContext('2d'), reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var at = [], lig = [], yaw = 0.7, pitch = -0.38, arrasto = null, raf = 0, vis = true, C;
    var base = [['Mg', 0, 0, 0], ['Mg', .5, .5, .5], ['H', u, u, 0], ['H', 1 - u, 1 - u, 0], ['H', .5 + u, .5 - u, .5], ['H', .5 - u, .5 + u, .5]];
    for (var i = -1; i <= 2; i++) for (var j = -1; j <= 2; j++) for (var k = -1; k <= 2; k++) base.forEach(function (b) {
      var f = [b[1] + i, b[2] + j, b[3] + k];
      if (f.every(function (x) { return x > -0.01 && x < 2.01; })) at.push({el: b[0], p: [(f[0] - 1) * a, (f[1] - 1) * a, (f[2] - 1) * c]});
    });
    at.forEach(function (x) { if (x.el === 'Mg' && Math.hypot(x.p[0], x.p[1], x.p[2]) < 0.01) x.el = 'X'; });
    for (var m = 0; m < at.length; m++) for (var n = m + 1; n < at.length; n++) {
      var A = at[m], B = at[n]; if ((A.el === 'H') === (B.el === 'H')) continue;
      var d = Math.hypot(A.p[0] - B.p[0], A.p[1] - B.p[1], A.p[2] - B.p[2]);
      if (d < (A.el === 'X' || B.el === 'X' ? 2.0 : 2.02)) lig.push([A, B]);
    }
    var cantos = []; [-1, 1].forEach(function (x) { [-1, 1].forEach(function (y) { [-1, 1].forEach(function (z) { cantos.push([x * a, y * a, z * c]); }); }); });
    function proj(p) {
      var cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
      var x = p[0] * cy - p[1] * sy, y = p[0] * sy + p[1] * cy, z = p[2];
      var y2 = y * cp - z * sp, z2 = y * sp + z * cp;
      var f = 1 / (1 + y2 * 0.035), S = cv.width / 15;
      return {x: cv.width / 2 + x * S * f, y: cv.height / 2 - z2 * S * f, d: y2, f: f};
    }
    function desenhar() {
      C = window.CORES(); cx.clearRect(0, 0, cv.width, cv.height);
      // caixa da supercélula
      cx.strokeStyle = window.rgba(C.fraco, .6); cx.lineWidth = 1; cx.setLineDash([5, 5]);
      for (var i = 0; i < 8; i++) for (var j = i + 1; j < 8; j++) {
        var df = [0, 1, 2].filter(function (q) { return cantos[i][q] !== cantos[j][q]; }).length;
        if (df === 1) { var p = proj(cantos[i]), q = proj(cantos[j]); cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(q.x, q.y); cx.stroke(); }
      }
      cx.setLineDash([]);
      var itens = [];
      lig.forEach(function (l) { var p = proj(l[0].p), q = proj(l[1].p); itens.push({d: (p.d + q.d) / 2, t: 'l', p: p, q: q, x: l[0].el === 'X' || l[1].el === 'X'}); });
      at.forEach(function (x) { var p = proj(x.p); itens.push({d: p.d, t: 'a', p: p, el: x.el}); });
      itens.sort(function (x, y) { return y.d - x.d; });
      itens.forEach(function (it) {
        if (it.t === 'l') {
          cx.strokeStyle = it.x ? window.rgba(C.ouro, .85) : window.rgba(C.suave, .45); cx.lineWidth = (it.x ? 3 : 2) * it.p.f;
          cx.beginPath(); cx.moveTo(it.p.x, it.p.y); cx.lineTo(it.q.x, it.q.y); cx.stroke(); return;
        }
        var r = (it.el === 'H' ? 7 : it.el === 'X' ? 19 : 15) * it.p.f * cv.width / 640;
        var cor = it.el === 'H' ? (C.claro ? '#9aa3c7' : '#e6e9f5') : it.el === 'X' ? C.ouro : C.ciano;
        if (it.el === 'X') {
          var halo = cx.createRadialGradient(it.p.x, it.p.y, r, it.p.x, it.p.y, r * 3.4);
          halo.addColorStop(0, window.rgba(C.mais, .35)); halo.addColorStop(1, window.rgba(C.mais, 0));
          cx.fillStyle = halo; cx.beginPath(); cx.arc(it.p.x, it.p.y, r * 3.4, 0, 6.283); cx.fill();
        }
        var g = cx.createRadialGradient(it.p.x - r * .35, it.p.y - r * .35, r * .1, it.p.x, it.p.y, r);
        g.addColorStop(0, '#ffffff'); g.addColorStop(.35, cor); g.addColorStop(1, window.rgba(cor, .55));
        cx.fillStyle = g; cx.beginPath(); cx.arc(it.p.x, it.p.y, r, 0, 6.283); cx.fill();
        if (it.el === 'X') { cx.fillStyle = '#17120a'; cx.font = '600 ' + Math.round(r * .9) + 'px "IBM Plex Sans",sans-serif'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText('X', it.p.x, it.p.y + 1); }
      });
      // legenda
      cx.font = '15px "IBM Plex Sans",sans-serif'; cx.textAlign = 'left'; cx.textBaseline = 'middle';
      [['Mg', C.ciano], ['H', C.claro ? '#9aa3c7' : '#e6e9f5'], [window.I18N ? I18N.t('dopante X') : 'dopante X', C.ouro]].forEach(function (l, i) {
        cx.fillStyle = l[1]; cx.beginPath(); cx.arc(22, 24 + i * 24, 6, 0, 6.283); cx.fill(); cx.fillStyle = C.suave; cx.fillText(l[0], 36, 25 + i * 24);
      });
    }
    function laco() { raf = 0; if (!vis) return; if (!arrasto && !reduzir) yaw += 0.0035; desenhar(); if (!reduzir) raf = requestAnimationFrame(laco); }
    cv.addEventListener('pointerdown', function (e) { arrasto = {x: e.clientX, y: e.clientY}; cv.setPointerCapture(e.pointerId); });
    cv.addEventListener('pointermove', function (e) {
      if (!arrasto) return; yaw += (e.clientX - arrasto.x) * 0.01; pitch = Math.max(-1.4, Math.min(1.4, pitch + (e.clientY - arrasto.y) * 0.01));
      arrasto = {x: e.clientX, y: e.clientY}; if (reduzir) desenhar();
    });
    cv.addEventListener('pointerup', function () { arrasto = null; });
    cv.style.touchAction = 'none'; cv.style.cursor = 'grab';
    var io = new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis && !raf) raf = requestAnimationFrame(laco); }); io.observe(cv);
    var aoTema = function () { desenhar(); }; addEventListener('tema', aoTema); addEventListener('idioma', aoTema);
    desenhar();
    return function () { vis = false; cancelAnimationFrame(raf); io.disconnect(); removeEventListener('tema', aoTema); removeEventListener('idioma', aoTema); };
  };
})();
