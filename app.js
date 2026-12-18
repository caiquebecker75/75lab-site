/* 75 LAB · comportamento do site. O conteúdo inteiro já vem no HTML: nada aqui é necessário para ler a página. */
(function () {
  'use strict';
  var d = document;
  function ev(nome, dados) { if (window.gtag) { window.gtag('event', nome, dados || {}); } }

  // medição: cliques de contato
  d.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a') : null;
    if (!a) { return; }
    var h = a.getAttribute('href') || '';
    if (h.indexOf('wa.me/') > -1) { ev('ads_conversion_Contact_Us_1'); ev('whatsapp_click', { pagina: location.pathname }); }
    if (h.indexOf('mailto:') === 0) { ev('ads_conversion_Contact_Us_1'); }
    if (a.closest('.menu-m')) { a.closest('.menu-m').removeAttribute('open'); }
  });

  // formulário de briefing: vai para o WhatsApp ou para o e-mail, já preenchido
  d.querySelectorAll('form[data-form="briefing"]').forEach(function (f) {
    var via = 'whatsapp';
    f.querySelectorAll('button[data-via]').forEach(function (b) { b.addEventListener('click', function () { via = b.getAttribute('data-via'); }); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var v = function (n) { var c = f.elements[n]; return c ? String(c.value || '').trim() : ''; };
      var linhas = ['Briefing pelo site 75 LAB', 'Nome: ' + v('nome'), 'Empresa: ' + v('empresa'), 'E-mail: ' + v('email'), 'Assunto: ' + v('tema'), '', v('mensagem')];
      ev('ads_conversion_Contact_Us_1'); ev('briefing_enviado', { via: via, origem: f.getAttribute('data-origem') });
      if (via === 'email') {
        location.href = 'mailto:contato@75lab.com.br?subject=' + encodeURIComponent('[Briefing 75 LAB] ' + (v('empresa') || v('nome'))) + '&body=' + encodeURIComponent(linhas.join('\n'));
      } else {
        window.open('https://wa.me/5511986765634?text=' + encodeURIComponent(linhas.join('\n')), '_blank', 'noopener');
      }
    });
  });

  // filtro do acervo de cases
  var filtros = d.querySelectorAll('.filtros button[data-filtro]');
  filtros.forEach(function (b) {
    b.addEventListener('click', function () {
      var k = b.getAttribute('data-filtro');
      filtros.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      d.querySelectorAll('.acase').forEach(function (c) { c.hidden = !(k === 'all' || c.getAttribute('data-cat') === k); });
    });
  });

  // modelo 3D: o visualizador só é baixado quando a peça chega perto da tela
  var mvs = d.querySelectorAll('[data-mv]');
  if (mvs.length) {
    var carregado = false;
    var carregar = function () {
      if (carregado) { return; } carregado = true;
      var s = d.createElement('script'); s.type = 'module'; s.src = '/vendor/model-viewer.min.js'; d.head.appendChild(s);
    };
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { carregar(); io.disconnect(); } }); }, { rootMargin: '300px' });
      mvs.forEach(function (m) { io.observe(m); });
    } else { carregar(); }
    d.querySelectorAll('[data-ar]').forEach(function (b) {
      b.addEventListener('click', function () {
        var m = d.querySelector(b.getAttribute('data-ar'));
        ev('ar_abrir', { pagina: location.pathname });
        if (m && m.canActivateAR) { m.activateAR(); } else { location.href = b.getAttribute('data-url'); }
      });
    });
  }

  // movimento
  var semMov = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var temIO = 'IntersectionObserver' in window;

  // números que contam: o valor final já está no HTML; a contagem só roda depois da primeira interação de quem visita
  var contaveis = d.querySelectorAll('.trio b,.prova-nums b,.knums b,.ficha b,.cupom dd,.barras3 b');
  function contar(el) {
    var no = null, i;
    for (i = 0; i < el.childNodes.length; i++) { if (el.childNodes[i].nodeType === 3 && /\d/.test(el.childNodes[i].nodeValue)) { no = el.childNodes[i]; break; } }
    if (!no) { return; }
    var txt = no.nodeValue, ms = txt.match(/\d[\d.,]*\d|\d/g);
    if (!ms || ms.length !== 1 || txt.indexOf('/') > -1) { return; }
    var tok = ms[0], ini = txt.indexOf(tok), antes = txt.slice(0, ini), depois = txt.slice(ini + tok.length);
    var mil = '', dec = '', casas = 0, alvo;
    if (/^\d{1,3}([.,]\d{3})+$/.test(tok)) { mil = tok.charAt(tok.search(/[.,]/)); alvo = parseInt(tok.replace(/[.,]/g, ''), 10); }
    else if (/^\d+[.,]\d{1,2}$/.test(tok)) { dec = tok.charAt(tok.search(/[.,]/)); casas = tok.length - tok.search(/[.,]/) - 1; alvo = parseFloat(tok.replace(',', '.')); }
    else if (/^\d+$/.test(tok)) { alvo = parseInt(tok, 10); if (tok.length === 4 && alvo > 1900 && alvo < 2100) { return; } }
    else { return; }
    if (!alvo) { return; }
    var fmt = function (v) {
      var t = v.toFixed(casas), p = t.split('.'), int = p[0];
      if (mil) { int = int.replace(/\B(?=(\d{3})+(?!\d))/g, mil); }
      return int + (casas ? dec + p[1] : '');
    };
    el.style.minWidth = el.offsetWidth + 'px';
    var t0 = null, dur = 1300;
    var passo = function (t) {
      if (t0 === null) { t0 = t; }
      var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      if (k < 1) { no.nodeValue = antes + fmt(alvo * e) + depois; requestAnimationFrame(passo); }
      else { no.nodeValue = txt; el.style.minWidth = ''; }
    };
    requestAnimationFrame(passo);
  }
  if (contaveis.length && temIO && !semMov && window.requestAnimationFrame) {
    var armado = false;
    var armar = function () {
      if (armado) { return; } armado = true;
      var ioN = new IntersectionObserver(function (es) {
        es.forEach(function (x) { if (x.isIntersecting) { ioN.unobserve(x.target); contar(x.target); } });
      }, { threshold: 0.6 });
      contaveis.forEach(function (c) { ioN.observe(c); });
    };
    ['scroll', 'pointermove', 'touchstart', 'keydown'].forEach(function (n) { addEventListener(n, armar, { once: true, passive: true }); });
  }

  // navegador sem animação por rolagem: as peças sobem uma vez quando aparecem
  var rola = window.CSS && CSS.supports && CSS.supports('animation-timeline: view()');
  if (!rola && temIO && !semMov) {
    var pecas = d.querySelectorAll('.sec-cab>*,.etq,.lcard,.plano,.socio,.recorte,.acase,.dcase,.gcard,.versus>div,.faq details,.ficha,.galeria figure,.telas figure,.passos4 li,.tese>div,.prova-nums>div,.cupom,.form,.aspas blockquote,.kres li,.knums div,.kato-txt>p,.kpar figure,.grade-2>*,.duplo article>*,.chamada .wrap>*');
    var ioP = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('visto'); ioP.unobserve(x.target); } });
    }, { rootMargin: '0px 0px -6% 0px' });
    pecas.forEach(function (p) { p.classList.add('an'); ioP.observe(p); });
    d.documentElement.classList.add('io');
  }

  // trilho de cases: arrastar com o mouse
  d.querySelectorAll('.pelicula').forEach(function (p) {
    var x0 = 0, s0 = 0, on = false;
    p.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') { return; } on = true; x0 = e.clientX; s0 = p.scrollLeft; });
    addEventListener('pointerup', function () { on = false; });
    p.addEventListener('pointermove', function (e) { if (on) { p.scrollLeft = s0 - (e.clientX - x0); } });
    p.addEventListener('dragstart', function (e) { e.preventDefault(); });
  });
})();
