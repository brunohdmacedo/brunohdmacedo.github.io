/* Poderes do quadro de heróis: cada clique desenha o efeito num canvas sobre a arte. */
(function () {
  'use strict';

  var stage = document.querySelector('.squad-stage');
  if (!stage) return;
  var canvas = stage.querySelector('.squad-fx');
  var ctx = canvas.getContext('2d');
  var W = 1720, H = 756; // coordenadas da arte
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var active = [];
  var running = false;

  function rand(a, b) { return a + Math.random() * (b - a); }

  function jagged(x0, y0, x1, y1, spread) {
    var points = [[x0, y0], [x1, y1]];
    for (var depth = 0; depth < 5; depth++) {
      var next = [points[0]];
      for (var i = 1; i < points.length; i++) {
        var a = points[i - 1], b = points[i];
        next.push([(a[0] + b[0]) / 2 + rand(-spread, spread), (a[1] + b[1]) / 2 + rand(-spread, spread)], b);
      }
      points = next;
      spread *= 0.55;
    }
    return points;
  }

  function path(points) {
    ctx.beginPath();
    ctx.moveTo(points[0][0], points[0][1]);
    for (var i = 1; i < points.length; i++) ctx.lineTo(points[i][0], points[i][1]);
  }

  /* traço luminoso: halo colorido e núcleo claro */
  function glow(points, color, width, core) {
    path(points);
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.shadowColor = color;
    ctx.shadowBlur = 28;
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.stroke();
    ctx.shadowBlur = 8;
    ctx.strokeStyle = core || '#fff';
    ctx.lineWidth = width * 0.4;
    ctx.stroke();
    ctx.shadowBlur = 0;
  }

  function orb(x, y, radius, color) {
    var g = ctx.createRadialGradient(x, y, 0, x, y, radius);
    g.addColorStop(0, '#fff');
    g.addColorStop(0.25, color);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.fillRect(x - radius, y - radius, radius * 2, radius * 2);
  }

  var POWERS = {
    /* Wolverine: três garras cortando o quadro, duas vezes */
    claws: function (t) {
      [[0, 60, 150, 380, 640], [0.42, 380, 170, 40, 610]].forEach(function (cut) {
        var k = Math.min(1, (t - cut[0]) / 0.18);
        if (k <= 0) return;
        ctx.globalAlpha = Math.max(0, 1 - (t - cut[0] - 0.25) / 0.33);
        for (var n = -1; n <= 1; n++) {
          var points = [];
          for (var i = 0; i <= 20; i++) {
            var u = (i / 20) * k;
            points.push([cut[1] + (cut[3] - cut[1]) * u + n * 46 + Math.sin(u * Math.PI) * 40,
              cut[2] + (cut[4] - cut[2]) * u - Math.sin(u * Math.PI) * 60]);
          }
          glow(points, '#7fe3ff', 16);
          var tip = points[points.length - 1];
          if (k < 1) orb(tip[0], tip[1], 42, '#ffd60a');
        }
        ctx.globalAlpha = 1;
      });
    },

    /* Ciclope: rajada óptica saindo do visor e varrendo o quadro */
    optic: function (t) {
      var x = 468, y = 315;
      var angle = -0.95 + Math.min(1, t / 0.85) * 1.05;
      var reach = 1500 * Math.min(1, t / 0.12);
      var width = (46 + rand(-7, 7)) * (t > 0.85 ? (1 - t) / 0.15 : 1);
      if (width <= 0) return;
      var end = [x + Math.cos(angle) * reach, y + Math.sin(angle) * reach];
      glow([[x, y], end], '#ff1f3d', width, '#fff2f4');
      orb(x, y, width * 1.6, '#ff1f3d');
      for (var i = 0; i < 3; i++) {
        var u = rand(0.05, 0.6), bx = x + (end[0] - x) * u, by = y + (end[1] - y) * u;
        glow(jagged(bx, by, bx + rand(-70, 70), by + rand(-70, 70), 20), '#ff1f3d', 4);
      }
    },

    /* Dr. Destino: energia verde das mãos */
    arcane: function (t) {
      var x = 735, y = 400;
      var power = Math.sin(Math.PI * Math.min(1, t));
      orb(x, y, 190 * power, 'rgba(0,255,110,0.9)');
      for (var i = 0; i < 9; i++) {
        var angle = rand(0, Math.PI * 2), len = rand(130, 420) * power;
        glow(jagged(x, y, x + Math.cos(angle) * len, y + Math.sin(angle) * len, 55), '#1dff7a', rand(4, 11), '#eafff2');
      }
    },

    /* Magneto: ondas magnéticas e metal em órbita */
    magnet: function (t) {
      var x = 1188, y = 350, fade = Math.sin(Math.PI * Math.min(1, t));
      ctx.globalAlpha = fade;
      for (var i = 0; i < 4; i++) {
        var k = (t * 2.2 + i / 4) % 1;
        ctx.beginPath();
        ctx.ellipse(x, y, 40 + k * 330, 25 + k * 250, 0, 0, Math.PI * 2);
        ctx.shadowColor = '#c04bff';
        ctx.shadowBlur = 26;
        ctx.strokeStyle = 'rgba(214,140,255,' + (1 - k) + ')';
        ctx.lineWidth = 11 * (1 - k) + 2;
        ctx.stroke();
      }
      ctx.shadowBlur = 0;
      for (var n = 0; n < 7; n++) {
        var a = t * 9 + (n / 7) * Math.PI * 2;
        var px = x + Math.cos(a) * 190, py = y + Math.sin(a) * 95;
        ctx.save();
        ctx.translate(px, py);
        ctx.rotate(a * 1.7);
        var g = ctx.createLinearGradient(0, -13, 0, 13);
        g.addColorStop(0, '#f4f6fa');
        g.addColorStop(1, '#5a6172');
        ctx.fillStyle = g;
        ctx.fillRect(-27, -13, 54, 26);
        ctx.restore();
        if (n % 2) glow(jagged(x, y - 40, px, py, 30), '#b23bff', 3);
      }
      ctx.globalAlpha = 1;
    },

    /* Tempestade: chuva e raios caindo do céu */
    storm: function (t) {
      var fade = t > 0.8 ? (1 - t) / 0.2 : 1;
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(1400, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H); ctx.lineTo(1330, H);
      ctx.clip();
      ctx.strokeStyle = 'rgba(190,220,255,' + 0.75 * fade + ')';
      ctx.lineWidth = 3;
      for (var i = 0; i < 130; i++) {
        var rx = rand(1330, W + 60), ry = rand(-40, H);
        ctx.beginPath();
        ctx.moveTo(rx, ry);
        ctx.lineTo(rx - 16, ry + 44);
        ctx.stroke();
      }
      ctx.restore();
      var strike = (t * 5) % 1;
      if (strike > 0.65) return;
      if (strike < 0.12) {
        ctx.fillStyle = 'rgba(200,230,255,' + 0.3 * fade + ')';
        ctx.fillRect(0, 0, W, H);
      }
      ctx.globalAlpha = fade;
      [1420, 1545, 1670].forEach(function (from, index) {
        glow(jagged(from, -10, 1545 + (index - 1) * 110, 420, 60), '#38a8ff', index === 1 ? 16 : 9);
      });
      orb(1545, 420, 120, 'rgba(90,190,255,0.85)');
      ctx.globalAlpha = 1;
    }
  };

  function resize() {
    var ratio = window.devicePixelRatio || 1;
    var width = Math.round(stage.clientWidth * ratio);
    if (canvas.width !== width) {
      canvas.width = width;
      canvas.height = Math.round(width * H / W);
    }
    ctx.setTransform(canvas.width / W, 0, 0, canvas.height / H, 0, 0);
  }

  function frame(now) {
    resize();
    ctx.clearRect(0, 0, W, H);
    active = active.filter(function (fx) { return now - fx.start < fx.length; });
    ctx.globalCompositeOperation = 'source-over';
    active.forEach(function (fx) {
      // com "reduzir movimento", mostra um único instante parado
      POWERS[fx.name](reduce ? 0.45 : (now - fx.start) / fx.length);
    });
    if (active.length && !reduce) {
      requestAnimationFrame(frame);
    } else if (active.length) {
      setTimeout(function () { ctx.clearRect(0, 0, W, H); active = []; running = false; }, 700);
    } else {
      running = false;
    }
  }

  function fire(name) {
    if (!POWERS[name]) return;
    var now = performance.now();
    active = active.filter(function (fx) { return fx.name !== name; });
    active.push({ name: name, start: now, length: 1800 });
    if (!running) {
      running = true;
      requestAnimationFrame(frame);
    }
  }

  document.addEventListener('click', function (e) {
    var trigger = e.target.closest('[data-power]');
    if (trigger) fire(trigger.dataset.power);
  });
})();
