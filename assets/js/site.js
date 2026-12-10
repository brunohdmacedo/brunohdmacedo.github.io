/* site.js — comportamento comum a todas as páginas:
   tema, menu, idioma, cabeçalho com bandas, navegação sem recarregar e inicialização de cada página. */
(function () {
  'use strict';
  var raiz = document.documentElement;
  var reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.PAGINAS = window.PAGINAS || {};          // cada página registra aqui: PAGINAS.nome = function(main){ ...; return limpar }
  var limparAtual = null;

  /* ---------- cores do tema (lidas do CSS, para os canvas) ---------- */
  window.CORES = function () {
    var cs = getComputedStyle(raiz), c = {};
    ['fundo', 'fundo2', 'painel', 'painel2', 'linha', 'linha2', 'texto', 'suave', 'fraco', 'ouro', 'ciano', 'violeta', 'mais', 'menos']
      .forEach(function (k) { c[k] = cs.getPropertyValue('--' + k).trim(); });
    c.claro = temaAtual() === 'claro';
    return c;
  };
  function temaAtual() {
    return raiz.dataset.tema || (matchMedia('(prefers-color-scheme: light)').matches ? 'claro' : 'escuro');
  }
  window.rgba = function (hex, a) {
    hex = hex.replace('#', ''); if (hex.length === 3) hex = hex.split('').map(function (x) { return x + x; }).join('');
    var n = parseInt(hex, 16); return 'rgba(' + (n >> 16 & 255) + ',' + (n >> 8 & 255) + ',' + (n & 255) + ',' + a + ')';
  };

  /* ---------- tema ---------- */
  var bTema = document.getElementById('tema');
  function rotularTema() {
    var claro = temaAtual() === 'claro';
    bTema.setAttribute('aria-label', claro ? 'Usar tema escuro' : 'Usar tema claro');
    bTema.title = bTema.getAttribute('aria-label');
    if (window.I18N) I18N.aplicar(bTema);
  }
  bTema.addEventListener('click', function () {
    var novo = temaAtual() === 'claro' ? 'escuro' : 'claro';
    raiz.dataset.tema = novo;
    try { localStorage.setItem('tema', novo); } catch (e) {}
    rotularTema();
    dispatchEvent(new Event('tema'));
    desenharBandas();
  });
  rotularTema();

  /* ---------- menu (telas estreitas) ---------- */
  var topo = document.getElementById('topo'), bMenu = document.getElementById('menu');
  function fecharMenu() { topo.classList.remove('aberto'); bMenu.setAttribute('aria-expanded', 'false'); }
  bMenu.addEventListener('click', function () {
    var ab = topo.classList.toggle('aberto'); bMenu.setAttribute('aria-expanded', ab ? 'true' : 'false');
  });
  addEventListener('keydown', function (e) { if (e.key === 'Escape') fecharMenu(); });

  /* ---------- idioma ---------- */
  var sel = document.getElementById('idioma');
  if (window.I18N) {
    sel.value = I18N.idioma;
    sel.addEventListener('change', function () { I18N.definir(sel.value); rotularTema(); dispatchEvent(new Event('idioma')); });
  }

  document.getElementById('ano').textContent = new Date().getFullYear();
  // endereços da página antiga (uma página só, com âncoras) levam às páginas novas
  var ANTIGAS = {sobre: 'sobre.html', pesquisa: 'pesquisa.html', lab: 'laboratorio.html', trajetoria: 'trajetoria.html', premios: 'trajetoria.html#premios',
    producao: 'producao.html', atuacao: 'trajetoria.html#premios', contato: 'contato.html', 'sobre-brumare': 'software.html'};
  if ((raiz.dataset.page === 'inicio') && ANTIGAS[location.hash.slice(1)]) location.replace(ANTIGAS[location.hash.slice(1)]);

  /* ---------- cabeçalho de página: bandas de energia com o título no gap, sobre o nível de Fermi ---------- */
  function semente(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return function () { h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return ((h >>> 0) % 10000) / 10000; }; }
  function desenharBandas() {
    var cab = document.querySelector('.cab'); if (!cab) return;
    var svg = cab.querySelector('svg.bandas'), h1 = cab.querySelector('h1');
    if (!svg || !h1) return;
    var W = cab.clientWidth, H = cab.clientHeight, C = window.CORES(), r = semente(raiz.dataset.page || 'x');
    var rc = cab.getBoundingClientRect(), rh = h1.getBoundingClientRect();
    var ef = Math.min(H - 30, rh.bottom - rc.top + 6), topoT = rh.top - rc.top;   // E_F logo abaixo do título
    var x0 = Math.max(W * 0.42, W - 760), n = 4, seg = (W - x0) / n, pts = 90, out = [];
    var rotulos = ['Γ', 'X', 'M', 'Γ', 'Z'];
    // 3 bandas de valência (abaixo de E_F) e 3 de condução (acima), com um gap em volta do título
    for (var b = 0; b < 6; b++) {
      var val = b < 3, base = val ? ef + 34 + b * 26 : Math.max(18, topoT - 6 - (b - 3) * 22);
      var amp = 10 + r() * 22, f1 = 0.6 + r() * 1.6, f2 = r() * 6, d = '';
      for (var i = 0; i <= pts; i++) {
        var t = i / pts, k = t * n, y = base + (val ? 1 : -1) * amp * (Math.cos(Math.PI * k * f1 / 2 + f2) * 0.6 + Math.cos(Math.PI * k) * 0.4);
        d += (i ? 'L' : 'M') + (x0 + t * (W - x0)).toFixed(1) + ' ' + y.toFixed(1);
      }
      out.push('<path d="' + d + '" fill="none" stroke="' + (val ? C.violeta : C.ciano) + '" stroke-width="1.4" stroke-opacity="' + (0.22 + 0.08 * (2 - (b % 3))) + '"/>');
    }
    for (var j = 0; j <= n; j++) {
      var xv = x0 + j * seg;
      out.push('<line x1="' + xv + '" x2="' + xv + '" y1="0" y2="' + H + '" stroke="' + C.linha + '" stroke-width="1" stroke-opacity=".7"/>');
      out.push('<text x="' + (xv + 6) + '" y="' + (H - 12) + '" fill="' + C.fraco + '" font-family="STIX Two Text,serif" font-style="italic" font-size="14">' + rotulos[j] + '</text>');
    }
    out.push('<line x1="0" x2="' + W + '" y1="' + ef + '" y2="' + ef + '" stroke="' + C.ouro + '" stroke-width="1.3" stroke-dasharray="10 4 2 4" stroke-opacity=".9"/>');
    out.push('<text x="' + (W - 14) + '" y="' + (ef - 8) + '" text-anchor="end" fill="' + C.ouro + '" font-family="STIX Two Text,serif" font-style="italic" font-size="15">E<tspan font-size="11" dy="3">F</tspan></text>');
    var grad = '<defs><linearGradient id="esmaece" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity="1"/></linearGradient>' +
      '<mask id="mascara"><rect width="' + W + '" height="' + H + '" fill="url(#esmaece)"/></mask></defs>';
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    svg.innerHTML = grad + '<g mask="url(#mascara)">' + out.join('') + '</g>';
  }
  var tRes; addEventListener('resize', function () { clearTimeout(tRes); tRes = setTimeout(desenharBandas, 120); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(desenharBandas);

  /* ---------- recursos comuns das páginas ---------- */
  function comuns(main) {
    // filtros de publicações
    main.querySelectorAll('.filtros[data-lista]').forEach(function (f) {
      var lista = document.getElementById(f.dataset.lista);
      f.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return;
        f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        lista.querySelectorAll('.pub').forEach(function (p) { p.hidden = b.dataset.f !== 'todas' && p.dataset.tipo !== b.dataset.f; });
      });
    });
    // copiar e-mail
    main.querySelectorAll('[data-copiar]').forEach(function (b) {
      b.addEventListener('click', function () {
        var txt = b.dataset.copiar, ok = function () { b.textContent = I18N.t('Copiado'); setTimeout(function () { b.textContent = I18N.t('Copiar e-mail'); }, 1800); };
        if (navigator.clipboard) navigator.clipboard.writeText(txt).then(ok, ok); else ok();
      });
    });
    // citações (página de produção)
    if (main.querySelector('#pubs')) citacoes(main);
  }

  /* ---------- citações: data/citacoes.json (atualizado toda semana pelo GitHub Actions) ---------- */
  function norm(s) { return (s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim(); }
  function citacoes(main) {
    fetch('data/citacoes.json', {cache: 'no-cache'}).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      if (!d) return;
      var m = d.metrics || {}, gs = m.google_scholar || {}, oa = m.openalex || {}, box = main.querySelector('#metricas');
      if (box) {
        box.innerHTML = '<div><b>' + (gs.total_citations != null ? gs.total_citations : '—') + '</b><span>' + I18N.t('citações (Google Acadêmico)') + '</span></div>' +
          '<div><b>' + (gs.h_index != null ? gs.h_index : '—') + '</b><span>' + I18N.t('índice h') + '</span></div>' +
          '<div><b>' + (oa.total_citations != null ? oa.total_citations : '—') + '</b><span>' + I18N.t('citações (OpenAlex)') + '</span></div>';
        var nota = main.querySelector('#metricas-nota');
        if (nota && d.updated_at) nota.textContent = I18N.t('Atualizado em') + ' ' + new Date(d.updated_at).toLocaleDateString(I18N.idioma === 'pt' ? 'pt-BR' : I18N.idioma);
      }
      var pubs = d.publications || [];
      main.querySelectorAll('.pub[data-titulo]').forEach(function (el) {
        var t = norm(el.dataset.titulo), doi = (el.dataset.doi || '').toLowerCase();
        var p = pubs.find(function (x) { return (doi && x.doi && x.doi.toLowerCase() === doi) || norm(x.title).indexOf(t.slice(0, 60)) === 0 || t.indexOf(norm(x.title).slice(0, 60)) === 0; });
        if (!p) return;
        var c = Math.max((p.citations || {}).google_scholar || 0, (p.citations || {}).openalex || 0, p.cited_by_count || 0);
        if (c > 0 && !el.querySelector('.citado')) {
          var s = document.createElement('span'); s.className = 'citado'; s.textContent = I18N.t('citado') + ' ' + c + '×';
          el.querySelector('h3').appendChild(s);
        }
      });
    }).catch(function () {});
  }

  /* ---------- inicialização da página atual ---------- */
  function iniciar(main) {
    var nome = raiz.dataset.page = main.dataset.pagina || raiz.dataset.page;
    document.querySelectorAll('.nav a').forEach(function (a) {
      var alvo = a.getAttribute('href').replace(/^\.?\//, '') || 'index.html';
      if (alvo === nome + '.html' || (nome === 'inicio' && alvo === 'index.html') || (nome === 'software' && alvo === 'brumare/')) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    if (window.I18N) I18N.aplicar(document.body);
    desenharBandas();
    comuns(main);
    if (limparAtual) { try { limparAtual(); } catch (e) {} limparAtual = null; }
    var f = window.PAGINAS[nome];
    if (f) { try { limparAtual = f(main) || null; } catch (e) { console.error(e); } }
  }

  /* ---------- navegação sem recarregar (com View Transitions quando houver) ---------- */
  var PAGS = ['index.html', 'sobre.html', 'pesquisa.html', 'laboratorio.html', 'software.html', 'trajetoria.html', 'producao.html', 'contato.html'];
  function interna(a) {
    if (!a || a.target || a.hasAttribute('download') || a.origin !== location.origin) return false;
    var arq = a.pathname.split('/').pop() || 'index.html';
    return PAGS.indexOf(arq) >= 0 && a.pathname.replace(arq, '') === location.pathname.replace(/[^/]*$/, '');
  }
  function carregar(url, empilhar) {
    raiz.classList.add('carregando');
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(function (html) {
      var doc = new DOMParser().parseFromString(html, 'text/html'), novo = doc.querySelector('main');
      if (!novo) throw new Error('sem main');
      var trocar = function () {
        var main = document.getElementById('conteudo');
        main.innerHTML = novo.innerHTML;
        main.dataset.pagina = novo.dataset.pagina;
        document.title = doc.title;
        var d1 = document.querySelector('meta[name=description]'), d2 = doc.querySelector('meta[name=description]');
        if (d1 && d2) d1.content = d2.content;
        raiz.dataset.page = novo.dataset.pagina;
        if (empilhar) history.pushState({}, '', url);
        var u = new URL(url, location.href);
        if (u.hash && document.querySelector(u.hash)) document.querySelector(u.hash).scrollIntoView(); else scrollTo(0, 0);
        iniciar(main);
        main.focus({preventScroll: true});
      };
      if (document.startViewTransition && !reduzir) document.startViewTransition(trocar); else {
        trocar(); var m = document.getElementById('conteudo'); m.classList.remove('entrando'); void m.offsetWidth; m.classList.add('entrando');
      }
    }).catch(function () { location.href = url; })
      .finally(function () { raiz.classList.remove('carregando'); });
  }
  if (location.protocol !== 'file:' && window.fetch && window.DOMParser && history.pushState) {
    document.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest('a'); if (!interna(a)) return;
      if (a.pathname === location.pathname && a.hash) return;              // âncora na mesma página
      e.preventDefault(); fecharMenu();
      if (a.pathname === location.pathname && !a.hash) { scrollTo({top: 0, behavior: reduzir ? 'auto' : 'smooth'}); return; }
      carregar(a.href, true);
    });
    addEventListener('popstate', function () { carregar(location.href, false); });
  }
  document.querySelectorAll('.nav a').forEach(function (a) { a.addEventListener('click', fecharMenu); });

  var feito = false;
  function primeiro() { if (feito) return; feito = true; iniciar(document.getElementById('conteudo')); }
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', primeiro); else setTimeout(primeiro, 0);
})();
