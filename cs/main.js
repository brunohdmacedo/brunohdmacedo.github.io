/* ==========================================================================
   BHS CS2 · @CanalDoBHS — MOTOR UNIFICADO (DOOMSDAY × X-MEN '97)
   Atende: index.html · sorteios.html · eclypse.html
   ========================================================================== */
(function () {
  'use strict';

  var prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var savedCalm = null;
  try { savedCalm = localStorage.getItem('bhs.cs.calm'); } catch (e) {}
  var calmMode = savedCalm !== null ? savedCalm === '1' : prefersReduced;

  /* Barra do Premier: o raio "dispara" e o número sobe quando entra na tela */
  var meter = document.querySelector('.premier-meter[data-atual]');
  var reduceMeter = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (meter && !reduceMeter && 'IntersectionObserver' in window) {
    var target = Number(meter.dataset.atual);
    var label = meter.querySelector('.meter-atual');
    var fill = meter.querySelector('.meter-fill');
    fill.style.width = '0';
    var meterWatcher = new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) return;
      meterWatcher.disconnect();
      fill.style.width = '';
      var start = null;
      requestAnimationFrame(function step(now) {
        start = start || now;
        var t = Math.min(1, (now - start) / 2800);
        label.textContent = Math.round(target * (1 - Math.pow(1 - t, 3))).toLocaleString('pt-BR');
        if (t < 1) requestAnimationFrame(step);
      });
    }, { threshold: 0.4 });
    meterWatcher.observe(meter);
  }

  /* 1. Barra de progresso de scroll */
  var progressBar = document.getElementById('scroll-progress');
  function updateProgress() {
    if (!progressBar) return;
    var max = document.documentElement.scrollHeight - window.innerHeight;
    var pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
    progressBar.style.width = pct + '%';
  }
  window.addEventListener('scroll', updateProgress, { passive: true });
  updateProgress();

  /* 2. Toast + Explosão HQ / Doomsday */
  var toastTimer = null;
  function showToast(msg) {
    var toast = document.getElementById('comic-toast');
    if (!toast) return;
    toast.querySelector('span').textContent = msg;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('show'); }, 2400);
  }

  function spawnComicBurst(text, x, y, bg) {
    if (calmMode) return;
    var el = document.createElement('div');
    el.className = 'comic-burst';
    el.textContent = text;
    if (bg) el.style.background = bg;
    el.style.left = (x || window.innerWidth / 2) + 'px';
    el.style.top = (y || window.innerHeight / 2) + 'px';
    document.body.appendChild(el);
    setTimeout(function () { el.remove(); }, 780);
  }

  /* 3. Cópia universal de cupons e comandos */
  function fallbackCopy(value, cb) {
    var ta = document.createElement('textarea');
    ta.value = value;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    ta.remove();
    cb();
  }

  function copyText(value, btn, event, burstWord) {
    var done = function () {
      var rect = btn ? btn.getBoundingClientRect() : null;
      var x = event && event.clientX ? event.clientX : (rect ? rect.left + rect.width / 2 : window.innerWidth / 2);
      var y = event && event.clientY ? event.clientY : (rect ? rect.top : window.innerHeight / 2);
      spawnComicBurst(burstWord || 'COPIADO!', x, y);
      showToast('Copiado: ' + (value.length > 40 ? value.slice(0, 40) + '…' : value));
      if (btn) {
        var span = btn.querySelector('[data-label]') || btn;
        var prev = span.textContent;
        span.textContent = 'COPIADO!';
        setTimeout(function () { span.textContent = prev; }, 1600);
      }
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(done).catch(function () { fallbackCopy(value, done); });
    } else {
      fallbackCopy(value, done);
    }
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-copy]');
    if (!btn) return;
    copyText(btn.dataset.copy, btn, e, btn.dataset.burst || 'COPIADO!');
  });

  /* 4. Menu mobile */
  var menuBtn = document.getElementById('menu-btn');
  var navLinks = document.getElementById('nav-links');
  if (menuBtn && navLinks) {
    menuBtn.addEventListener('click', function () {
      var open = navLinks.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menuBtn.innerHTML = open ? '<i class="fa-solid fa-xmark"></i>' : '<i class="fa-solid fa-bars"></i>';
    });
    navLinks.addEventListener('click', function (e) {
      if (e.target.closest('a') && navLinks.classList.contains('open')) {
        navLinks.classList.remove('open');
        menuBtn.setAttribute('aria-expanded', 'false');
        menuBtn.innerHTML = '<i class="fa-solid fa-bars"></i>';
      }
    });
  }

  /* 5. Modo Calmo persistente */
  var calmBtn = document.getElementById('calm-toggle');
  function applyCalm() {
    document.body.classList.toggle('modo-calmo', calmMode);
    if (calmBtn) calmBtn.setAttribute('aria-pressed', calmMode ? 'true' : 'false');
  }
  applyCalm();
  if (calmBtn) {
    calmBtn.addEventListener('click', function () {
      calmMode = !calmMode;
      try { localStorage.setItem('bhs.cs.calm', calmMode ? '1' : '0'); } catch (e) {}
      applyCalm();
      showToast(calmMode ? 'Modo calmo ativado (animações pausadas).' : 'Efeitos Doomsday × X-Men ativados!');
    });
  }

  /* 6. Canvas Doomsday × X-Men '97 (pulsos esmeralda + feixes cinéticos) */
  (function initCanvas() {
    var canvas = document.getElementById('fx-canvas');
    if (!canvas) return;
    var ctx = canvas.getContext('2d');
    var w = 0, h = 0, sparks = [], nodes = [], inView = true;

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      var rect = canvas.getBoundingClientRect();
      w = rect.width;
      h = rect.height;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function seed() {
      sparks = [];
      nodes = [];
      var palette = ['#00FF85', '#FFD60A', '#00E5FF', '#FF5E00'];
      for (var i = 0; i < 28; i++) {
        sparks.push({
          x: Math.random() * (w || 1200),
          y: Math.random() * (h || 640),
          len: 24 + Math.random() * 68,
          spd: 2.0 + Math.random() * 4.2,
          color: palette[i % palette.length],
          alpha: 0.2 + Math.random() * 0.42
        });
      }
      for (var j = 0; j < 14; j++) {
        nodes.push({
          x: Math.random() * (w || 1200),
          y: Math.random() * (h || 640),
          r: 22 + Math.random() * 44,
          phase: Math.random() * Math.PI * 2
        });
      }
    }

    function drawHex(cx, cy, r) {
      ctx.beginPath();
      for (var k = 0; k < 6; k++) {
        var a = (Math.PI / 3) * k - Math.PI / 6;
        var px = cx + r * Math.cos(a);
        var py = cy + r * Math.sin(a);
        if (k === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.stroke();
    }

    function loop(t) {
      requestAnimationFrame(loop);
      if (calmMode || document.hidden || !inView) return;
      ctx.clearRect(0, 0, w, h);

      // Hexágonos Doomsday pulsando suavemente
      for (var j = 0; j < nodes.length; j++) {
        var n = nodes[j];
        var pulse = 0.04 + 0.07 * (0.5 + 0.5 * Math.sin(t * 0.0016 + n.phase));
        ctx.strokeStyle = 'rgba(0, 255, 133, ' + pulse.toFixed(3) + ')';
        ctx.lineWidth = 1.4;
        drawHex(n.x, n.y, n.r);
      }

      // Feixes cinéticos estilo X-Men '97
      for (var i = 0; i < sparks.length; i++) {
        var s = sparks[i];
        s.x += s.spd * 1.35;
        s.y -= s.spd * 0.52;
        if (s.x > w + 90 || s.y < -90) {
          s.x = -60 + Math.random() * w * 0.65;
          s.y = h + 40 + Math.random() * 80;
        }
        ctx.save();
        ctx.globalAlpha = s.alpha;
        ctx.strokeStyle = s.color;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(s.x, s.y);
        ctx.lineTo(s.x - s.len, s.y + s.len * 0.38);
        ctx.stroke();
        ctx.restore();
      }
    }

    resize();
    seed();
    window.addEventListener('resize', resize);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) { inView = entries[0].isIntersecting; }).observe(canvas);
    }
    requestAnimationFrame(loop);
  })();

  /* 7. Parallax leve CT/TR em desktop */
  var ct = document.querySelector('.agent-ct');
  var tr = document.querySelector('.agent-tr');
  var ticking = false;
  if (ct || tr) {
    window.addEventListener('scroll', function () {
      if (calmMode || window.innerWidth < 1080 || ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var y = Math.min(window.scrollY, 640);
        if (ct) ct.style.transform = 'translate3d(' + (-y * 0.035) + 'px,' + (y * 0.09) + 'px,0)';
        if (tr) tr.style.transform = 'translate3d(' + (y * 0.035) + 'px,' + (y * 0.09) + 'px,0)';
        ticking = false;
      });
    }, { passive: true });
  }

  /* 8. Reflexo metálico no hover dos quadros (.comic-panel) */
  if (window.matchMedia('(pointer: fine)').matches) {
    document.addEventListener('mousemove', function (e) {
      if (calmMode) return;
      var card = e.target.closest('.comic-panel');
      if (!card) return;
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }, { passive: true });
  }

  /* 9. Contadores animados ([data-count]) */
  var counters = document.querySelectorAll('[data-count]');
  if (counters.length && 'IntersectionObserver' in window) {
    var cio = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        cio.unobserve(el);
        var target = parseInt(el.dataset.count, 10) || 0;
        var suffix = el.dataset.suffix || '';
        if (calmMode) { el.textContent = target + suffix; return; }
        var start = performance.now();
        var dur = 900;
        (function step(now) {
          var p = Math.min(1, (now - start) / dur);
          var ease = 1 - Math.pow(1 - p, 3);
          el.textContent = Math.round(target * ease) + suffix;
          if (p < 1) requestAnimationFrame(step);
        })(start);
      });
    }, { threshold: 0.3 });
    counters.forEach(function (c) { cio.observe(c); });
  }

  /* Promoções com prazo somem sozinhas depois da data em data-until */
  document.querySelectorAll('.promo-badge[data-until]').forEach(function (el) {
    if (Date.now() >= Date.parse(el.dataset.until)) el.remove();
  });

  /* Banners dos parceiros: alguns navegadores adiam o autoplay */
  document.querySelectorAll('.partner-media video').forEach(function (v) {
    v.muted = true;
    function play() { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    play();
    document.addEventListener('pointerdown', play, { once: true });
    document.addEventListener('visibilitychange', function () { if (!document.hidden) play(); });
  });

  /* 10. Motor universal de carrosséis ([data-carousel]) — sorteios.html */
  document.querySelectorAll('[data-carousel]').forEach(function (root) {
    var track = root.querySelector('.carousel-track');
    var slides = root.querySelectorAll('.carousel-slide');
    var dotsWrap = root.querySelector('.carousel-dots');
    var prevBtn = root.querySelector('[data-prev]');
    var nextBtn = root.querySelector('[data-next]');
    if (!track || slides.length < 2) return;

    var idx = 0;
    var timer = null;
    var per = 1;
    var step = 1;
    var pages = slides.length;
    var interval = parseInt(root.dataset.interval, 10) || 6000;

    function layout() {
      per = parseInt(getComputedStyle(root).getPropertyValue('--per'), 10) || 1;
      step = root.dataset.step === 'page' ? per : 1;
      pages = Math.max(1, Math.ceil((slides.length - per) / step) + 1);
      if (!dotsWrap) return;
      dotsWrap.innerHTML = '';
      for (var i = 0; i < pages; i++) {
        var dot = document.createElement('button');
        dot.type = 'button';
        dot.className = 'carousel-dot';
        dot.setAttribute('aria-label', 'Posição ' + (i + 1));
        dot.addEventListener('click', (function (n) { return function () { go(n); restart(); }; })(i));
        dotsWrap.appendChild(dot);
      }
    }

    function go(n) {
      idx = (n + pages) % pages;
      track.style.transform = 'translateX(' + (-Math.max(0, Math.min(idx * step, slides.length - per)) * 100 / per) + '%)';
      if (dotsWrap) {
        dotsWrap.querySelectorAll('.carousel-dot').forEach(function (d, i) {
          d.classList.toggle('active', i === idx);
        });
      }
    }

    function start() {
      if (calmMode || pages < 2) return;
      clearInterval(timer);
      timer = setInterval(function () { if (!document.hidden) go(idx + 1); }, interval);
    }

    function restart() { clearInterval(timer); start(); }

    if (prevBtn) prevBtn.addEventListener('click', function () { go(idx - 1); restart(); });
    if (nextBtn) nextBtn.addEventListener('click', function () { go(idx + 1); restart(); });
    root.addEventListener('mouseenter', function () { clearInterval(timer); });
    root.addEventListener('mouseleave', start);
    window.addEventListener('resize', function () { layout(); go(Math.min(idx, pages - 1)); });
    layout();
    go(0);
    start();
  });

  /* 11. Sala de Perigo Tática (index.html) */
  var MAP_DATA = {
    mirage: [
      { title: 'Smoke Janelão da Base TR', desc: 'Bloqueio instantâneo do AWP no meio para domínio de ligação e L.', side: 'TR' },
      { title: 'Combo Execução Bomb B (Mercado + Janela)', desc: 'Série "5 Smokes no Bomb B da Mirage" direto do @CanalDoBHS.', side: 'TR' },
      { title: 'Retake Cabecinha & Escada', desc: 'Controle de tempo no pós-plant e atraso de execução no bomb A.', side: 'CT' }
    ],
    inferno: [
      { title: 'Smoke Caixão (Coffins) & CT do Bomb B', desc: 'Isola as duas miras principais da banana para entrada coordenada.', side: 'TR' },
      { title: 'Smoke Biblioteca & Arco (Exec A)', desc: 'Fecha rotação CT pelo meio e garante domínio limpo do bomb A.', side: 'TR' },
      { title: 'Molotov Carro + Smoke Banana', desc: 'Protocolo anti-rush clássico para domínio inicial do mapa.', side: 'CT' }
    ],
    dust2: [
      { title: 'Smoke X-Box (Meio) da Base TR', desc: 'Corta a visão do AWP no meio e libera subida segura para a Varanda.', side: 'TR' },
      { title: 'Smoke Cruzamento do Fundo (Long Cross)', desc: 'Permite avançar ao Bomb A sem exposição ao pick do CT.', side: 'TR' },
      { title: 'Smoke Porta do B (Split Meio-B)', desc: 'Essencial para fechar visão do bomb ou segurar o túnel.', side: 'CT' }
    ],
    anubis: [
      { title: 'Smoke Conector & Ponte (Meio)', desc: 'Domínio de água e meio para splits rápidos nos dois bombs.', side: 'TR' },
      { title: 'Smoke Céu (Heaven) + Câmera Bomb A', desc: 'Neutraliza posições elevadas para execução limpa do esquadrão.', side: 'TR' },
      { title: 'Smoke Rua / E-Box Bomb B', desc: 'Corta o avanço TR e compra segundos preciosos para rotação CT.', side: 'CT' }
    ]
  };

  var smokeList = document.getElementById('smoke-list');
  var mapTabs = document.querySelectorAll('.map-tab');
  function renderMap(key) {
    if (!smokeList || !MAP_DATA[key]) return;
    smokeList.innerHTML = MAP_DATA[key].map(function (it) {
      return (
        '<div class="smoke-item">' +
          '<div><strong>' + it.title + '</strong><span>' + it.desc + '</span></div>' +
          '<span class="smoke-side ' + (it.side === 'TR' ? 'tr' : 'ct') + '">' + it.side + '</span>' +
        '</div>'
      );
    }).join('');
  }
  if (smokeList && mapTabs.length) {
    mapTabs.forEach(function (tab) {
      tab.addEventListener('click', function (e) {
        mapTabs.forEach(function (t) { t.classList.remove('active'); });
        tab.classList.add('active');
        renderMap(tab.dataset.map);
        spawnComicBurst(tab.textContent.trim() + '!', e.clientX, e.clientY, '#00FF85');
      });
    });
    renderMap('mirage');
  }

  /* 12. Dossiê Tático Interativo do Esquadrão ECLYPSE (eclypse.html) */
  var DOSSIER = {
    bhs: {
      name: 'BHS', role: 'IGL / RIFLER · LÍDER TÁTICO',
      bio: 'Comandante de chamadas da ECLYPSE. Combina leitura de economia, utilitários precisos da série Da Teoria à Prática e frieza em clutches.',
      weapon: 'AK-47 / M4A1-S', stats: { Mira: 87, 'Tática': 95, Clutch: 89, 'Utilitário': 92 }
    },
    ebola: {
      name: 'E-BOLA', role: 'AWPER · SNIPER PRINCIPAL',
      bio: 'Especialista em aberturas de mapa e controle de pixel longo. Responsável por punir avanços e travar bombas inteiras com a AWP.',
      weapon: 'AWP / Desert Eagle', stats: { Mira: 89, 'Tática': 85, Clutch: 87, 'Utilitário': 85 }
    },
    jldourado: {
      name: 'JLDourado', role: 'ENTRY FRAGGER · PONTA DE LANÇA',
      bio: 'Primeiro a entrar no bombsite abrindo espaço sob fogo cruzado. Agressividade calculada para quebrar a defesa inimiga.',
      weapon: 'AK-47 / MAC-10', stats: { Mira: 89, 'Tática': 84, Clutch: 86, 'Utilitário': 86 }
    },
    snowy: {
      name: 'Snowy', role: 'RIFLER · ESTRELA DO TIME',
      bio: 'Principal poder de fogo e maior destaque técnico da ECLYPSE. Domina duelos de alto impacto, trades rápidos e clutches decisivos.',
      weapon: 'M4A4 / AK-47', stats: { Mira: 96, 'Tática': 92, Clutch: 95, 'Utilitário': 92 }
    },
    bills: {
      name: 'Bills', role: 'SUPPORT · UTILITÁRIO & RISING',
      bio: 'Suporte dedicado em flashes de entrada, cobertura de bomb e consistência tática junto à line-up.',
      weapon: 'M4A1-S / MP9', stats: { Mira: 85, 'Tática': 86, Clutch: 85, 'Utilitário': 89 }
    }
  };

  var dossierBox = document.getElementById('eclypse-dossier');
  var playerCards = document.querySelectorAll('[data-player]');
  function renderDossier(id) {
    if (!dossierBox || !DOSSIER[id]) return;
    var p = DOSSIER[id];
    var bars = Object.keys(p.stats).map(function (k) {
      return (
        '<div class="attr-row">' +
          '<span>' + k + '</span>' +
          '<div class="power-bar"><i style="width:' + p.stats[k] + '%"></i></div>' +
          '<span>' + p.stats[k] + '</span>' +
        '</div>'
      );
    }).join('');
    dossierBox.innerHTML =
      '<div>' +
        '<div class="dossier-sub">DOSSIÊ DOOMSDAY HUD · ' + p.role + '</div>' +
        '<div class="dossier-title">' + p.name + '</div>' +
        '<p style="color:var(--muted);margin:8px 0 12px">' + p.bio + '</p>' +
        '<span class="stat-pill"><i class="fa-solid fa-crosshairs"></i> ARMA ASSINATURA: <b>' + p.weapon + '</b></span>' +
      '</div>' +
      '<div class="dossier-bars">' + bars + '</div>';
  }
  if (dossierBox && playerCards.length) {
    playerCards.forEach(function (card) {
      card.addEventListener('click', function (e) {
        playerCards.forEach(function (c) { c.classList.remove('selected'); });
        card.classList.add('selected');
        renderDossier(card.dataset.player);
        spawnComicBurst(card.dataset.player.toUpperCase() + '!', e.clientX, e.clientY, '#FFD60A');
      });
    });
    renderDossier('bhs');
  }

  /* 13. Central de Mídia em Abas com lazy-load (index.html) */
  var mediaTabs = document.querySelectorAll('.media-tab');
  var mediaPanes = document.querySelectorAll('.media-pane');
  function hydratePane(pane) {
    pane.querySelectorAll('iframe[data-src]').forEach(function (f) {
      f.src = f.dataset.src;
      f.removeAttribute('data-src');
    });
  }
  if (mediaTabs.length) {
    mediaTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.dataset.pane;
        mediaTabs.forEach(function (t) {
          t.classList.toggle('active', t === tab);
          t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
        });
        mediaPanes.forEach(function (p) {
          var active = p.id === target;
          p.classList.toggle('active', active);
          if (active) hydratePane(p);
        });
      });
    });
    var firstPane = document.querySelector('.media-pane.active');
    if (firstPane) hydratePane(firstPane);
  }

  /* 14. Scroll reveal */
  var reveals = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !calmMode) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('in');
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* 15. Cards interativos dos Heróis em Pixel Art */
  document.addEventListener('click', function (e) {
    var card = e.target.closest('[data-hero-burst]');
    if (!card) return;
    spawnComicBurst(card.dataset.heroBurst, e.clientX, e.clientY, card.dataset.heroColor || '#00FF85');
    if (card.dataset.heroQuote) showToast(card.dataset.heroQuote);
  });

  /* 16. Página 404 — Diagnóstico de rota + Mini-game C4 (7355608) */
  var pathEl = document.getElementById('path404');
  if (pathEl) {
    var rawPath = decodeURIComponent(location.pathname || '/cs/404.html');
    pathEl.textContent = rawPath.length > 52 ? rawPath.slice(0, 49) + '…' : rawPath;
    var sugEl = document.getElementById('sug404');
    if (sugEl) {
      var low = rawPath.toLowerCase();
      var sugHref = 'index.html';
      var sugName = 'Hub Principal (index.html)';
      if (low.indexOf('sort') !== -1 || low.indexOf('skin') !== -1 || low.indexOf('gleam') !== -1) {
        sugHref = 'sorteios.html'; sugName = 'Central de Sorteios (sorteios.html)';
      } else if (low.indexOf('eclyp') !== -1 || low.indexOf('time') !== -1 || low.indexOf('snowy') !== -1) {
        sugHref = 'eclypse.html'; sugName = 'Esquadrão ECLYPSE (eclypse.html)';
      }
      sugEl.href = sugHref;
      sugEl.textContent = sugName;
    }
  }

  var c4Panel = document.getElementById('c4-panel');
  if (c4Panel) {
    var CODE = '7355608';
    var typed = '';
    var defused = false;
    var screen = document.getElementById('c4-screen');
    var statusEl = document.getElementById('c4-status');

    function renderC4() {
      if (!screen) return;
      if (defused) {
        screen.textContent = 'DEFUSED!';
        return;
      }
      var masked = (typed + '_______').slice(0, 7);
      screen.textContent = masked;
    }

    function triggerDefuse(ev) {
      defused = true;
      typed = CODE;
      c4Panel.classList.add('defused');
      renderC4();
      if (statusEl) statusEl.textContent = 'BOMBA DESARMADA! MVP DO ROUND — Escolha seu destino ao lado.';
      spawnComicBurst('DEFUSED! MVP!', ev && ev.clientX, ev && ev.clientY, '#00FF85');
      showToast('C4 desarmada com sucesso! Código 7355608 validado.');
    }

    c4Panel.addEventListener('click', function (e) {
      var key = e.target.closest('[data-c4-key]');
      if (!key || defused) return;
      var v = key.dataset.c4Key;
      if (v === 'CLR') {
        typed = '';
        renderC4();
        return;
      }
      if (v === 'AUTO') {
        triggerDefuse(e);
        return;
      }
      if (typed.length < 7) typed += v;
      renderC4();
      if (typed === CODE) {
        triggerDefuse(e);
      } else if (typed.length === 7) {
        spawnComicBurst('ERRO!', e.clientX, e.clientY, '#E62429');
        if (statusEl) statusEl.textContent = 'Código incorreto! Dica clássica de CS2: 7355608.';
        setTimeout(function () { typed = ''; renderC4(); }, 700);
      }
    });
    renderC4();
  }
})();
