/* terminal.js — página inicial: nome e descrição "digitados" como num terminal; depois o prompt fica
   esperando comandos (sobre, pesquisa, status, historico, contato, brumare, ajuda, limpar).
   Os textos em português passam por I18N.t; as traduções estão em _fontes/i18n.tsv. */
(function () {
  'use strict';
  // logo animada (SMIL): parada para quem pede menos movimento
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) addEventListener('DOMContentLoaded', function () { document.querySelectorAll('svg.logo-m').forEach(function (v) { v.pauseAnimations && v.pauseAnimations(); }); });
  var T = function (s) { return window.I18N ? I18N.t(s) : s; };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };

  var HIST = [
    ['2026 – hoje', 'Mestrado em Física Aplicada, UNILA'],
    ['2023 – hoje', 'Ciência dos materiais com DFT e aprendizado profundo'],
    ['2025', 'Menções honrosas e 3º lugar no concurso de pontes'],
    ['2024 – 2025', 'Estágio em firmware para conversores de potência'],
    ['2024', 'Menção honrosa no SIEPE 2024'],
    ['2023', 'Melhor projeto de extensão, CREA-PR'],
    ['2022', 'Menções honrosas no SIEPE 2022'],
    ['2021 – 2023', 'Vice-presidente e presidente do CAENFIS'],
    ['2020 – 2025', 'Iniciação científica em ciência de dados, LACA'],
    ['2020 – 2025', 'Monitoria'],
    ['2020 – 2026', 'Engenharia Física, UNILA']
  ];
  var CMD = {
    ajuda: function () {
      return '<p>' + T('Comandos disponíveis:') + '</p>' + [
        ['sobre', 'quem sou e onde estudo'], ['pesquisa', 'as três linhas de pesquisa'], ['status', 'o que estou fazendo agora'],
        ['historico', 'formação, pesquisa e prêmios, do mais recente ao mais antigo'], ['contato', 'e-mail e perfis'],
        ['brumare', 'o software de pós-processamento DFT'], ['github', 'os repositórios no GitHub'], ['grupos', 'grupos de pesquisa de que faço parte'], ['limpar', 'limpa o terminal']
      ].map(function (c) { return '<div><b>' + T(c[0]) + '</b> — ' + T(c[1]) + '</div>'; }).join('');
    },
    sobre: function () {
      return '<p>' + T('Engenheiro físico pela UNILA e mestrando em Física Aplicada no PPGFISA/UNILA, com bolsa do CNPq.') + '</p><p>' +
        T('Orientação de J. R. C. Salgado e coorientação de R. S. da Lapa.') + '</p><p>' +
        T('Junto física, computação e dados: cálculos ab initio, aprendizado de máquina e software livre.') + '</p><p><a href="sobre.html">sobre.html</a></p>';
    },
    pesquisa: function () {
      return '<div>[1] ' + T('Defeitos substitucionais no MgH₂ por DFT (CASTEP): como dopantes mudam a estabilidade e a liberação de hidrogênio.') + '</div>' +
        '<div>[2] ' + T('Aprendizado de máquina para prever propriedades de materiais 2D (bases C2DB e CMR).') + '</div>' +
        '<div>[3] ' + T('Exoplanetas em curvas de luz do Kepler: 16 algoritmos comparados; o LightGBM chegou a 82,92 % de acurácia.') + '</div>' +
        '<p><a href="pesquisa.html">pesquisa.html</a></p>';
    },
    status: function () {
      return [['Mestrado em Física Aplicada', 'PPGFISA/UNILA, com bolsa do CNPq. Orientação de J. R. C. Salgado e coorientação de R. S. da Lapa.'],
        ['Defeitos substitucionais no MgH₂', 'Cálculos DFT com o CASTEP para entender como dopantes mudam a estabilidade e a liberação de hidrogênio.'],
        ['BrUMaRe 2.0.3', 'Software livre que transforma a saída de cálculos DFT em bandas, DOS, mapas de densidade e análise de defeitos.']]
        .map(function (x) { return '<div><span class="ano">●</span><b>' + T(x[0]) + '</b><br><span class="ano"></span>' + T(x[1]) + '</div>'; }).join('');
    },
    historico: function () {
      return HIST.map(function (h) { return '<div><span class="ano">' + T(h[0]) + '</span>' + T(h[1]) + '</div>'; }).join('') + '<p><a href="trajetoria.html">trajetoria.html</a></p>';
    },
    contato: function () {
      return '<div><a href="mailto:brunohdmacedo@gmail.com">brunohdmacedo@gmail.com</a></div><div><a href="http://lattes.cnpq.br/7842985016416991">Lattes</a> · <a href="https://orcid.org/0000-0002-8152-0950">ORCID</a> · <a href="https://scholar.google.com/citations?user=zl-LdTMAAAAJ">Google Scholar</a> · <a href="https://github.com/brunohdmacedo">GitHub</a></div>';
    },
    grupos: function () {
      return '<p><b>' + T('Atualmente') + '</b></p>' + '<div>● Grupo de Pesquisa em Eletroquímica e Caracterização de Materiais — UNILA</div><div>● Inteligência Computacional e Inserção Tecnológica — UNILA</div><div>● Laboratório Interdisciplinar de Modelagem e Computação Científica Aplicada (LIMCCA) — UNILA</div><div>● Laboratório de Computação Aplicada (LACA) — UNILA</div><div>● Grupo de Novos Materiais com Aplicações em Nanodispositivos e Energia Limpa (GANEL) — UNILA</div>' + '<p><b>' + T('Já fiz parte') + '</b></p>' + '<div>○ Laboratório de Tecnologia, Inovação e Pesquisa em Energia (LaTIPE) — UNILA</div><div>○ Grupo de Pesquisa em Eletroquímica e Caracterização de Materiais, Inteligência Computacional e Inserção Tecnológica — UNILA</div><div>○ Laboratório de Entomologia Computacional — COEN, Universidade Estadual do Oeste do Paraná (UNIOESTE)</div>' + '<p><a href="sobre.html#grupos">sobre.html#grupos</a></p>';
    },
    github: function () {
      return '<p>' + T('Repositórios públicos em linha do tempo, dos mais recentes aos mais antigos.') + '</p><p><a href="github.html">github.html</a> · <a href="https://github.com/brunohdmacedo">github.com/brunohdmacedo</a></p>';
    },
    brumare: function () {
      return '<p>' + T('BrUMaRe 2.0.3: bandas, DOS, PDOS, densidade de carga, diferença de densidade e defeitos a partir de CASTEP, VASP, SIESTA, Quantum ESPRESSO e ORCA.') + '</p><p><a href="/brumare/">/brumare/</a> · <a href="software.html">software.html</a></p>';
    }
  };
  var ALIAS = {help: 'ajuda', ayuda: 'ajuda', '?': 'ajuda', about: 'sobre', whoami: 'sobre', 'acerca': 'sobre', research: 'pesquisa', investigacion: 'pesquisa', 'investigación': 'pesquisa',
    now: 'status', agora: 'status', estado: 'status', history: 'historico', 'histórico': 'historico', historial: 'historico', contact: 'contato', contacto: 'contato',
    clear: 'limpar', cls: 'limpar', limpiar: 'limpar', software: 'brumare', repos: 'github', groups: 'grupos', grupos_: 'grupos', labs: 'grupos', repositorios: 'github', git: 'github'};

  window.TERMINAL = function (main) {
    var term = main.querySelector('#term'); if (!term) return null;
    var saida = term.querySelector('#termSaida'), form = term.querySelector('#termForm'), inp = term.querySelector('#termCmd');
    var reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches, timers = [], hist = [], hi = 0, vivo = true;
    var alvos = [].slice.call(term.querySelectorAll('.lin .cmd, h1, .sub'));
    var resto = [form, term.querySelector('.term-dica')];

    function ajustar() { inp.style.width = Math.max(1, inp.value.length) + 'ch'; }
    function terminar() {
      timers.forEach(clearTimeout); timers = [];
      alvos.forEach(function (el) { el.classList.remove('digitar'); var d = el.querySelector('.dg'); if (d) d.remove(); var ln = el.closest('.lin'); if (ln) ln.classList.remove('espera'); });
      resto.forEach(function (el) { if (el) el.style.visibility = ''; });
    }
    function digitar(i) {
      if (!vivo) return;
      if (i >= alvos.length) { terminar(); return; }
      var el = alvos[i], txt = el.textContent, d = document.createElement('span'), k = 0;
      var ln = el.closest('.lin'); if (ln) ln.classList.remove('espera');
      d.className = 'dg'; d.setAttribute('translate', 'no'); d.setAttribute('aria-hidden', 'true'); el.appendChild(d);
      var passo = el.tagName === 'H1' ? 55 : el.classList.contains('cmd') ? 70 : 14;
      (function tecla() {
        if (!vivo) return;
        k += el.tagName === 'P' ? 2 : 1; d.textContent = txt.slice(0, k);
        if (k < txt.length) timers.push(setTimeout(tecla, passo + (Math.random() * passo * 0.6)));
        else { timers.push(setTimeout(function () { el.classList.remove('digitar'); d.remove(); digitar(i + 1); }, el.classList.contains('cmd') ? 260 : 380)); }
      })();
    }
    function rodar(bruto) {
      var c = (bruto || '').trim(), nome = c.toLowerCase().split(/\s+/)[0] || '';
      if (!c) return;
      hist.push(c); hi = hist.length;
      nome = ALIAS[nome] || nome;
      if (nome === 'limpar') { saida.innerHTML = ''; return; }
      var r = CMD[nome] ? CMD[nome]() : '<span class="erro">' + T('comando não encontrado:') + ' ' + esc(c) + '</span> — ' + T('digite ajuda');
      saida.insertAdjacentHTML('beforeend', '<div class="eco"><span class="ps">$</span><b>' + esc(c) + '</b></div><div class="res">' + r + '</div>');
      saida.scrollTop = saida.scrollHeight;
    }
    form.addEventListener('submit', function (e) { e.preventDefault(); terminar(); rodar(inp.value); inp.value = ''; ajustar(); });
    inp.addEventListener('input', ajustar);
    inp.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowUp' && hi > 0) { hi--; inp.value = hist[hi]; ajustar(); e.preventDefault(); }
      else if (e.key === 'ArrowDown') { hi = Math.min(hist.length, hi + 1); inp.value = hist[hi] || ''; ajustar(); e.preventDefault(); }
      else if (e.key === 'Tab' && inp.value) { var m = Object.keys(CMD).concat(['limpar']).filter(function (k) { return k.indexOf(inp.value.toLowerCase()) === 0; }); if (m.length === 1) { inp.value = m[0]; ajustar(); e.preventDefault(); } }
    });
    term.querySelectorAll('[data-cmd]').forEach(function (b) { b.addEventListener('click', function () { terminar(); rodar(b.dataset.cmd); inp.focus({preventScroll: true}); }); });
    form.addEventListener('click', function () { inp.focus(); });
    var aoIdioma = function () { terminar(); saida.innerHTML = ''; };
    addEventListener('idioma', aoIdioma);
    ajustar();
    if (!reduzir) {
      alvos.forEach(function (el) { el.classList.add('digitar'); var ln = el.closest('.lin'); if (ln) ln.classList.add('espera'); });
      resto.forEach(function (el) { if (el) el.style.visibility = 'hidden'; });
      timers.push(setTimeout(function () { digitar(0); }, 350));
    }
    return function () { vivo = false; terminar(); removeEventListener('idioma', aoIdioma); };
  };
})();
