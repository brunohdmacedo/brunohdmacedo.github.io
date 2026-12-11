/* campo.js — fundo da página inicial: densidade eletrônica (qualitativa) do MgH₂ rutilo projetado ao longo de c,
   com um dopante substitucional no sítio de Mg mais próximo do cursor e a diferença de densidade Δρ em volta dele.
   Modelo ilustrativo (gaussianas atômicas + lobos d + oscilações de Friedel), não um cálculo. */
(function () {
  'use strict';
  var A_ANG = 4.517, U = 0.304;                    // MgH₂ rutilo: a (Å) e parâmetro interno do H
  var DOP = {                                         // amplitude, número de onda (1/Å), anisotropia d, rotação dos lobos
    Fe: {A: 1.0, k: 2.1, d: 0.75, r0: 0, cor: '#F2A65A'},
    Co: {A: 0.9, k: 2.3, d: 0.85, r0: 0.3, cor: '#E07AB5'},
    Ni: {A: 0.85, k: 2.5, d: 0.95, r0: 0, cor: '#7FD18B'},
    Cu: {A: 0.75, k: 2.75, d: 0.55, r0: Math.PI / 4, cor: '#E3A15F'}
  };

  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.inicio = function (main) {
    var fimTerm = window.TERMINAL ? window.TERMINAL(main) : null;
    var cv = main.querySelector('#campo'); if (!cv) return fimTerm;
    var cx = cv.getContext('2d'), base = document.createElement('canvas'), bx = base.getContext('2d');
    var patch = document.createElement('canvas'), px = patch.getContext('2d');
    var reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches;
    var W, H, s, g, n, dpr = 1, gp = 2.2, ultQuadro = 0, padrao = null, sitios = [], hidros = [], C, dop = 'Fe', alvo = null, atual = null, troca = 1, t0 = performance.now(), visivel = true, raf = 0, ultimoMov = 0, auto = 0;

    function cores() { C = window.CORES(); }
    function hex(h) { h = h.replace('#', ''); var v = parseInt(h, 16); return [v >> 16 & 255, v >> 8 & 255, v & 255]; }

    function medir() {
      var r = cv.getBoundingClientRect(); dpr = Math.min(devicePixelRatio || 1, 2);
      W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); cx.setTransform(dpr, 0, 0, dpr, 0, 0);
      s = Math.max(22, Math.min(34, W / 52));       // px por Å
      s = Math.round(A_ANG * s * dpr) / (A_ANG * dpr);   // período da rede = número inteiro de pixels físicos: densidade e átomos não se desencontram
      var aPx = A_ANG * s; n = Math.max(26, Math.round(aPx * dpr)); g = aPx / n;   // uma amostra por pixel físico da tela
      cores(); posicoes(); fundo();
      if (!atual) { atual = sitioPerto(W * 0.7, H * 0.38); alvo = atual; }
      else { atual = sitioPerto(atual.x, atual.y); alvo = atual; }
      desenhar(performance.now());
    }
    var ox = 0, oy = 0;
    function posicoes() {
      sitios = []; hidros = [];
      var aPx = A_ANG * s; ox = (W * 0.5) % aPx; oy = (H * 0.5) % aPx;
      for (var i = -1; i <= W / aPx + 1; i++) for (var j = -1; j <= H / aPx + 1; j++) {
        var x0 = ox + i * aPx, y0 = oy + j * aPx;
        sitios.push({x: x0, y: y0}, {x: x0 + aPx / 2, y: y0 + aPx / 2});
        [[U, U], [1 - U, 1 - U], [0.5 + U, 0.5 - U], [0.5 - U, 0.5 + U]].forEach(function (h) { hidros.push({x: x0 + h[0] * aPx, y: y0 + h[1] * aPx}); });
      }
    }
    function sitioPerto(x, y) {
      var m = null, d = 1e9; sitios.forEach(function (p) { var e = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y); if (e < d) { d = e; m = p; } }); return m;
    }

    /* densidade do cristal perfeito: uma célula unitária na grade, repetida */
    function fundo() {
      var tile = new Float32Array(n * n), atomos = [];
      for (var a = -1; a <= 1; a++) for (var b = -1; b <= 1; b++) {
        atomos.push([a, b, 1.0, 0.30], [a + 0.5, b + 0.5, 1.0, 0.30]);
        [[U, U], [1 - U, 1 - U], [0.5 + U, 0.5 - U], [0.5 - U, 0.5 + U]].forEach(function (h) { atomos.push([a + h[0], b + h[1], 0.7, 0.33]); });
      }
      var mx = 0;
      for (var i = 0; i < n; i++) for (var j = 0; j < n; j++) {
        var fx = (i + 0.5) / n, fy = (j + 0.5) / n, v = 0;
        for (var k = 0; k < atomos.length; k++) {
          var dx = (fx - atomos[k][0]) * A_ANG, dy = (fy - atomos[k][1]) * A_ANG, r2 = dx * dx + dy * dy, sg = atomos[k][3];
          v += atomos[k][2] * Math.exp(-r2 / (2 * sg * sg));
        }
        tile[i * n + j] = v; if (v > mx) mx = v;
      }
      // a cor é calculada só numa célula (n×n) e repetida pela placa de vídeo (padrão), não pixel a pixel na tela inteira
      base.width = n; base.height = n;
      var img = bx.createImageData(n, n), d = img.data, f = hex(C.fundo), vi = hex(C.violeta), ci = hex(C.ciano), amp = C.claro ? 0.42 : 0.62;
      for (var jj = 0; jj < n; jj++) for (var ii = 0; ii < n; ii++) {
        var t = Math.pow(tile[ii * n + jj] / mx, 0.75), p = (jj * n + ii) * 4, a1 = Math.min(1, t * 1.6), a2 = Math.max(0, t - 0.45) / 0.55;
        for (var c = 0; c < 3; c++) d[p + c] = f[c] + ((vi[c] - f[c]) * a1 * (1 - a2) + (ci[c] - f[c]) * a2) * amp;
        d[p + 3] = 255;
      }
      bx.putImageData(img, 0, 0);
      padrao = cx.createPattern(base, 'repeat');
    }

    /* Δρ em volta do dopante, numa janela de ±R Å (1 amostra a cada 2,2 px, interpolada: ~3× menos contas por quadro) */
    var R = 5.2;
    function delta(t, intens) {
      var P = DOP[dop], np = Math.ceil(2 * R * s / gp); patch.width = np; patch.height = np;
      var img = px.createImageData(np, np), d = img.data, mais = hex(C.mais), menos = hex(C.menos), w = reduzir ? 0 : 1.6;
      for (var j = 0; j < np; j++) for (var i = 0; i < np; i++) {
        var x = ((i + 0.5) / np * 2 - 1) * R, y = ((j + 0.5) / np * 2 - 1) * R, r = Math.hypot(x, y), th = Math.atan2(y, x);
        var v = P.A * (Math.exp(-r / 1.25) * P.d * Math.cos(4 * (th - P.r0)) * Math.min(1, r * 1.6)   // lobos d (t2g/eg)
          - 0.8 * Math.exp(-r * r / 0.25)                                                               // núcleo blindado
          + 0.6 * Math.cos(1.25 * P.k * r - w * t) * Math.exp(-r / 2.6) / (1 + 0.35 * r));               // oscilações de Friedel
        v *= intens * Math.max(0, 1 - Math.pow(r / R, 6));
        var a = Math.min(1, Math.abs(v) * 1.7), col = v > 0 ? mais : menos, p = (j * np + i) * 4;
        d[p] = col[0]; d[p + 1] = col[1]; d[p + 2] = col[2]; d[p + 3] = Math.round(a * (C.claro ? 200 : 215));
      }
      px.putImageData(img, 0, 0);
    }

    function desenhar(agora) {
      var t = (agora - t0) / 1000;
      cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high';
      cx.clearRect(0, 0, W, H);
      var aPx = n * g, x0 = ((ox % aPx) + aPx) % aPx, y0 = ((oy % aPx) + aPx) % aPx;
      cx.save(); cx.translate(x0, y0); cx.scale(g, g); cx.fillStyle = padrao; cx.fillRect(-x0 / g - 1, -y0 / g - 1, W / g + 2, H / g + 2); cx.restore();
      if (alvo !== atual) { troca -= 0.08; if (troca <= 0) { atual = alvo; troca = 0; } } else if (troca < 1) troca = Math.min(1, troca + 0.06);
      if (atual) {
        delta(t, troca);
        var L = 2 * R * s; cx.drawImage(patch, atual.x - L / 2, atual.y - L / 2, L, L);
      }
      // átomos
      cx.lineWidth = 1.2;
      cx.strokeStyle = window.rgba(C.ciano, C.claro ? 0.7 : 0.55);
      sitios.forEach(function (p) { if (p === atual) return; cx.beginPath(); cx.arc(p.x, p.y, s * 0.2, 0, 6.2832); cx.stroke(); });
      cx.fillStyle = window.rgba(C.texto, C.claro ? 0.35 : 0.45);
      hidros.forEach(function (p) { cx.beginPath(); cx.arc(p.x, p.y, s * 0.075, 0, 6.2832); cx.fill(); });
      if (atual) {
        var P = DOP[dop], rr = s * 0.3;
        cx.fillStyle = P.cor; cx.globalAlpha = 0.35 + 0.65 * troca; cx.beginPath(); cx.arc(atual.x, atual.y, rr, 0, 6.2832); cx.fill();
        cx.globalAlpha = troca; cx.fillStyle = '#16120a'; cx.font = '600 ' + Math.round(s * 0.36) + 'px "IBM Plex Sans",sans-serif';
        cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(dop, atual.x, atual.y + 1); cx.globalAlpha = 1;
      }
    }
    function laco(agora) {
      raf = 0; if (!visivel) return;
      if (agora - ultQuadro < 41 && troca >= 1 && alvo === atual) { raf = requestAnimationFrame(laco); return; }   // até ~24 quadros/s quando nada muda
      ultQuadro = agora;
      if (!reduzir && agora - ultimoMov > 5000 && agora - auto > 3800 && atual) {   // sem cursor: o dopante passeia entre sítios vizinhos
        auto = agora; var viz = sitios.filter(function (p) { var e = Math.hypot(p.x - atual.x, p.y - atual.y); return e > 1 && e < A_ANG * s * 0.75 && p.x > W * 0.45 && p.x < W - 40 && p.y > 60 && p.y < H * 0.75 && !sobLegenda(p); });
        if (viz.length) alvo = viz[Math.floor(Math.random() * viz.length)];
      }
      desenhar(agora);
      if (!reduzir || alvo !== atual || troca < 1) raf = requestAnimationFrame(laco);
    }
    function pedir() { if (!raf && visivel && padrao) raf = requestAnimationFrame(laco); }
    function sobLegenda(p) {
      var lg = main.querySelector('.legenda-campo'); if (!lg) return false;
      var a = lg.getBoundingClientRect(), r = cv.getBoundingClientRect();
      return p.x > a.left - r.left - 30 && p.x < a.right - r.left + 30 && p.y > a.top - r.top - 30 && p.y < a.bottom - r.top + 30;
    }
    function mover(e) {
      if (e.target.closest && e.target.closest('.legenda-campo, a, button, h1, p')) return;
      var r = cv.getBoundingClientRect(), p = sitioPerto(e.clientX - r.left, e.clientY - r.top);
      if (p && sobLegenda(p)) return;
      ultimoMov = performance.now(); if (p && p !== alvo) { alvo = p; } pedir();
    }
    var hero = cv.parentNode;
    hero.addEventListener('pointermove', mover);
    hero.addEventListener('pointerdown', mover);
    main.querySelectorAll('[data-dop]').forEach(function (b) {
      b.addEventListener('click', function () {
        dop = b.dataset.dop; troca = 0.2;
        main.querySelectorAll('[data-dop]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        pedir();
      });
    });
    var io = new IntersectionObserver(function (es) { visivel = es[0].isIntersecting; if (visivel) pedir(); });
    io.observe(cv);
    var aoTema = function () { cores(); fundo(); pedir(); };
    var tr; var aoRes = function () { clearTimeout(tr); tr = setTimeout(medir, 100); };
    addEventListener('tema', aoTema); addEventListener('resize', aoRes);
    var comecar = function () { medir(); pedir(); };
    if (window.requestIdleCallback) requestIdleCallback(comecar, {timeout: 700}); else setTimeout(comecar, 60);   // depois do texto da página
    return function () {
      if (fimTerm) fimTerm();
      cancelAnimationFrame(raf); raf = 0; visivel = false; io.disconnect();
      removeEventListener('tema', aoTema); removeEventListener('resize', aoRes);
    };
  };
})();
