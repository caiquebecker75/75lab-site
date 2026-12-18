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
  var contaveis = d.querySelectorAll('.trio b,.prova-nums b,.knums b,.kbig-i b,.kgal-cab p b,.ficha b,.cupom dd,.barras3 b');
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

/* ---------- abertura em mural e vídeos de projeto ---------- */
(function () {
  var d = document, w = window;
  var calmo = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var economia = navigator.connection && navigator.connection.saveData;
  var lacos = [].slice.call(d.querySelectorAll('.abre-q video[data-src]'));
  if (lacos.length && !calmo && !economia) {
    var estreito = w.matchMedia('(max-width: 900px)').matches;
    (estreito ? lacos.slice(0, 1) : lacos).forEach(function (v) {
      v.muted = true; v.src = v.getAttribute('data-src');
      var p = v.play(); if (p && p.catch) { p.catch(function () {}); }
    });
    var topo = d.querySelector('.abre-topo');
    if (topo && 'IntersectionObserver' in w) {
      new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          lacos.forEach(function (v) {
            if (!v.src) { return; }
            if (e.isIntersecting) { var p = v.play(); if (p && p.catch) { p.catch(function () {}); } } else { v.pause(); }
          });
        });
      }).observe(topo);
    }
  }
  /* mural: o quadro que sai da tela volta com o próximo trabalho do acervo, sem repetir */
  var mural = d.querySelector('.abre-mural[data-acervo]');
  if (mural && !calmo && !economia && 'IntersectionObserver' in w) {
    var total = +mural.getAttribute('data-acervo'), prox = +mural.getAttribute('data-de');
    var caixa = d.querySelector('.abre-topo'), emUso = {};
    var nome = function (n) { return '/img/abre/a/' + ('00' + n).slice(-3) + '.webp'; };
    var fora = function (el) {
      var r = el.getBoundingClientRect(), c = caixa.getBoundingClientRect();
      return r.bottom < c.top - 20 || r.top > c.bottom + 20 || r.right < c.left || r.left > c.right;
    };
    [].forEach.call(mural.querySelectorAll('img'), function (i) { emUso[i.getAttribute('src')] = 1; });
    var troca = function (img) {
      var trilho = img.closest('.abre-trilho'), qs = trilho.children, k = [].indexOf.call(qs, img.parentNode);
      var par = qs[k + (+trilho.getAttribute('data-n'))];
      par = par && par.querySelector('img');
      if (!par || img._indo || !fora(img.parentNode) || !fora(par.parentNode)) { return; }
      var url, voltas = 0;
      do { url = nome(prox); prox = prox % total + 1; voltas++; } while (emUso[url] && voltas <= total);
      if (emUso[url]) { return; }
      img._indo = 1;
      var pre = new Image();
      pre.onload = function () {
        img._indo = 0;
        if (!fora(img.parentNode) || !fora(par.parentNode)) { return; }
        delete emUso[img.getAttribute('src')];
        emUso[url] = 1; img.src = url; par.src = url;
      };
      pre.onerror = function () { img._indo = 0; };
      pre.src = url;
    };
    var vigia = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target._viu = 1; } else if (e.target._viu) { e.target._viu = 0; troca(e.target); }
      });
    }, { root: caixa });
    [].forEach.call(mural.querySelectorAll('img[data-troca]'), function (i) { vigia.observe(i); });
  }
  /* Códice: troca o formato no palco 3D */
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('button[data-fmt]') : null;
    if (!b) { return; }
    var fila = b.closest('.fmt-fila'), mv = d.querySelector('#mv-codice'), k = b.getAttribute('data-fmt');
    [].forEach.call(fila.querySelectorAll('.fmt'), function (o) { o.classList.toggle('on', o === b); o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
    if (mv) {
      mv.setAttribute('poster', '/img/3d/codice/' + k + '.webp');
      mv.setAttribute('src', '/img/3d/codice/' + k + '.glb');
      mv.setAttribute('ios-src', fila.getAttribute('data-ar-base') + k + '.usdz');
      mv.setAttribute('alt', 'Display Códice em 3D: ' + b.getAttribute('data-nome'));
      var p = mv.querySelector('img[slot="poster"]'); if (p) { p.src = '/img/3d/codice/' + k + '.webp'; }
      var palco = mv.closest('.k3d-palco'); if (palco && palco.getBoundingClientRect().top < 0) { palco.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    }
    var n = d.querySelector('#fmt-nome'); if (n) { n.textContent = b.getAttribute('data-nome'); }
  });
  d.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-video]') : null;
    if (!a || a.classList.contains('toca')) { return; }
    ev.preventDefault();
    [].forEach.call(d.querySelectorAll('.vid-q.toca video'), function (o) { o.pause(); });
    var img = a.querySelector('img');
    var v = d.createElement('video');
    v.controls = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto';
    if (img) { v.poster = img.currentSrc || img.src; }
    v.src = a.getAttribute('href');
    a.classList.add('toca'); a.removeAttribute('href');
    if (img) { a.replaceChild(v, img); } else { a.appendChild(v); }
    var p = v.play(); if (p && p.catch) { p.catch(function () {}); }
  });
})();

