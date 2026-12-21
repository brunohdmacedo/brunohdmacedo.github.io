/* lab.js — as seis simulações do Laboratório (seção do Início). Unidades naturais (ħ = m = 1) onde não indicado. */
(function () {
  'use strict';
  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.laboratorio = function (main) {
    var $ = function (id) { return main.querySelector('#' + id); };
    var t = function (s) { return window.I18N ? I18N.t(s) : s; };
    var dec = function (x, d) { var s = (+x).toFixed(d); return (window.I18N && I18N.idioma === 'en') ? s : s.replace('.', ','); };
    var reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches, C = window.CORES(), ativa = 'caixa', raf = 0, vis = true, tAnt = 0, tempo = 0;
    var sims = {};

    function ctx(id) { var cv = main.querySelector('#s-' + id + ' canvas'); return cv.getContext('2d'); }
    function rotulo(x, s, px, py, cor, tam, al) { x.fillStyle = cor || C.suave; x.font = (tam || 15) + 'px "IBM Plex Sans",sans-serif'; x.textAlign = al || 'left'; x.fillText(s, px, py); }
    function mat(x, s, px, py, cor, tam, al) { x.fillStyle = cor || C.suave; x.font = 'italic ' + (tam || 17) + 'px "STIX Two Text",serif'; x.textAlign = al || 'left'; x.fillText(s, px, py); }

    /* ---------------- 1. partícula na caixa ---------------- */
    sims.caixa = (function () {
      var x = ctx('caixa');
      function psi(n, u, tt) { var s = Math.SQRT2 * Math.sin(n * Math.PI * u), E = 0.6 * n * n; return [s * Math.cos(E * tt), -s * Math.sin(E * tt)]; }
      return function (tt) {
        var n = +$('cx-n').value, sp = $('cx-s').checked, L = 70, w = 690, N = 300, i, u, p, q;
        $('cx-nv').textContent = n;
        x.clearRect(0, 0, 1000, 500);
        x.strokeStyle = C.linha; x.lineWidth = 1; x.beginPath(); x.moveTo(L, 150); x.lineTo(L + w, 150); x.moveTo(L, 455); x.lineTo(L + w, 455); x.stroke();
        x.strokeStyle = C.ciano; x.lineWidth = 4; x.beginPath(); x.moveTo(L, 20); x.lineTo(L, 465); x.moveTo(L + w, 20); x.lineTo(L + w, 465); x.stroke();
        var f = function (u) { p = psi(n, u, tt); if (sp) { q = psi(n + 1, u, tt); return [(p[0] + q[0]) / Math.SQRT2, (p[1] + q[1]) / Math.SQRT2]; } return p; };
        x.beginPath(); x.moveTo(L, 455);
        for (i = 0; i <= N; i++) { u = i / N; var v = f(u); x.lineTo(L + u * w, 455 - (v[0] * v[0] + v[1] * v[1]) * 52); }
        x.lineTo(L + w, 455); x.fillStyle = window.rgba(C.ouro, .22); x.fill(); x.strokeStyle = C.ouro; x.lineWidth = 2; x.stroke();
        x.beginPath(); for (i = 0; i <= N; i++) { u = i / N; x[i ? 'lineTo' : 'moveTo'](L + u * w, 150 - f(u)[0] * 72); }
        x.strokeStyle = C.ciano; x.lineWidth = 2.5; x.stroke();
        mat(x, 'Re ψ(x, t)', L + 14, 40); mat(x, '|ψ|²', L + 14, 290);
        // escada de níveis
        var X0 = 820, Y0 = 460, esc = 400 / 81;
        x.strokeStyle = C.linha2; x.lineWidth = 1; x.beginPath(); x.moveTo(X0, Y0); x.lineTo(X0, 40); x.stroke(); mat(x, 'E', X0 - 6, 30);
        for (var k = 1; k <= 9; k++) {
          var y = Y0 - k * k * esc, on = k === n || (sp && k === n + 1);
          x.strokeStyle = on ? C.ouro : C.linha2; x.lineWidth = on ? 3 : 1.4; x.beginPath(); x.moveTo(X0 + 10, y); x.lineTo(X0 + 110, y); x.stroke();
          rotulo(x, 'n = ' + k, X0 + 120, y + 5, on ? C.texto : C.fraco, 13);
        }
        $('cx-o').innerHTML = '<span class="mat">E</span><sub>' + n + '</sub> = ' + (n * n) + ' <span class="mat">E</span><sub>1</sub><br>' + t('nós') + ': ' + (n - 1) + '<br>' +
          (sp ? t('a densidade oscila com período') + ' <span class="mat">h</span>/(<span class="mat">E</span><sub>' + (n + 1) + '</sub> − <span class="mat">E</span><sub>' + n + '</sub>)' : t('estado estacionário: |ψ|² não muda com o tempo'));
      };
    })();

    /* ---------------- 2. átomo de hidrogênio ---------------- */
    function corLambda(l) {
      var r = 0, g = 0, b = 0, f = 1;
      if (l >= 380 && l < 440) { r = (440 - l) / 60; b = 1; } else if (l < 490) { g = (l - 440) / 50; b = 1; } else if (l < 510) { g = 1; b = (510 - l) / 20; }
      else if (l < 580) { r = (l - 510) / 70; g = 1; } else if (l < 645) { r = 1; g = (645 - l) / 65; } else if (l <= 750) { r = 1; }
      if (l < 420) f = 0.3 + 0.7 * (l - 380) / 40; else if (l > 700) f = 0.3 + 0.7 * (750 - l) / 50;
      return 'rgb(' + [r, g, b].map(function (v) { return Math.round(255 * Math.pow(v * f, 0.8)); }).join(',') + ')';
    }
    sims.hidrogenio = (function () {
      var x = ctx('hidrogenio'), SERIE = {1: 'Lyman', 2: 'Balmer', 3: 'Paschen', 4: 'Brackett', 5: 'Pfund', 6: 'Humphreys'};
      return function (tt) {
        var ni = +$('h-i').value, nf = +$('h-f').value;
        if (nf >= ni) { nf = ni - 1; $('h-f').value = nf; }
        $('h-iv').textContent = ni; $('h-fv').textContent = nf;
        var E = function (n) { return -13.6057 / (n * n); }, dE = E(ni) - E(nf), lam = 1239.842 / dE;
        x.clearRect(0, 0, 1000, 500);
        var y = function (e) { return 40 + (e + 14.2) / 14.2 * -1 * -400; };   // −14.2 eV embaixo, 0 em cima
        y = function (e) { return 450 - (e + 14.2) / 14.2 * 410; };
        for (var n = 1; n <= 7; n++) {
          var on = n === ni || n === nf;
          x.strokeStyle = on ? C.texto : C.linha2; x.lineWidth = on ? 2.4 : 1.2; x.beginPath(); x.moveTo(60, y(E(n))); x.lineTo(400, y(E(n))); x.stroke();
          rotulo(x, 'n = ' + n, 410, y(E(n)) + 5, on ? C.texto : C.fraco, 13);
          if (n <= 3) rotulo(x, dec(E(n), 2) + ' eV', 55, y(E(n)) - 6, C.fraco, 12, 'right');
        }
        x.setLineDash([6, 4]); x.strokeStyle = C.fraco; x.lineWidth = 1; x.beginPath(); x.moveTo(60, y(0)); x.lineTo(400, y(0)); x.stroke(); x.setLineDash([]);
        rotulo(x, t('ionização (0 eV)'), 410, y(0) + 5, C.fraco, 13);
        var vis = lam >= 380 && lam <= 750, cor = vis ? corLambda(lam) : (lam < 380 ? C.violeta : C.mais);
        var ax = 230, a1 = y(E(ni)), a2 = y(E(nf));
        x.strokeStyle = cor; x.fillStyle = cor; x.lineWidth = 3; x.beginPath(); x.moveTo(ax, a1); x.lineTo(ax, a2 - 12); x.stroke();
        x.beginPath(); x.moveTo(ax - 8, a2 - 14); x.lineTo(ax + 8, a2 - 14); x.lineTo(ax, a2); x.fill();
        // fóton ondulado
        x.beginPath(); for (var i = 0; i <= 120; i++) { var xx = ax + 20 + i, yy = (a1 + a2) / 2 + Math.sin(i * 0.35 - tt * 6) * 8; x[i ? 'lineTo' : 'moveTo'](xx, yy); } x.lineWidth = 2; x.stroke();
        // espectro visível
        var S0 = 540, S1 = 960, sy = 210;
        for (var l = 380; l <= 750; l++) { x.fillStyle = corLambda(l); x.globalAlpha = 0.28; x.fillRect(S0 + (l - 380) / 370 * (S1 - S0), sy, 1.5, 90); }
        x.globalAlpha = 1; x.strokeStyle = C.linha2; x.strokeRect(S0, sy, S1 - S0, 90);
        [400, 500, 600, 700].forEach(function (l) { rotulo(x, l + ' nm', S0 + (l - 380) / 370 * (S1 - S0), sy + 112, C.fraco, 12, 'center'); });
        for (var k = 3; k <= 7; k++) { var lb = 1239.842 / (E(k) - E(2)); x.fillStyle = window.rgba(C.texto, .25); x.fillRect(S0 + (lb - 380) / 370 * (S1 - S0), sy, 1, 90); }
        if (vis) { var px = S0 + (lam - 380) / 370 * (S1 - S0); x.fillStyle = cor; x.fillRect(px - 2.5, sy - 6, 5, 102); }
        else rotulo(x, lam < 380 ? t('ultravioleta, fora do visível ←') : t('→ infravermelho, fora do visível'), lam < 380 ? S0 : S1, sy - 14, cor, 14, lam < 380 ? 'left' : 'right');
        rotulo(x, t('espectro visível (linhas da série de Balmer marcadas)'), S0, sy - 34, C.suave, 14);
        $('h-o').innerHTML = t('série de') + ' ' + (SERIE[nf] || '—') + '<br>Δ<span class="mat">E</span> = ' + dec(dE, 3) + ' eV<br>λ = ' + dec(lam, 1) + ' nm ' +
          (vis ? '(' + t('visível') + ')' : lam < 380 ? '(' + t('ultravioleta') + ')' : '(' + t('infravermelho') + ')');
      };
    })();

    /* ---------------- 3. tunelamento (Crank–Nicolson) ---------------- */
    sims.tunel = (function () {
      var x = ctx('tunel'), N = 1000, dx = 0.1, dt = 0.02, X0 = 0, xb = 55, re, im, V, cr, ci, ar = 0, ai = 0, tempoSim = 0, pars = '';
      function iniciar() {
        var E = +$('tu-e').value, V0 = +$('tu-v').value, w = +$('tu-w').value, k0 = Math.sqrt(2 * E), s = 4.0, x0 = 25;
        re = new Float64Array(N); im = new Float64Array(N); V = new Float64Array(N); tempoSim = 0;
        var nrm = 0;
        for (var j = 0; j < N; j++) {
          var xj = j * dx, g = Math.exp(-(xj - x0) * (xj - x0) / (4 * s * s));
          re[j] = g * Math.cos(k0 * xj); im[j] = g * Math.sin(k0 * xj); nrm += (re[j] * re[j] + im[j] * im[j]) * dx;
          V[j] = Math.abs(xj - xb) <= w / 2 ? V0 : 0;
          if (j < 30 || j > N - 30) V[j] = 0;
        }
        nrm = Math.sqrt(nrm); for (j = 0; j < N; j++) { re[j] /= nrm; im[j] /= nrm; }
        // A = I + i dt/2 H; fora da diagonal: a = −i dt/(4 dx²)
        ai = -dt / (4 * dx * dx); ar = 0;
        cr = new Float64Array(N); ci = new Float64Array(N);   // coeficientes modificados de Thomas
        var dr, di;
        for (j = 0; j < N; j++) {
          dr = 1; di = dt / 2 * (1 / (dx * dx) + V[j]);
          if (j > 0) { var pr = ar * cr[j - 1] - ai * ci[j - 1], pi = ar * ci[j - 1] + ai * cr[j - 1]; dr -= pr; di -= pi; }
          var den = dr * dr + di * di; cr[j] = (ar * dr + ai * di) / den; ci[j] = (ai * dr - ar * di) / den;
          sims.tunel.dr = sims.tunel.dr || new Float64Array(N); sims.tunel.di = sims.tunel.di || new Float64Array(N);
          sims.tunel.dr[j] = dr; sims.tunel.di[j] = di;
        }
      }
      function passo() {
        var dR = sims.tunel.dr, dI = sims.tunel.di, br = new Float64Array(N), bi = new Float64Array(N), b = dt / (4 * dx * dx);
        for (var j = 0; j < N; j++) {   // lado direito: (I − i dt/2 H) ψ
          var h = dt / 2 * (1 / (dx * dx) + V[j]);
          var lr = (j > 0 ? re[j - 1] : 0) + (j < N - 1 ? re[j + 1] : 0), li = (j > 0 ? im[j - 1] : 0) + (j < N - 1 ? im[j + 1] : 0);
          br[j] = re[j] + h * im[j] - b * li; bi[j] = im[j] - h * re[j] + b * lr;
        }
        var yr = new Float64Array(N), yi = new Float64Array(N);
        for (j = 0; j < N; j++) {
          var rr = br[j], ri = bi[j];
          if (j > 0) { rr -= ar * yr[j - 1] - ai * yi[j - 1]; ri -= ar * yi[j - 1] + ai * yr[j - 1]; }
          var den = dR[j] * dR[j] + dI[j] * dI[j]; yr[j] = (rr * dR[j] + ri * dI[j]) / den; yi[j] = (ri * dR[j] - rr * dI[j]) / den;
        }
        for (j = N - 2; j >= 0; j--) { yr[j] -= cr[j] * yr[j + 1] - ci[j] * yi[j + 1]; yi[j] -= cr[j] * yi[j + 1] + ci[j] * yr[j + 1]; }
        re = yr; im = yi;
        // bordas absorventes simples
        for (j = 0; j < 40; j++) { var f = Math.pow(j / 40, 0.25); re[j] *= f; im[j] *= f; re[N - 1 - j] *= f; im[N - 1 - j] *= f; }
        tempoSim += dt;
      }
      $('tu-go').addEventListener('click', function () { pars = ''; });
      return function () {
        var E = +$('tu-e').value, V0 = +$('tu-v').value, w = +$('tu-w').value, ch = E + '|' + V0 + '|' + w;
        $('tu-ev').textContent = dec(E, 2); $('tu-vv').textContent = dec(V0, 2); $('tu-wv').textContent = dec(w, 1);
        if (ch !== pars) { pars = ch; iniciar(); }
        if (tempoSim < 60) for (var s = 0; s < (reduzir ? 0 : 6); s++) passo();
        if (reduzir && tempoSim < 60) { while (tempoSim < 40) passo(); }
        x.clearRect(0, 0, 1000, 500);
        var px = function (j) { return 30 + j / (N - 1) * 940; }, base = 430, Ey = function (e) { return base - e / 1.8 * 300; };
        // barreira
        var j0 = Math.round((xb - w / 2) / dx), j1 = Math.round((xb + w / 2) / dx);
        x.fillStyle = window.rgba(C.violeta, .22); x.fillRect(px(j0), Ey(V0), px(j1) - px(j0), base - Ey(V0));
        x.strokeStyle = C.violeta; x.lineWidth = 1.5; x.strokeRect(px(j0), Ey(V0), px(j1) - px(j0), base - Ey(V0));
        x.setLineDash([8, 4, 2, 4]); x.strokeStyle = C.ouro; x.beginPath(); x.moveTo(30, Ey(E)); x.lineTo(970, Ey(E)); x.stroke(); x.setLineDash([]);
        mat(x, 'E', 975, Ey(E) + 5, C.ouro, 15); mat(x, 'V₀', px(j1) + 8, Ey(V0) + 14, C.violeta, 15);
        x.strokeStyle = C.linha; x.lineWidth = 1; x.beginPath(); x.moveTo(30, base); x.lineTo(970, base); x.stroke();
        var Tm = 0, Rm = 0, mx = 0; for (var j = 0; j < N; j++) mx = Math.max(mx, re[j] * re[j] + im[j] * im[j]);
        var esc = 260 / Math.max(mx, 0.03);
        x.beginPath(); x.moveTo(px(0), base);
        for (j = 0; j < N; j++) { var d = re[j] * re[j] + im[j] * im[j]; x.lineTo(px(j), base - d * esc); if (j > j1) Tm += d * dx; else if (j < j0) Rm += d * dx; }
        x.lineTo(px(N - 1), base); x.fillStyle = window.rgba(C.ciano, .2); x.fill(); x.strokeStyle = C.ciano; x.lineWidth = 2; x.stroke();
        x.beginPath(); for (j = 0; j < N; j++) x[j ? 'lineTo' : 'moveTo'](px(j), base - re[j] * Math.sqrt(esc) * 6 - 0); x.strokeStyle = window.rgba(C.texto, .25); x.lineWidth = 1; x.stroke();
        mat(x, '|ψ(x, t)|²', 40, 40, C.ciano); rotulo(x, t('linha clara: Re ψ'), 40, 62, C.fraco, 13);
        // transmissão de uma onda plana com a mesma energia
        var Tpw;
        if (E < V0) { var ka = Math.sqrt(2 * (V0 - E)), sh = Math.sinh(ka * w); Tpw = 1 / (1 + V0 * V0 * sh * sh / (4 * E * (V0 - E))); }
        else if (E - V0 < 1e-6) Tpw = 1 / (1 + V0 * w * w / 2);   // limite E → V₀ (ħ = m = 1)
        else { var kb = Math.sqrt(2 * (E - V0)), sn = Math.sin(kb * w); Tpw = 1 / (1 + V0 * V0 * sn * sn / (4 * E * (E - V0))); }
        var tot = Tm + Rm;
        $('tu-o').innerHTML = t('transmitido agora') + ': ' + dec(100 * Tm, 1) + ' %<br>' + t('refletido agora') + ': ' + dec(100 * Rm, 1) + ' %<br>' +
          t('onda plana com a mesma energia') + ': <span class="mat">T</span> = ' + dec(100 * Tpw, 1) + ' %<br>' +
          (E < V0 ? t('E < V₀: classicamente o pacote seria todo refletido') : t('E ≥ V₀: classicamente passaria inteiro'));
        return tempoSim < 60;
      };
    })();

    /* ---------------- 4. cadeia SSH ---------------- */
    sims.ssh = (function () {
      var x = ctx('ssh');
      return function () {
        var t1 = +$('ss-1').value, t2 = +$('ss-2').value;
        $('ss-1v').textContent = dec(t1, 2); $('ss-2v').textContent = dec(t2, 2);
        x.clearRect(0, 0, 1000, 500);
        // cadeia
        var y0 = 50;
        for (var i = 0; i < 10; i++) {
          var xa = 70 + i * 62;
          if (i < 9) { var tt = i % 2 === 0 ? t1 : t2; x.strokeStyle = i % 2 === 0 ? C.ciano : C.ouro; x.lineWidth = 0.5 + tt * 3; x.beginPath(); x.moveTo(xa, y0); x.lineTo(xa + 62, y0); x.stroke(); }
          x.fillStyle = i % 2 === 0 ? C.texto : C.suave; x.beginPath(); x.arc(xa, y0, 8, 0, 6.283); x.fill();
        }
        rotulo(x, 't₁', 96, y0 - 14, C.ciano, 14); rotulo(x, 't₂', 158, y0 - 14, C.ouro, 14);
        // bandas
        var L = 70, Wd = 560, Y = 300, esc = 200 / 4.2, n = 300, hist = new Float64Array(120), emax = 4.2;
        x.strokeStyle = C.linha; x.lineWidth = 1; x.beginPath(); x.moveTo(L, Y); x.lineTo(L + Wd, Y); x.moveTo(L, 100); x.lineTo(L, 490); x.moveTo(L + Wd / 2, 100); x.lineTo(L + Wd / 2, 490); x.stroke();
        [-1, 1].forEach(function (sg) {
          x.beginPath();
          for (var j = 0; j <= n; j++) {
            var k = -Math.PI + 2 * Math.PI * j / n, e = sg * Math.sqrt(t1 * t1 + t2 * t2 + 2 * t1 * t2 * Math.cos(k));
            x[j ? 'lineTo' : 'moveTo'](L + j / n * Wd, Y - e * esc);
          }
          x.strokeStyle = sg > 0 ? C.ciano : C.violeta; x.lineWidth = 2.5; x.stroke();
        });
        for (var j = 0; j < 20000; j++) { var k = -Math.PI + 2 * Math.PI * (j + 0.5) / 20000, e = Math.sqrt(t1 * t1 + t2 * t2 + 2 * t1 * t2 * Math.cos(k));
          [e, -e].forEach(function (v) { var b = Math.floor((v + emax) / (2 * emax) * 120); if (b >= 0 && b < 120) hist[b]++; }); }
        var hm = Math.max.apply(null, hist) || 1, D0 = 700;
        x.beginPath(); x.moveTo(D0, Y + emax * esc);
        for (j = 0; j < 120; j++) { var ee = -emax + (j + 0.5) * 2 * emax / 120; x.lineTo(D0 + Math.min(1, hist[j] / hm * 2.5) * 240, Y - ee * esc); }
        x.lineTo(D0, Y - emax * esc); x.fillStyle = window.rgba(C.violeta, .25); x.fill(); x.strokeStyle = C.violeta; x.lineWidth = 1.5; x.stroke();
        x.strokeStyle = C.linha; x.beginPath(); x.moveTo(D0, 100); x.lineTo(D0, 490); x.stroke();
        x.setLineDash([8, 4, 2, 4]); x.strokeStyle = C.ouro; x.beginPath(); x.moveTo(L, Y); x.lineTo(960, Y); x.stroke(); x.setLineDash([]);
        mat(x, '−π', L, 495 - 4, C.fraco, 14, 'center'); mat(x, '0', L + Wd / 2, 491, C.fraco, 14, 'center'); mat(x, 'π', L + Wd, 491, C.fraco, 14, 'center');
        mat(x, 'k', L + Wd + 18, Y + 18, C.fraco); mat(x, 'E', L - 22, 118, C.fraco); rotulo(x, 'DOS', D0 + 8, 118, C.fraco, 13); mat(x, 'E_F', 965, Y - 6, C.ouro, 14, 'right');
        var gap = 2 * Math.abs(t1 - t2), topo = t2 > t1 + 1e-9;
        $('ss-o').innerHTML = t('gap') + ' = 2|<span class="mat">t</span><sub>1</sub> − <span class="mat">t</span><sub>2</sub>| = ' + dec(gap, 2) + '<br>' +
          (Math.abs(t1 - t2) < 1e-9 ? t('sem gap: metal (ponto crítico da transição)') :
            topo ? t('fase topológica: número de enrolamento W = 1, estados de borda em E = 0') : t('fase trivial: W = 0, sem estados de borda'));
      };
    })();

    /* ---------------- 5. superfície de Fermi ---------------- */
    sims.fermi = (function () {
      var x = ctx('fermi'), img = null, chave = '', M = 220, Ek = new Float32Array(M * M), dos = null, emin = 0, emax = 0;
      function calc(tp) {
        emin = 1e9; emax = -1e9;
        for (var i = 0; i < M; i++) for (var j = 0; j < M; j++) {
          var kx = -Math.PI + 2 * Math.PI * (i + 0.5) / M, ky = -Math.PI + 2 * Math.PI * (j + 0.5) / M;
          var e = -2 * (Math.cos(kx) + Math.cos(ky)) - 4 * tp * Math.cos(kx) * Math.cos(ky); Ek[j * M + i] = e; if (e < emin) emin = e; if (e > emax) emax = e;
        }
        dos = new Float64Array(140);
        for (i = 0; i < M * M; i++) { var b = Math.floor((Ek[i] - emin) / (emax - emin + 1e-9) * 140); dos[b]++; }
      }
      return function () {
        var mu = +$('fe-m').value, tp = +$('fe-t').value;
        $('fe-mv').textContent = dec(mu, 2); $('fe-tv').textContent = dec(tp, 2);
        if (chave !== String(tp)) { chave = String(tp); calc(tp); }
        x.clearRect(0, 0, 1000, 500);
        var S = 440, X0 = 40, Y0 = 30, im = x.createImageData(M, M), d = im.data, oc = 0;
        var ci = [parseInt(C.ciano.slice(1, 3), 16), parseInt(C.ciano.slice(3, 5), 16), parseInt(C.ciano.slice(5, 7), 16)];
        var vi = [parseInt(C.violeta.slice(1, 3), 16), parseInt(C.violeta.slice(3, 5), 16), parseInt(C.violeta.slice(5, 7), 16)];
        var fu = [parseInt(C.fundo2.slice(1, 3), 16), parseInt(C.fundo2.slice(3, 5), 16), parseInt(C.fundo2.slice(5, 7), 16)];
        for (var j = 0; j < M; j++) for (var i = 0; i < M; i++) {
          var e = Ek[(M - 1 - j) * M + i], p = (j * M + i) * 4, occ = e < mu, tt = (e - emin) / (emax - emin);
          if (occ) oc++;
          var cor = occ ? ci : vi, a = occ ? 0.35 + 0.4 * (1 - tt) : 0.08 + 0.18 * tt;
          for (var c = 0; c < 3; c++) d[p + c] = fu[c] + (cor[c] - fu[c]) * a;
          d[p + 3] = 255;
        }
        var tmp = document.createElement('canvas'); tmp.width = M; tmp.height = M; tmp.getContext('2d').putImageData(im, 0, 0);
        x.imageSmoothingEnabled = true; x.drawImage(tmp, X0, Y0, S, S);
        // contorno E = μ (quadrados em marcha simplificado)
        x.strokeStyle = C.ouro; x.lineWidth = 2.2; x.beginPath();
        var px = function (i) { return X0 + (i + 0.5) / M * S; }, py = function (j) { return Y0 + S - (j + 0.5) / M * S; };
        for (j = 0; j < M - 1; j++) for (i = 0; i < M - 1; i++) {
          var a0 = Ek[j * M + i] - mu, a1 = Ek[j * M + i + 1] - mu, a2 = Ek[(j + 1) * M + i] - mu, pts = [];
          if (a0 * a1 < 0) pts.push([px(i + a0 / (a0 - a1)), py(j)]);
          if (a0 * a2 < 0) pts.push([px(i), py(j + a0 / (a0 - a2))]);
          var a3 = Ek[(j + 1) * M + i + 1] - mu;
          if (a1 * a3 < 0) pts.push([px(i + 1), py(j + a1 / (a1 - a3))]);
          if (a2 * a3 < 0) pts.push([px(i + a2 / (a2 - a3)), py(j + 1)]);
          if (pts.length >= 2) { x.moveTo(pts[0][0], pts[0][1]); x.lineTo(pts[1][0], pts[1][1]); }
        }
        x.stroke();
        x.strokeStyle = C.linha2; x.lineWidth = 1; x.strokeRect(X0, Y0, S, S);
        mat(x, 'kₓ', X0 + S / 2, Y0 + S + 22, C.fraco, 15, 'center'); mat(x, 'k', X0 - 18, Y0 + S / 2, C.fraco, 15); mat(x, 'y', X0 - 9, Y0 + S / 2 + 5, C.fraco, 11);
        mat(x, 'Γ', X0 + S / 2 + 6, Y0 + S / 2 - 6, C.fraco, 14); mat(x, 'M', X0 + S - 18, Y0 + 18, C.fraco, 14); mat(x, 'X', X0 + S - 16, Y0 + S / 2 - 6, C.fraco, 14);
        // DOS
        var D0 = 560, D1 = 960, Ys = function (e) { return Y0 + S - (e - emin) / (emax - emin) * S; }, hm = Math.max.apply(null, dos);
        x.beginPath(); x.moveTo(D0, Ys(emin));
        for (i = 0; i < 140; i++) { var ee = emin + (i + 0.5) / 140 * (emax - emin); x.lineTo(D0 + Math.min(1, dos[i] / hm) * (D1 - D0 - 30), Ys(ee)); }
        x.lineTo(D0, Ys(emax)); x.fillStyle = window.rgba(C.violeta, .2); x.fill(); x.strokeStyle = C.violeta; x.lineWidth = 1.5; x.stroke();
        x.save(); x.beginPath(); x.rect(D0, Ys(Math.min(mu, emax)), D1 - D0, Ys(emin) - Ys(Math.min(mu, emax))); x.clip();
        x.beginPath(); x.moveTo(D0, Ys(emin));
        for (i = 0; i < 140; i++) { ee = emin + (i + 0.5) / 140 * (emax - emin); x.lineTo(D0 + Math.min(1, dos[i] / hm) * (D1 - D0 - 30), Ys(ee)); }
        x.lineTo(D0, Ys(emax)); x.fillStyle = window.rgba(C.ciano, .45); x.fill(); x.restore();
        x.strokeStyle = C.linha2; x.beginPath(); x.moveTo(D0, Y0); x.lineTo(D0, Y0 + S); x.stroke();
        if (mu > emin && mu < emax) { x.setLineDash([8, 4, 2, 4]); x.strokeStyle = C.ouro; x.lineWidth = 1.5; x.beginPath(); x.moveTo(D0, Ys(mu)); x.lineTo(D1, Ys(mu)); x.stroke(); x.setLineDash([]); mat(x, 'μ', D1 - 4, Ys(mu) - 6, C.ouro, 16, 'right'); }
        rotulo(x, t('densidade de estados'), D0 + 8, Y0 + 14, C.fraco, 13); mat(x, 'E', D0 - 18, Y0 + 14, C.fraco);
        var n = 2 * oc / (M * M);
        $('fe-o').innerHTML = t('ocupação') + ': <span class="mat">n</span> = ' + dec(n, 3) + ' ' + t('elétrons por sítio') + '<br>' +
          (n <= 0.001 ? t('banda vazia: isolante') : n >= 1.999 ? t('banda cheia: isolante') : Math.abs(tp) < 1e-9 && Math.abs(mu) < 0.08 ? t('meia banda: superfície de Fermi quadrada e singularidade de van Hove') :
            mu < (tp ? 4 * tp : 0) ? t('superfície fechada em torno de Γ: elétrons') : t('superfície fechada em torno de M: buracos'));
      };
    })();

    /* ---------------- 6. trânsito de exoplaneta ---------------- */
    sims.transito = (function () {
      var x = ctx('transito'), fase = 0, buf = [];
      function sobrepos(d, r) {   // área da estrela (raio 1) coberta por um disco de raio r a uma distância d, dividida por π
        if (d >= 1 + r) return 0; if (d <= Math.abs(1 - r)) return Math.min(1, r * r);
        var a = Math.acos((d * d + r * r - 1) / (2 * d * r)), b = Math.acos((d * d + 1 - r * r) / (2 * d));
        return (r * r * a + b - 0.5 * Math.sqrt((-d + r + 1) * (d + r - 1) * (d - r + 1) * (d + r + 1))) / Math.PI;
      }
      function ruido() { return (Math.random() + Math.random() + Math.random() - 1.5) * 1.4; }
      return function (tt, dt) {
        var r = +$('tr-r').value, P = +$('tr-p').value, b = +$('tr-b').value, nz = +$('tr-n').value;
        $('tr-rv').textContent = dec(r, 3); $('tr-pv').textContent = dec(P, 1); $('tr-bv').textContent = dec(b, 2); $('tr-nv').textContent = dec(nz, 1);
        fase += (reduzir ? 0 : dt) * 2 * Math.PI / P;
        var cx = 500, cy = 125, R = 88, px = cx + 380 * Math.sin(fase), py = cy + b * R, frente = Math.cos(fase) > 0, d = Math.hypot(px - cx, py - cy) / R;
        var fl = frente ? 1 - sobrepos(d, r) : 1;
        buf.push(fl + ruido() * 0.0015 * nz); if (buf.length > 640) buf.shift();
        x.clearRect(0, 0, 1000, 500);
        function estrela() { var g = x.createRadialGradient(cx, cy, R * .1, cx, cy, R); g.addColorStop(0, '#FFF0C2'); g.addColorStop(.7, '#F6B44A'); g.addColorStop(1, '#D9822B'); x.fillStyle = g; x.beginPath(); x.arc(cx, cy, R, 0, 6.283); x.fill(); }
        function planeta() { x.fillStyle = C.fundo2; x.strokeStyle = C.ciano; x.lineWidth = 2; x.beginPath(); x.arc(px, py, Math.max(3, r * R), 0, 6.283); x.fill(); x.stroke(); }
        x.strokeStyle = C.linha; x.setLineDash([4, 6]); x.beginPath(); x.moveTo(90, py); x.lineTo(910, py); x.stroke(); x.setLineDash([]);
        if (frente) { estrela(); planeta(); } else { planeta(); estrela(); }
        var y0 = 270, y1 = 470, lo = 1 - Math.max(0.012, r * r * 1.35 + 0.004 * nz), hi = 1 + 0.004 + 0.002 * nz;
        x.strokeStyle = C.linha2; x.lineWidth = 1; x.strokeRect(60, y0, 880, y1 - y0);
        rotulo(x, t('fluxo relativo'), 70, y0 + 20, C.fraco, 13); rotulo(x, t('tempo →'), 930, y1 - 10, C.fraco, 13, 'right');
        x.fillStyle = C.ciano;
        for (var i = 0; i < buf.length; i++) { var yy = y1 - (Math.min(hi, Math.max(lo, buf[i])) - lo) / (hi - lo) * (y1 - y0); x.fillRect(60 + i * 1.37, yy - 1.2, 2.4, 2.4); }
        $('tr-o').innerHTML = t('profundidade') + ' δ = ' + dec(r * r * 100, 2) + ' %<br><span class="mat">R</span><sub>p</sub> ≈ ' + dec(r * 109.1, 1) + ' <span class="mat">R</span><sub>⊕</sub> ≈ ' +
          dec(r * 9.73, 2) + ' <span class="mat">R</span><sub>♃</sub> (' + t('estrela como o Sol') + ')<br>' + t('fluxo agora') + ': ' + dec(fl, 4);
      };
    })();

    /* ---------------- abas e laço ---------------- */
    var abas = main.querySelectorAll('[role=tab]');
    function abrir(id, foco) {
      ativa = id; abas.forEach(function (b) {
        var on = b.id === 't-' + id; b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; if (on && foco) b.focus();
        main.querySelector('#' + b.getAttribute('aria-controls')).hidden = !on;
      });
      try { history.replaceState(null, '', '#' + id); } catch (e) {}
      pedir();
    }
    abas.forEach(function (b, i) {
      b.addEventListener('click', function () { abrir(b.id.slice(2)); });
      b.addEventListener('keydown', function (e) {
        var k = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!k) return;
        e.preventDefault(); var n = abas[(i + k + abas.length) % abas.length]; abrir(n.id.slice(2), true);
      });
    });
    main.querySelectorAll('input').forEach(function (inp) { inp.addEventListener('input', pedir); });
    function quadro(agora) {
      raf = 0; if (!vis) return;
      var dt = tAnt ? Math.min(0.05, (agora - tAnt) / 1000) : 0; tAnt = agora; if (!reduzir) tempo += dt;
      var cont = sims[ativa](tempo, dt);
      var anima = !reduzir && (ativa === 'caixa' || ativa === 'hidrogenio' || ativa === 'transito' || (ativa === 'tunel' && cont));
      if (anima) raf = requestAnimationFrame(quadro);
    }
    function pedir() { if (!raf) { tAnt = 0; raf = requestAnimationFrame(quadro); } }
    var io = new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) pedir(); }); io.observe(main.querySelector('.abas').parentNode);
    var aoTema = function () { C = window.CORES(); pedir(); }; addEventListener('tema', aoTema); addEventListener('idioma', aoTema);
    var h = location.hash.slice(1); abrir(sims[h] ? h : 'caixa');
    return function () { vis = false; cancelAnimationFrame(raf); raf = 0; io.disconnect(); removeEventListener('tema', aoTema); removeEventListener('idioma', aoTema); };
  };
})();
