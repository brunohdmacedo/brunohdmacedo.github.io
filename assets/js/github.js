/* github.js — página GitHub: perfil e linha do tempo dos repositórios (mais recentes primeiro).
   Dados: data/github.json (gravado toda semana por scripts/atualizar_github.py); se faltar ou tiver mais de
   8 dias, a página pergunta à API pública do GitHub no próprio navegador. Nada é inventado: repositório sem
   descrição aparece só com nome, datas e linguagem. */
(function () {
  'use strict';
  var USUARIO = 'brunohdmacedo', API = 'https://api.github.com/users/' + USUARIO;
  var T = function (s) { return window.I18N ? I18N.t(s) : s; };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  var CORES = {Python: '#3572A5', JavaScript: '#F1E05A', HTML: '#E34C26', CSS: '#563D7C', 'Jupyter Notebook': '#DA5B0B', TypeScript: '#3178C6', C: '#555555', 'C++': '#F34B7D', Fortran: '#4D41B1', Shell: '#89E051', TeX: '#3D6117', R: '#198CE7', Julia: '#A270BA', MATLAB: '#E16737', Java: '#B07219', Kotlin: '#A97BFF', Rust: '#DEA584', Go: '#00ADD8'};
  function dataBR(iso) {
    if (!iso) return '—';
    var l = (window.I18N && I18N.idioma) || 'pt', loc = l === 'en' ? 'en-GB' : l === 'es' ? 'es' : 'pt-BR';
    return new Date(iso).toLocaleDateString(loc, {day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC'});
  }
  function limpar(r) {
    return {nome: r.name, url: r.html_url, descricao: r.description || '', fork: !!r.fork, arquivado: !!r.archived, criado: r.created_at,
      atualizado: r.pushed_at || r.updated_at, linguagem: r.language || '', estrelas: r.stargazers_count || 0, forks: r.forks_count || 0,
      topicos: r.topics || [], site: r.homepage || '', licenca: r.license && r.license.spdx_id && r.license.spdx_id !== 'NOASSERTION' ? r.license.spdx_id : ''};
  }
  function aoVivo() {
    return Promise.all([fetch(API).then(function (r) { if (!r.ok) throw r.status; return r.json(); }),
      fetch(API + '/repos?per_page=100&type=owner&sort=created').then(function (r) { if (!r.ok) throw r.status; return r.json(); })])
      .then(function (x) {
        var p = x[0];
        return {atualizado: new Date().toISOString(), fonte: 'api', perfil: {nome: p.name, bio: p.bio, foto: p.avatar_url, repos: p.public_repos, seguidores: p.followers, seguindo: p.following, desde: p.created_at},
          repos: x[1].map(limpar)};
      });
  }

  window.PAGINAS = window.PAGINAS || {};
  window.PAGINAS.github = function (main) {
    var lista = main.querySelector('#ghLinha'); if (!lista) return;
    var D = null, ordem = 'criado', vivo = true;

    function desenhar() {
      if (!D || !vivo) return;
      var P = D.perfil || {}, R = D.repos || [], ling = main.querySelector('#ghLing').value, forks = main.querySelector('#ghForks').checked;
      // perfil e números
      var foto = main.querySelector('#ghFoto'); if (P.foto) { foto.src = P.foto; foto.hidden = false; }
      main.querySelector('#ghBio').textContent = P.bio || '';
      var prop = R.filter(function (r) { return !r.fork; });
      main.querySelector('#mRepos').textContent = P.repos != null ? P.repos : R.length;
      main.querySelector('#mEstrelas').textContent = prop.reduce(function (a, r) { return a + r.estrelas; }, 0);
      main.querySelector('#mForks').textContent = prop.reduce(function (a, r) { return a + r.forks; }, 0);
      main.querySelector('#mSeg').textContent = P.seguidores != null ? P.seguidores : '—';
      // linguagens (pela linguagem principal de cada repositório próprio)
      var cont = {}; prop.forEach(function (r) { if (r.linguagem) cont[r.linguagem] = (cont[r.linguagem] || 0) + 1; });
      var tot = Object.values(cont).reduce(function (a, b) { return a + b; }, 0), ord = Object.entries(cont).sort(function (a, b) { return b[1] - a[1]; });
      main.querySelector('#ghLangs').innerHTML = tot ? '<div class="gh-barra">' + ord.map(function (e) { return '<span style="flex:' + e[1] + ';background:' + (CORES[e[0]] || '#8B93B5') + '" title="' + esc(e[0]) + '"></span>'; }).join('') + '</div><ul>' +
        ord.map(function (e) { return '<li><i style="background:' + (CORES[e[0]] || '#8B93B5') + '"></i>' + esc(e[0]) + ' <span>' + Math.round(100 * e[1] / tot) + ' %</span></li>'; }).join('') + '</ul>' : '';
      var sel = main.querySelector('#ghLing'); if (sel.options.length === 1) ord.forEach(function (e) { var o = document.createElement('option'); o.value = o.textContent = e[0]; sel.appendChild(o); });
      // linha do tempo
      var vis = R.filter(function (r) { return (forks || !r.fork) && (!ling || r.linguagem === ling); })
        .sort(function (a, b) { return new Date(b[ordem]) - new Date(a[ordem]); });
      var ano = null;
      lista.innerHTML = vis.map(function (r) {
        var d = new Date(r[ordem]).getFullYear(), cab = d !== ano ? '<li class="gh-ano" aria-hidden="true"><span>' + d + '</span></li>' : ''; ano = d;
        var meta = [r.linguagem ? '<span class="gh-l"><i style="background:' + (CORES[r.linguagem] || '#8B93B5') + '"></i>' + esc(r.linguagem) + '</span>' : '',
          r.estrelas ? '<span>★ ' + r.estrelas + '</span>' : '', r.forks ? '<span>⑂ ' + r.forks + '</span>' : '', r.licenca ? '<span translate="no">' + esc(r.licenca) + '</span>' : '',
          r.fork ? '<span class="gh-tag">fork</span>' : '', r.arquivado ? '<span class="gh-tag">' + T('arquivado') + '</span>' : ''].filter(Boolean).join('');
        return cab + '<li class="gh-repo' + (r.descricao ? '' : ' sem-desc') + '"><div class="gh-ponto" aria-hidden="true"></div><div class="gh-corpo">' +
          '<h3><a href="' + esc(r.url) + '" rel="noopener" target="_blank" translate="no">' + esc(r.nome) + '</a></h3>' +
          (r.descricao ? '<p class="gh-desc" translate="no">' + esc(r.descricao) + '</p>' : '') +
          (r.topicos.length ? '<p class="gh-topicos" translate="no">' + r.topicos.map(function (t) { return '<span>' + esc(t) + '</span>'; }).join('') + '</p>' : '') +
          '<p class="gh-meta">' + meta + '</p>' +
          '<p class="gh-datas">' + T('criado em') + ' ' + dataBR(r.criado) + ' · ' + T('última atualização') + ' ' + dataBR(r.atualizado) +
          (r.site ? ' · <a href="' + esc(r.site) + '" rel="noopener" target="_blank">' + T('site do projeto') + '</a>' : '') + '</p></div></li>';
      }).join('') || '<li class="gh-vazio">' + T('Nenhum repositório com esse filtro.') + '</li>';
      main.querySelector('#ghNota').textContent = T('Dados do GitHub de') + ' ' + dataBR(D.atualizado) + '. ' + T('Repositórios sem descrição aparecem só com nome, datas e linguagem.');
    }
    function falhou() {
      main.querySelector('#ghNota').innerHTML = esc(T('Não foi possível ler o GitHub agora.')) + ' <a href="https://github.com/' + USUARIO + '?tab=repositories" rel="noopener" target="_blank">' + esc(T('Ver os repositórios no GitHub')) + '</a>';
    }
    fetch('data/github.json', {cache: 'no-cache'}).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; })
      .then(function (j) {
        var novo = j && j.repos && j.repos.length && (Date.now() - new Date(j.atualizado)) < 8 * 864e5;
        if (novo) return j;
        return aoVivo().catch(function () { return j && j.repos && j.repos.length ? j : null; });
      })
      .then(function (j) { if (!vivo) return; if (!j) { falhou(); return; } D = j; desenhar(); });

    main.querySelectorAll('#ghOrdem [data-o]').forEach(function (b) {
      b.addEventListener('click', function () { ordem = b.dataset.o; main.querySelectorAll('#ghOrdem [data-o]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); desenhar(); });
    });
    main.querySelector('#ghLing').addEventListener('change', desenhar);
    main.querySelector('#ghForks').addEventListener('change', desenhar);
    var aoIdioma = function () { desenhar(); }; addEventListener('idioma', aoIdioma);
    return function () { vivo = false; removeEventListener('idioma', aoIdioma); };
  };
})();