/* ---------- case: imagens em tela cheia com zoom ---------- */
(function () {
  var d = document, itens = [].slice.call(d.querySelectorAll('a[data-zoom]'));
  if (!itens.length) { return; }
  var unicos = [], vistos = {};
  itens.forEach(function (a) { var h = a.getAttribute('href'); if (!vistos[h]) { vistos[h] = 1; unicos.push({ h: h, l: a.getAttribute('data-leg') || '', alt: (a.querySelector('img') || {}).alt || '' }); } });
  var luz = d.createElement('div'); luz.className = 'luz'; luz.setAttribute('role', 'dialog'); luz.setAttribute('aria-modal', 'true'); luz.setAttribute('aria-label', 'Imagem ampliada');
  luz.innerHTML = '<button class="luz-x" type="button" aria-label="Fechar">×</button><div class="luz-palco"><img alt=""></div><div class="luz-pe"><button type="button" class="luz-a" aria-label="Imagem anterior">←</button><p></p><small></small><button type="button" class="luz-p" aria-label="Próxima imagem">→</button></div>';
  d.body.appendChild(luz);
  var palco = luz.querySelector('.luz-palco'), img = palco.querySelector('img'), leg = luz.querySelector('p'), cont = luz.querySelector('small'), i = 0, foco = null;
  function mostra(n) {
    i = (n + unicos.length) % unicos.length; palco.classList.remove('perto');
    img.src = unicos[i].h; img.alt = unicos[i].alt; leg.textContent = unicos[i].l; cont.textContent = (i + 1) + ' / ' + unicos.length;
  }
  function abre(h) {
    foco = d.activeElement; var n = 0; unicos.forEach(function (u, k) { if (u.h === h) { n = k; } });
    luz.classList.add('on'); d.documentElement.classList.add('luz-aberta'); mostra(n); luz.querySelector('.luz-x').focus();
  }
  function fecha() { luz.classList.remove('on'); d.documentElement.classList.remove('luz-aberta'); img.removeAttribute('src'); if (foco && foco.focus) { foco.focus(); } }
  function mira(ev) {
    var r = img.getBoundingClientRect(), p = ev.touches ? ev.touches[0] : ev;
    if (!r.width) { return; }
    palco.style.setProperty('--ox', Math.max(0, Math.min(100, (p.clientX - r.left) / r.width * 100)) + '%');
    palco.style.setProperty('--oy', Math.max(0, Math.min(100, (p.clientY - r.top) / r.height * 100)) + '%');
  }
  d.addEventListener('click', function (ev) {
    var a = ev.target.closest ? ev.target.closest('a[data-zoom]') : null;
    if (a) { ev.preventDefault(); abre(a.getAttribute('href')); }
  });
  palco.addEventListener('click', function (ev) { if (!palco.classList.contains('perto')) { mira(ev); } palco.classList.toggle('perto'); });
  palco.addEventListener('mousemove', function (ev) { if (palco.classList.contains('perto')) { mira(ev); } });
  palco.addEventListener('touchmove', function (ev) { if (palco.classList.contains('perto')) { mira(ev); ev.preventDefault(); } }, { passive: false });
  luz.querySelector('.luz-x').addEventListener('click', fecha);
  luz.querySelector('.luz-a').addEventListener('click', function () { mostra(i - 1); });
  luz.querySelector('.luz-p').addEventListener('click', function () { mostra(i + 1); });
  d.addEventListener('keydown', function (ev) {
    if (!luz.classList.contains('on')) { return; }
    if (ev.key === 'Escape') { fecha(); } else if (ev.key === 'ArrowLeft') { mostra(i - 1); } else if (ev.key === 'ArrowRight') { mostra(i + 1); }
  });
})();
