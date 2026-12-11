/* log.js — página Histórico do site. Junta data/log.json (o log escrito à mão, _fontes/log.txt) e
   data/log-auto.json (commits novos, gravado a cada publicação) e desenha cada entrada como uma folha de
   projeto (moldura, carimbo, cotas). Filtros por tipo e por ano, busca e contagem animada. */
(function () {
  'use strict';
  var T = function (s) { return window.I18N ? I18N.t(s) : s; };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  var CORES = {desempenho: 'var(--ciano)', acessibilidade: 'var(--ouro)', design: 'var(--violeta)', conteudo: 'var(--menos)', dados: 'var(--mais)', infra: 'var(--suave)', brumare: '#FF9A3C'};
  var MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  function quando(e) {                                   // 2026-12-10 → 10/12/2026; 2026-11 → nov/2026; 2026-05 a 2026-08 → mai–ago/2026
    return String(e.rotulo || e.data).replace(/(\d{4})-(\d{2})-(\d{2})/g, '$3/$2/$1').replace(/(\d{4})-(\d{2})(?!\/)/g, function (_, a, m) { return MESES[+m - 1] + '/' + a; })
      .replace(/^(\w{3})\/(\d{4}) a (\w{3})\/\2$/, '$1–$3/$2');
  }
  function contar(el, fim, ms) {
    var t0 = null, reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduzir) { el.textContent = fim; return; }
    function passo(t) { if (!t0) t0 = t; var f = Math.min(1, (t - t0) / ms); el.textContent = Math.round(fim * (1 - Math.pow(1 - f, 3))); if (f < 1) requestAnimationFrame(passo); }
    requestAnimationFrame(passo);
  }
  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.log = function (main) {
    var lista = main.querySelector('#logLista'), busca = main.querySelector('#logBusca'), cats = main.querySelector('#logCats'),
        anos = main.querySelector('#logAnos'), vazio = main.querySelector('#logVazio'), obs = null, vivo = true;
    var estado = {cat: 'todas', ano: 'todos', q: ''};
    var pega = function (u) { return fetch(u, {cache: 'no-cache'}).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); };
    Promise.all([pega('data/log.json'), pega('data/log-auto.json')]).then(function (rs) {
      if (!vivo) return;
      var d = rs[0]; if (!d) throw new Error('log');
      var E = (d.entradas || []).concat(((rs[1] || {}).entradas) || []).sort(function (a, b) { return a.data < b.data ? 1 : a.data > b.data ? -1 : 0; });
      E.forEach(function (e) { e.itens = e.itens.map(function (it) { return Array.isArray(it) ? {cat: it[0], texto: it[1], sub: []} : it; }); });
      var total = E.length, nItens = 0, cont = {}, porAno = {};
      E.forEach(function (e) { e.itens.forEach(function (it) { nItens++; cont[it.cat] = (cont[it.cat] || 0) + 1; }); var a = e.data.slice(0, 4); porAno[a] = (porAno[a] || 0) + 1; });
      // folhas (mais recente = folha 01)
      lista.innerHTML = E.map(function (e, k) {
        var cl = {}; e.itens.forEach(function (it) { cl[it.cat] = 1; });
        return '<article class="folha' + (e.auto ? ' folha-auto' : '') + '" data-ano="' + e.data.slice(0, 4) + '" data-cats="' + Object.keys(cl).join(' ') + '" style="--atraso:' + Math.min(k, 6) * 60 + 'ms">' +
          '<div class="folha-margem" aria-hidden="true"><span>A</span><span>B</span><span>C</span><span>D</span></div>' +
          '<header><p class="folha-num">DES-' + e.data.slice(0, 4) + '-' + String(total - k).padStart(2, '0') + '</p><h2>' + esc(e.titulo) + (e.auto ? ' <span class="auto">' + T('registro automático') + '</span>' : '') + '</h2>' +
            (e.intro ? '<p class="folha-intro">' + esc(e.intro) + '</p>' : '') + '</header>' +
          (e.numeros ? '<div class="folha-cotas">' + e.numeros.map(function (n) { return '<div class="cota"><b>' + esc(n[0]) + '</b><span>' + esc(n[1]) + '</span></div>'; }).join('') + '</div>' : '') +
          '<ul>' + e.itens.map(function (it) {
            return '<li data-cat="' + it.cat + '"><span class="tag" style="--c:' + (CORES[it.cat] || 'var(--suave)') + '">' + esc(T((d.categorias || {})[it.cat] || it.cat)) + '</span><span class="txt">' + esc(it.texto) +
              (it.sub && it.sub.length ? '<ul class="sub">' + it.sub.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>' : '') +
              (it.commit ? ' <a class="commit" href="https://github.com/brunohdmacedo/brunohdmacedo.github.io/commit/' + esc(it.commit) + '" rel="noopener" target="_blank">' + esc(it.commit) + '</a>' : '') + '</span></li>';
          }).join('') + '</ul>' +
          '<table class="carimbo"><tr><th>' + T('Data') + '</th><td>' + quando(e) + '</td><th>' + T('Folha') + '</th><td>' + String(k + 1).padStart(2, '0') + '/' + String(total).padStart(2, '0') + '</td></tr>' +
          '<tr><th>' + T('Rev.') + '</th><td>' + String.fromCharCode(65 + Math.min(25, total - k - 1)) + '</td><th>' + T('Escala') + '</th><td>1:1</td></tr>' +
          '<tr><td colspan="4">brunohdmacedo.tech · B. H. D. Macedo</td></tr></table></article>';
      }).join('');
      // filtros
      var chip = function (val, rot, n, cor) { return '<button type="button" data-v="' + val + '" aria-pressed="false"' + (cor ? ' style="--c:' + cor + '"' : '') + '>' + esc(rot) + (n != null ? ' <small>' + n + '</small>' : '') + '</button>'; };
      cats.innerHTML = chip('todas', T('Todas'), nItens) + Object.keys(d.categorias || {}).filter(function (c) { return cont[c]; }).map(function (c) { return chip(c, T(d.categorias[c]), cont[c], CORES[c]); }).join('');
      anos.innerHTML = chip('todos', T('Todos os anos')) + Object.keys(porAno).sort().reverse().map(function (a) { return chip(a, a, porAno[a]); }).join('');
      cats.firstChild.setAttribute('aria-pressed', 'true'); anos.firstChild.setAttribute('aria-pressed', 'true');
      function aplicar() {
        var q = estado.q.normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase(), vis = 0;
        lista.querySelectorAll('.folha').forEach(function (f) {
          var algum = false;
          f.querySelectorAll('.folha > ul > li').forEach(function (li) {
            var ok = (estado.cat === 'todas' || li.dataset.cat === estado.cat) &&
              (!q || (f.querySelector('h2').textContent + ' ' + li.textContent).normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().indexOf(q) >= 0);
            li.hidden = !ok; if (ok) algum = true;
          });
          f.hidden = !algum || (estado.ano !== 'todos' && f.dataset.ano !== estado.ano);
          if (!f.hidden) vis++;
        });
        vazio.hidden = vis > 0;
      }
      [[cats, 'cat'], [anos, 'ano']].forEach(function (g) {
        g[0].addEventListener('click', function (ev) {
          var b = ev.target.closest('button'); if (!b) return;
          g[0].querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
          estado[g[1]] = b.dataset.v; aplicar();
        });
      });
      var tm; busca.addEventListener('input', function () { clearTimeout(tm); tm = setTimeout(function () { estado.q = busca.value.trim(); aplicar(); }, 120); });
      // números do topo
      var bs = main.querySelectorAll('#logNumeros b'), primeiro = E.length ? +E[E.length - 1].data.slice(0, 4) : new Date().getFullYear();
      contar(bs[0], total, 900); contar(bs[1], nItens, 1100); contar(bs[2], new Date().getFullYear() - primeiro + 1, 700);
      main.querySelector('#logNota').innerHTML = [].concat(d.nota || []).map(function (p) { return '<span>' + esc(p) + '</span>'; }).join('');
      // folhas entram ao rolar
      if ('IntersectionObserver' in window) {
        obs = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('visivel'); obs.unobserve(x.target); } }); }, {rootMargin: '0px 0px -8% 0px'});
        lista.querySelectorAll('.folha').forEach(function (f) { obs.observe(f); });
      } else lista.querySelectorAll('.folha').forEach(function (f) { f.classList.add('visivel'); });
    }).catch(function () { lista.innerHTML = '<p class="log-carregando">' + T('Não foi possível carregar o histórico.') + '</p>'; });
    // as folhas do fundo se movem devagar com a rolagem
    var fundo = main.querySelector('.folhas-fundo'), raf = 0;
    function rolar() { if (raf) return; raf = requestAnimationFrame(function () { raf = 0; if (fundo) fundo.style.setProperty('--rol', Math.min(scrollY, 4000) + 'px'); }); }
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) addEventListener('scroll', rolar, {passive: true});
    return function () { vivo = false; if (obs) obs.disconnect(); removeEventListener('scroll', rolar); };
  };
})();
