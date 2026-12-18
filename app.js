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

  // filtro do acervo de cases, em blocos
  var filtros = d.querySelectorAll('.filtros button[data-filtro]'), acervo = [].slice.call(d.querySelectorAll('.acase'));
  if (filtros.length && acervo.length) {
    var botaoAcervo = d.querySelector('.mais-acervo'), passo = innerWidth < 700 ? 12 : 24, ate = passo, qual = 'all';
    var pintaAcervo = function () {
      var n = 0;
      acervo.forEach(function (c) {
        var ok = qual === 'all' || c.getAttribute('data-cat') === qual;
        if (ok) n++;
        c.hidden = !ok || n > ate;
      });
      if (botaoAcervo) botaoAcervo.hidden = n <= ate;
    };
    filtros.forEach(function (b) {
      b.addEventListener('click', function () {
        qual = b.getAttribute('data-filtro'); ate = passo;
        filtros.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        pintaAcervo();
      });
    });
    if (botaoAcervo) botaoAcervo.querySelector('button').addEventListener('click', function () { ate += passo; pintaAcervo(); });
    pintaAcervo();
  }

  // cases completos: filtro por tipo, busca por marca e lista em blocos
  var achar = d.querySelector('[data-achar]');
  if (achar) {
    var lista = [].slice.call(d.querySelectorAll('#lista-cases .dcase')), grade = d.getElementById('lista-cases');
    var campo = achar.querySelector('input'), chips = [].slice.call(achar.querySelectorAll('button')), conta = achar.querySelector('.achar-n');
    var mais = d.querySelector('.mais-cases'), BLOCO = innerWidth < 700 ? 12 : 25, ver = BLOCO, tipo = '';
    var liso = function (s) { return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').trim(); };
    var pinta = function () {
      var termos = liso(campo.value).split(/\s+/).filter(Boolean), n = 0;
      var filtrando = !!(tipo || termos.length);
      lista.forEach(function (c) {
        var q = c.getAttribute('data-q');
        var ok = (!tipo || c.getAttribute('data-tipo') === tipo) && termos.every(function (x) { return q.indexOf(x) > -1; });
        if (ok) n++;
        c.hidden = !ok || (n > ver);
      });
      grade.classList.toggle('filtrada', filtrando);
      mais.hidden = n <= ver;
      conta.textContent = !n ? 'Nenhum case com esse nome. Tente a marca, o tipo de peça ou fale com a gente no WhatsApp.' : filtrando ? n + (n === 1 ? ' case encontrado' : ' cases encontrados') : 'Mostrando ' + Math.min(ver, n) + ' de ' + n + ' cases';
    };
    chips.forEach(function (b) {
      b.addEventListener('click', function () {
        tipo = b.getAttribute('data-tipo'); ver = BLOCO;
        chips.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        pinta();
      });
    });
    campo.addEventListener('input', function () { ver = BLOCO; pinta(); });
    mais.querySelector('button').addEventListener('click', function () { ver += BLOCO; pinta(); });
    achar.hidden = false;
    pinta();
  }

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
  d.querySelectorAll('.pelicula,.carro-t,.igs').forEach(function (p) {
    var x0 = 0, s0 = 0, on = false, andou = false;
    p.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') { return; } on = true; andou = false; x0 = e.clientX; s0 = p.scrollLeft; });
    addEventListener('pointerup', function () { on = false; p.classList.remove('pega'); });
    p.addEventListener('pointermove', function (e) {
      if (!on) { return; }
      if (Math.abs(e.clientX - x0) > 6) { andou = true; p.classList.add('pega'); }
      p.scrollLeft = s0 - (e.clientX - x0);
    });
    p.addEventListener('click', function (e) { if (andou) { e.preventDefault(); andou = false; } }, true);
    p.addEventListener('dragstart', function (e) { e.preventDefault(); });
  });

  // carrossel de cases: setas, contador e barra
  d.querySelectorAll('.carro').forEach(function (c) {
    var t = c.querySelector('.carro-t'), sl = t ? t.querySelectorAll('.slide') : [];
    if (!sl.length) { return; }
    var ni = c.querySelector('[data-carro-i]'), nt = c.querySelector('[data-carro-t]'), bar = c.querySelector('.carro-prog i');
    var bts = c.querySelectorAll('[data-carro]');
    if (nt) { nt.textContent = ('0' + sl.length).slice(-2); }
    function passo() { return sl[1] ? sl[1].offsetLeft - sl[0].offsetLeft : sl[0].offsetWidth; }
    function le() {
      var max = t.scrollWidth - t.clientWidth, i = Math.min(sl.length, Math.round(t.scrollLeft / passo()) + 1);
      if (max > 0 && t.scrollLeft >= max - 4) { i = sl.length; }
      if (ni) { ni.textContent = ('0' + i).slice(-2); }
      if (bar) { bar.style.width = Math.max(6, (max > 0 ? t.scrollLeft / max : 1) * 100) + '%'; }
      bts.forEach(function (b) { b.disabled = b.getAttribute('data-carro') === '-1' ? t.scrollLeft < 4 : (max > 0 && t.scrollLeft >= max - 4); });
    }
    bts.forEach(function (b) {
      b.addEventListener('click', function () { t.scrollBy({ left: Number(b.getAttribute('data-carro')) * passo(), behavior: 'smooth' }); });
    });
    t.addEventListener('scroll', le, { passive: true });
    t.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { t.scrollBy({ left: passo(), behavior: 'smooth' }); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { t.scrollBy({ left: -passo(), behavior: 'smooth' }); e.preventDefault(); }
    });
    addEventListener('resize', le);
    le();
  });

  // vídeos em laço dos cases: tocam só quando aparecem
  var lacosCase = d.querySelectorAll('video[data-laco]');
  if (lacosCase.length) {
    var parado = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (parado || !('IntersectionObserver' in window)) {
      lacosCase.forEach(function (v) { v.controls = true; });
    } else {
      var ioV = new IntersectionObserver(function (es) {
        es.forEach(function (x) { if (x.isIntersecting) { var p = x.target.play(); if (p && p.catch) { p.catch(function () { x.target.controls = true; }); } } else { x.target.pause(); } });
      }, { threshold: 0.35 });
      lacosCase.forEach(function (v) { ioV.observe(v); });
    }
  }

  // celular: barra de avanço nas fileiras de cartões que deslizam
  if (window.matchMedia && window.matchMedia('(max-width: 700px)').matches) {
    d.querySelectorAll('.dores,.etqs,.grupo,.recortes').forEach(function (r) {
      if (r.children.length < 2) { return; }
      var barra = d.createElement('div'), fio = d.createElement('i');
      barra.className = 'rolo-prog'; barra.setAttribute('aria-hidden', 'true'); barra.appendChild(fio);
      r.parentNode.insertBefore(barra, r.nextSibling);
      var mede = function () { var max = r.scrollWidth - r.clientWidth; fio.style.width = Math.max(100 / r.children.length, (max > 0 ? r.scrollLeft / max : 1) * 100) + '%'; };
      r.addEventListener('scroll', mede, { passive: true }); mede();
    });
  }

  // Instagram: o perfil ao vivo entra no lugar da lista do site; se o Instagram não responder, a lista volta
  var secIg = d.querySelector('.insta[data-ig]');
  if (secIg && 'IntersectionObserver' in window && !(navigator.connection && navigator.connection.saveData)) {
    var caixaIg = secIg.querySelector('.ig-vivo'), quadroIg = secIg.querySelector('.ig-vivo-q');
    var semIg = function () { caixaIg.hidden = true; quadroIg.textContent = ''; secIg.classList.remove('insta--vivo'); };
    caixaIg.hidden = false; secIg.classList.add('insta--vivo');
    var ioIg = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) { return; }
      ioIg.disconnect();
      var b = d.createElement('blockquote');
      b.className = 'instagram-media';
      b.setAttribute('data-instgrm-permalink', secIg.getAttribute('data-ig'));
      b.setAttribute('data-instgrm-version', '14');
      b.style.cssText = 'margin:0;width:100%';
      quadroIg.appendChild(b);
      var s = d.createElement('script'); s.async = true; s.src = 'https://www.instagram.com/embed.js';
      s.onerror = semIg;
      s.onload = function () { setTimeout(function () { if (!quadroIg.querySelector('iframe')) { semIg(); } }, 8000); };
      d.body.appendChild(s);
    }, { rootMargin: '900px 0px' });
    ioIg.observe(secIg);
  }

  // versões do modelo 3D no case
  d.addEventListener('click', function (ev) {
    var b = ev.target.closest ? ev.target.closest('.k3d-v') : null;
    if (!b) { return; }
    var cx = b.closest('.k3d-grid') || d, mv = cx.querySelector('model-viewer');
    if (!mv) { return; }
    cx.querySelectorAll('.k3d-v').forEach(function (o) { var on = o === b; o.classList.toggle('on', on); o.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    if (b.getAttribute('data-poster')) { mv.setAttribute('poster', b.getAttribute('data-poster')); } else { mv.removeAttribute('poster'); }
    if (b.getAttribute('data-usdz')) { mv.setAttribute('ios-src', b.getAttribute('data-usdz')); } else { mv.removeAttribute('ios-src'); }
    mv.setAttribute('src', b.getAttribute('data-glb'));
    if (mv.dismissPoster) { mv.dismissPoster(); }
    var txt = cx.querySelector('h2 + p');
    if (txt) {
      if (!txt.hasAttribute('data-o')) { txt.setAttribute('data-o', txt.textContent); }
      var primeiro = cx.querySelector('.k3d-v') === b;
      txt.textContent = primeiro ? txt.getAttribute('data-o') : 'Versão: ' + b.textContent + '. Gire o modelo ou abra no celular para ver em tamanho real.';
    }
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
  if (mural && !calmo && !economia && 'IntersectionObserver' in w && w.fetch) {
    var caixa = d.querySelector('.abre-topo'), emUso = {}, lista = null, prox = { L: 0, Q: 0, P: 0, W: 0 };
    var nome = function (n) { return '/img/abre/a/' + ('00' + (n + 1)).slice(-3) + '.webp'; };
    var fora = function (el) {
      var r = el.getBoundingClientRect(), c = caixa.getBoundingClientRect();
      return r.bottom < c.top - 20 || r.top > c.bottom + 20 || r.right < c.left || r.left > c.right;
    };
    [].forEach.call(mural.querySelectorAll('img'), function (i) { emUso[i.getAttribute('src')] = 1; });
    var veste = function (q, url, it) {
      q.querySelector('img').src = url; q.setAttribute('href', it[3]);
      var r = q.querySelector('.abre-rot'); if (r) { r.firstChild.textContent = it[1]; r.lastChild.textContent = it[2]; }
    };
    var troca = function (img) {
      var q = img.parentNode, trilho = q.parentNode, qs = trilho.children, k = [].indexOf.call(qs, q);
      var par = qs[k + (+trilho.getAttribute('data-n'))], f = q.getAttribute('data-f');
      if (!lista || !par || img._indo || !fora(q) || !fora(par)) { return; }
      var n = -1, voltas = 0, url;
      while (voltas < lista.length) {
        var c = prox[f]; prox[f] = (prox[f] + 1) % lista.length; voltas++;
        if (lista[c][0] === f && !emUso[nome(c)]) { n = c; break; }
      }
      if (n < 0) { return; }
      url = nome(n); img._indo = 1;
      var pre = new Image();
      pre.onload = function () {
        img._indo = 0;
        if (!fora(q) || !fora(par)) { return; }
        delete emUso[img.getAttribute('src')];
        emUso[url] = 1; veste(q, url, lista[n]); veste(par, url, lista[n]);
      };
      pre.onerror = function () { img._indo = 0; };
      pre.src = url;
    };
    var vigia = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (e.isIntersecting) { e.target._viu = 1; } else if (e.target._viu) { e.target._viu = 0; troca(e.target); }
      });
    }, { root: caixa });
    w.fetch('/img/abre/a/lista.json').then(function (r) { return r.json(); }).then(function (l) {
      lista = l;
      [].forEach.call(mural.querySelectorAll('img[data-troca]'), function (i) { vigia.observe(i); });
    }).catch(function () {});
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

/* FEE: demanda em horas e pacote indicado */
(function () {
  var cx = document.querySelector('[data-fee]');
  if (!cx) { return; }
  var faixas = [[14, 'ZERO'], [24, 'PP'], [38, 'P'], [73, 'M'], [107, 'G'], [450, 'GG'], [Infinity, 'Enterprise']];
  var h = cx.querySelector('[data-fee-h]'), p = cx.querySelector('[data-fee-p]'), dsc = cx.querySelector('[data-fee-d]');
  function conta() {
    var t = 0;
    cx.querySelectorAll('input[type=range]').forEach(function (i) {
      t += Number(i.value) * Number(i.getAttribute('data-h'));
      i.parentNode.querySelector('output').textContent = i.value;
    });
    var nome = 'Enterprise';
    for (var k = 0; k < faixas.length; k++) { if (t < faixas[k][0]) { nome = faixas[k][1]; break; } }
    h.textContent = t; p.textContent = nome; p.classList.toggle('longo', nome.length > 4);
    var card = document.querySelector('.pac[data-pac="' + nome + '"] p');
    if (card && dsc) { dsc.textContent = card.textContent; }
    document.querySelectorAll('.pac').forEach(function (c) { c.classList.toggle('dest', c.getAttribute('data-pac') === nome); });
  }
  cx.addEventListener('input', conta);
  conta();
})();
