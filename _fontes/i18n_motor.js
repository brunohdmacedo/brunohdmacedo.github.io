/* i18n.js — tradução do portfólio (pt → en, es) gerada por tools/montar_site.py a partir de _fontes/i18n.tsv.
   O texto original em português fica no HTML; aqui os nós de texto e atributos são trocados pelo dicionário. */
(function () {
  'use strict';
  var DIC = __DICIONARIO__;
  var ATR = ['aria-label', 'title', 'placeholder', 'alt'];
  var raiz = document.documentElement;
  var I = window.I18N = {
    idioma: (function () {
      var l = raiz.dataset.idioma;
      if (!l) { var n = (navigator.language || 'pt').slice(0, 2).toLowerCase(); l = n === 'en' || n === 'es' ? n : 'pt'; }
      return l;
    })(),
    t: function (s) {
      if (I.idioma === 'pt' || !s) return s;
      var k = s.trim(), e = DIC[k];
      if (e && e[I.idioma] !== undefined) {
        var r = e[I.idioma];
        // texto que vinha logo após um <i>/<b> e começava com pontuação pode virar palavra na tradução: devolve o espaço
        if (/^[.,;:)\]]/.test(k) && /^[A-Za-zÀ-ÿ0-9]/.test(r)) r = ' ' + r;
        return s.replace(k, function () { return r; });
      }
      return s;
    },
    aplicar: function (no) {
      if (!no) return;
      var w = document.createTreeWalker(no, NodeFilter.SHOW_TEXT, {
        acceptNode: function (n) {
          var p = n.parentNode; if (!p || /^(SCRIPT|STYLE|CODE|PRE)$/.test(p.nodeName) || p.closest('[translate="no"], .eq')) return NodeFilter.FILTER_REJECT;
          return n.nodeValue.trim() || n.__pt ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
        }
      });
      var n; while ((n = w.nextNode())) { if (n.__pt === undefined) n.__pt = n.nodeValue; n.nodeValue = I.t(n.__pt); }
      var els = no.querySelectorAll ? no.querySelectorAll('[' + ATR.join('],[') + ']') : [];
      Array.prototype.forEach.call(els, function (el) {
        ATR.forEach(function (a) {
          if (!el.hasAttribute(a)) return;
          el.__ptAttr = el.__ptAttr || {};
          if (el.__ptAttr[a] === undefined) el.__ptAttr[a] = el.getAttribute(a);
          el.setAttribute(a, I.t(el.__ptAttr[a]));
        });
      });
      if (no === document.body || no === document.documentElement) {
        if (document.__tituloPt === undefined || document.__tituloOrig !== document.title) { document.__tituloPt = document.title; }
        document.title = I.t(document.__tituloPt); document.__tituloOrig = document.title;
        raiz.lang = I.idioma === 'pt' ? 'pt-BR' : I.idioma;
      }
    },
    definir: function (l) {
      I.idioma = l; raiz.dataset.idioma = l;
      try { localStorage.setItem('idioma', l); } catch (e) {}
      I.aplicar(document.body);
    }
  };
})();
