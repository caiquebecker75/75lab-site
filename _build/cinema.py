"""Páginas de case em cenas (desafio, solução, execução, resultados esperados) e o portfólio.
Fonte: _build/conteudo/cases-json/<slug>.json (formato no LEIAME.md da pasta) e _build/conteudo/portfolio.json."""
import glob, html, json, os, re, unicodedata
import molde as M
import relacoes as R

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(RAIZ, '_build')
SITE = M.SITE
VETADOS = ('pokémon', 'pokemon', 'savencia', 'polenghi', 'polenguinho', 'frescatino', 'split hw', '75search')
e = lambda s: html.escape(str(s), quote=True)


def limpa(s):
    return re.sub(r'\s*[—–]\s*', ', ', str(s)).strip()


def _lum(hexa):
    h = hexa.lstrip('#')
    if len(h) == 3: h = ''.join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def cores(cor):
    if not re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?', cor or ''):
        cor = '#C0EE4E'
    l = _lum(cor)
    return f'--cor:{cor};--cor-t:{"#000" if l > .32 else "#fff"};--cor-c:{cor if l > .16 else "#fff"}'


def rotulo_status(c):
    """Projeto de ano passado com arte e executivo fechados não está mais 'em produção'."""
    if c.get('status') == 'em-producao' and '2026' not in str(c.get('ano')) and '2027' not in str(c.get('ano')):
        return 'Pronto para produção'
    return {'entregue': 'Projeto entregue', 'em-producao': 'Em produção', 'proposta': 'Projeto proposto'}.get(c.get('status'), 'Projeto')

def carregar_cases():
    """Lê os JSON, valida o mínimo e separa publicados de rascunhos."""
    pub, ras, erros = [], [], []
    ign = open(os.path.join(RAIZ, '.gitignore'), encoding='utf-8').read()
    for arq in sorted(glob.glob(os.path.join(B, 'conteudo', 'cases-json', '*.json'))):
        try:
            c = json.load(open(arq, encoding='utf-8'))
        except Exception as ex:
            erros.append(f'{os.path.basename(arq)}: JSON inválido ({ex})'); continue
        falta = [k for k in ('slug', 'cliente', 'projeto', 'titulo', 'resumo', 'desafio', 'solucao', 'execucao', 'resultados_esperados', 'imagens') if not c.get(k)]
        if falta:
            erros.append(f'{c.get("slug", arq)}: faltam {falta}'); continue
        texto = json.dumps({k: v for k, v in c.items() if k not in ('fontes_internas', 'duvidas', 'motivo_publicar')}, ensure_ascii=False).lower()
        veto = [v for v in VETADOS if v in texto]
        if veto:
            erros.append(f'{c["slug"]}: cita marca vetada {veto}'); continue
        c['imagens'] = [i for i in c['imagens'] if os.path.exists(os.path.join(RAIZ, i['arq']))]
        if not c['imagens']:
            erros.append(f'{c["slug"]}: nenhuma imagem encontrada'); continue
        if not c['slug'].startswith('case-'):
            c['slug'] = 'case-' + c['slug']
        # só vai ao ar o case marcado para publicar e com a exceção no .gitignore; sem ela, a imagem não subiria
        (pub if c.get('publicar') and f'!_build/conteudo/cases-json/{os.path.basename(arq)}' in ign else ras).append(c)
    ordem = {'entregue': 0, 'em-producao': 1, 'proposta': 2}
    pub.sort(key=lambda c: (ordem.get(c.get('status'), 3), -len(c['imagens']), c['cliente']))
    for n, c in enumerate(sorted(pub + ras, key=lambda c: c['slug'])):
        c['_i'] = n
    return pub, ras, erros


_ICO_NUM = [(('loja', 'pdv', 'ponto', 'rede', 'cidade', 'estado', 'praça'), 'pin'), (('dia', 'hora', 'semana', 'prazo', 'mês', 'mes', 'minuto', 'segundo'), 'relogio'),
            (('peça', 'peca', 'display', 'estrutura', 'móvel', 'movel', 'expositor', 'módulo', 'modulo', 'kit'), 'display'),
            (('gôndola', 'gondola', 'prateleira', 'categoria', 'sku', 'produto', 'sortimento'), 'gondola'), (('estande', 'stand', 'feira', 'metro', 'm²'), 'estande'),
            (('realidade aumentada', ' ar', '3d'), 'ar'), (('qr', 'rastre'), 'qr'), (('tela', 'página', 'pagina', 'site', 'app', 'jogo', 'digital'), 'tela'),
            (('pessoa', 'time', 'vendedor', 'promotor', 'participante', 'convidado'), 'pessoas'), (('%', 'venda', 'sell', 'resultado', 'crescimento'), 'grafico'),
            (('marca', 'campanha', 'frente', 'versão', 'versao', 'etapa', 'fase'), 'camadas'), (('evento', 'ativação', 'ativacao', 'ação', 'acao'), 'evento')]
_ICO_ATO = {'desafio': 'lupa', 'solucao': 'raio', 'execucao': 'fabrica', 'resultados': 'grafico'}
_ICO_FICHA = {'cliente': 'aperto', 'canal': 'carrinho', 'peças': 'display', 'pecas': 'display', 'ano': 'relogio', 'situação': 'check', 'tecnologia': 'ar',
              'categoria': 'gondola', 'categorias': 'gondola', 'evento': 'evento', 'local': 'pin', 'formato': 'camadas', 'entrega': 'caixa', 'escopo': 'camadas'}


def _ico_num(rotulo, i):
    r = ' ' + rotulo.lower()
    for chaves, nome in _ICO_NUM:
        if any(k in r for k in chaves):
            return nome
    return ('camadas', 'check', 'raio', 'display')[i % 4]


def _zoom(img, classe=''):
    """Imagem que abre em tela cheia com zoom (sem JS, o link abre o arquivo)."""
    alt = e(limpa(img.get("alt") or img.get("leg", "")))
    return (f'<a class="kz{(" " + classe) if classe else ""}" href="/{e(img["arq"])}" data-zoom data-leg="{e(limpa(img.get("leg", "")))}">'
            f'<img loading="lazy" src="/{e(img["arq"])}" alt="{alt}"><span class="kz-mais" aria-hidden="true">{M.ico("lupa")}</span></a>')


_RAIOS = (5, 4, 4, 5, 4, 4, 5, 4)   # capa, números, atos, galeria, ordem, tinta, letra, efeito
_ORDENS = (('faixa', 'kbig', 'frase', 'trilha', 'desafio', 'tela1', 'solucao', 'b3d', 'filme', 'cel', 'par', 'execucao', 'tela2', 'resultados', 'galeria'),
           ('frase', 'faixa', 'trilha', 'desafio', 'tela1', 'kbig', 'solucao', 'par', 'b3d', 'filme', 'cel', 'execucao', 'resultados', 'tela2', 'galeria'),
           ('trilha', 'kbig', 'faixa', 'desafio', 'frase', 'solucao', 'tela1', 'b3d', 'filme', 'cel', 'execucao', 'par', 'resultados', 'tela2', 'galeria'),
           ('faixa', 'frase', 'trilha', 'desafio', 'tela1', 'solucao', 'kbig', 'par', 'execucao', 'b3d', 'filme', 'cel', 'tela2', 'resultados', 'galeria'))


def _composicao(i):
    """Uma combinação diferente para cada case: 128 mil arranjos, nenhum repetido."""
    total = 1
    for r in _RAIOS:
        total *= r
    n = (i * 7919 + 13) % total
    d = []
    for r in _RAIOS:
        d.append(n % r + 1); n //= r
    return d


def _frase1(txt):
    txt = limpa(txt).strip()
    m = re.match(r'(.+?[.!?])(\s|$)', txt)
    return m.group(1) if m else txt


def _selo_mini(c):
    if c.get('status') == 'entregue':
        return ''
    return '<i class="kselo kselo--mini">' + rotulo_status(c) + '</i>'


def _paras(lista):
    return ''.join(f'<p>{e(limpa(p))}</p>' for p in lista)


def _tela(img, rot=''):
    tom = f'<span class="tomada" aria-hidden="true"><b>{e(rot)}</b><span>75 LAB</span></span>' if rot else ''
    return (f'<figure class="ktela">{tom}{_zoom(img)}'
            f'<figcaption>{e(limpa(img.get("leg", "")))}</figcaption></figure>')


def _par(a, b):
    f = lambda i: (f'<figure>{_zoom(i)}'
                   f'<figcaption>{e(limpa(i.get("leg", "")))}</figcaption></figure>')
    return f'<div class="kpar">{f(a)}{f(b)}</div>'


def case_cinema(c, ant=None, prox=None, rascunho=False):
    """Devolve (html_do_miolo, registro_para_seo)."""
    slug, cli, proj = c['slug'], limpa(c['cliente']), limpa(c['projeto'])
    url = f'{SITE}/{slug}.html'
    im = c['imagens']
    capa = im[0]
    resto = im[1:]
    pega = lambda: resto.pop(0) if resto else None
    status = rotulo_status(c)
    ficha = [(limpa(k), limpa(v)) for k, v in c.get('ficha', [])][:5] + [('Situação', status)]
    todas = list(im)
    ficha_html = ''.join(f'<div>{M.ico(_ICO_FICHA.get(k.lower().strip(), "check"))}<dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in ficha)
    nums = ''
    kc, kn, ka, kg, ko, kt, kl, kf = _composicao(c.get('_i', sum(ord(x) for x in c['slug'])))
    variante = f'kc{kc} kn{kn} ka{ka} kg{kg} ko{ko} kt{kt} kl{kl} kf{kf}'
    lista_n = [(limpa(n), limpa(l)) for n, l in c.get('numeros', [])[:4]]
    kbig = ''
    if lista_n:
        kbig = ('<section class="kbig" aria-labelledby="tnum"><div class="wrap"><h2 id="tnum" class="so-leitor">O projeto em números</h2><div class="kbig-g">'
                + ''.join(f'<div class="kbig-i">{M.ico(_ico_num(l, i))}<b>{e(n)}</b><span>{e(l)}</span></div>' for i, (n, l) in enumerate(lista_n))
                + f'<a class="kbig-i kbig-i--gal" href="#galeria">{M.ico("lupa")}<b>{len(todas)}</b><span>imagens do projeto para ampliar</span></a></div></div></section>')
    selo = f'<i class="kselo kselo--{e(c.get("status", "x"))}">{e(status)}</i>'
    i1 = pega()
    bloco3d = ''
    m3 = c.get('modelo3d') or {}
    if m3.get('glb'):
        poster = '/' + m3['poster'] if m3.get('poster') and os.path.exists(os.path.join(RAIZ, m3['poster'])) else '/' + capa['arq']
        ios = f' ios-src="{e(m3["usdz"])}"' if m3.get('usdz') else ''
        varia = ''
        if m3.get('variantes'):
            bts = ''.join(
                f'<button type="button" class="k3d-v{" on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}" data-glb="{e(v["glb"])}"'
                f' data-usdz="{e(v.get("usdz", ""))}" data-poster="{e(v.get("poster", ""))}">{e(v["nome"])}</button>'
                for i, v in enumerate(m3['variantes']))
            varia = f'<div class="k3d-vs" role="group" aria-label="Versões da peça em 3D">{bts}</div>'
        bloco3d = f'''<section class="k3d" aria-labelledby="t3d">
  <div class="wrap k3d-grid">
    <div>{M.claq('3D', 'Gire, aproxime, leve para a loja')}<h2 id="t3d">A peça de verdade, em 3D.</h2>
      <p>{e(limpa(m3.get('leg') or 'Este é o modelo usado para aprovar o projeto. No celular, toque em ver na loja e a peça aparece em tamanho real no seu espaço.'))}</p></div>
    <div><div class="k3d-palco"><model-viewer data-mv src="{e(m3['glb'])}"{ios} poster="{e(poster)}" alt="Modelo 3D: {e(proj)} para {e(cli)}" camera-controls auto-rotate rotation-per-second="18deg" shadow-intensity="1" ar ar-modes="webxr scene-viewer quick-look" loading="lazy" reveal="auto" touch-action="pan-y"><img slot="poster" src="{e(poster)}" alt="{e(proj)} para {e(cli)}" loading="lazy"></model-viewer></div>{varia}<p class="k3d-leg"><span>{'Troque a versão e gire' if varia else 'Modelo 3D do projeto'}</span><span>Arraste para girar</span></p></div>
  </div>
</section>'''
    filme = ''
    vids = [v for v in c.get('videos', []) if os.path.exists(os.path.join(RAIZ, v['src']))]
    if vids:
        def _vid(v):
            laco = v.get('laco')
            attr = 'muted loop playsinline preload="none" data-laco' if laco else 'controls playsinline preload="none"'
            pos = v['src'][:-4] + '.webp'
            return (f'<figure class="kv{" kv--v" if v.get("vertical") else ""}{" kv--laco" if laco else ""}">'
                    f'<video {attr} poster="/{e(pos)}" width="{v.get("w", 1280)}" height="{v.get("h", 720)}" aria-label="{e(limpa(v["leg"]))}"><source src="/{e(v["src"])}" type="video/mp4"></video>'
                    f'<figcaption>{M.ico("play")}<span>{e(limpa(v["leg"]))}</span></figcaption></figure>')
        n_v = len(vids)
        filme = (f'<section class="kfilme kfilme--{min(n_v, 4)}" id="filme" aria-labelledby="tfilme"><div class="wrap">'
                 f'<div class="kfilme-cab">{M.claq("PLAY", "Em movimento")}<h2 id="tfilme">{"O projeto em vídeo." if n_v == 1 else "O projeto em movimento."}</h2></div>'
                 f'<div class="kfilme-g">{"".join(_vid(v) for v in vids)}</div></div></section>')
    cel = ''
    if c.get('celulares'):
        cc = c['celulares']
        figs = ''.join(
            f'<figure class="cel"><a href="/{e(t["arq"])}" data-zoom data-leg="{e(limpa(t["leg"]))}"><img loading="lazy" decoding="async" src="/{e(t["arq"])}" alt="{e(limpa(t["alt"]))}" width="760" height="1645"></a>'
            f'<figcaption><b>{e(limpa(t["t"]))}</b><span>{e(limpa(t["leg"]))}</span></figcaption></figure>' for t in cc['telas'])
        cel = (f'<section class="kcel" aria-labelledby="tcel"><div class="wrap"><div class="kfilme-cab">{M.claq("QR", "Na mão do promotor")}'
               f'<h2 id="tcel">{e(limpa(cc["titulo"]))}</h2><p>{e(limpa(cc["sub"]))}</p></div><div class="cels">{figs}</div></div></section>')
    par = ''
    if len(resto) >= 2:
        par = _par(pega(), pega())
    i2 = pega()
    medidos = ''
    if c.get('resultados_medidos'):
        medidos = ('<h3 style="margin:44px 0 6px;font-size:clamp(30px,3.6vw,52px)">O que já foi medido</h3><ul class="kres">'
                   + ''.join(f'<li>{e(limpa(r))}</li>' for r in c['resultados_medidos']) + '</ul>')
    galeria = ('<section class="kgal" id="galeria" aria-labelledby="tgal"><div class="wrap"><div class="kgal-cab">'
               f'<h2 id="tgal">Todas as imagens, <em>bem de perto.</em></h2><p><b>{len(todas)}</b> imagens do projeto. Toque em qualquer uma para ampliar.</p></div>'
               '<div class="kmosaico">' + ''.join(
                   f'<figure>{_zoom(g)}<figcaption>{e(limpa(g.get("leg", "")))}</figcaption></figure>' for g in todas) + '</div></div></section>')
    links = ''.join(f'<a class="btn btn--fio" href="{e(l["u"])}" target="_blank" rel="noopener">{e(limpa(l["t"]))} <span class="arr">→</span></a>'
                    for l in c.get('links', []) if l.get('u', '').startswith('https://'))
    faq = [(e(limpa(f['q'])), e(limpa(f['a']))) for f in c.get('faq', [])]
    viz = ''
    if ant or prox:
        a = f'<a href="/{ant["slug"]}.html" rel="prev"><small>← Case anterior</small><b>{e(limpa(ant["cliente"]))}</b><span>{e(limpa(ant["projeto"]))}</span></a>' if ant else '<a href="/cases.html"><small>← Voltar</small><b>Todos os cases</b></a>'
        p = f'<a href="/{prox["slug"]}.html" rel="next"><small>Próximo case →</small><b>{e(limpa(prox["cliente"]))}</b><span>{e(limpa(prox["projeto"]))}</span></a>' if prox else '<a href="/cases.html"><small>Ver tudo →</small><b>Todos os cases</b></a>'
        viz = f'<nav class="kprox" aria-label="Outros cases">{a}{p}</nav>'
    nt = len(limpa(c['titulo']))
    tam = ' kapa--g' if nt > 58 else ' kapa--m' if nt > 34 else ''
    fx = f'<span>{e(cli)}</span><span>{e(proj)}</span>' * 3
    faixa = f'<div class="kfaixa" aria-hidden="true"><div>{fx}{fx}</div></div>'
    aviso = ('<p class="rascunho">Rascunho interno · fora do site público até a 75 LAB liberar · '
             + e(limpa(c.get('motivo_publicar', ''))) + '</p>') if rascunho else ''
    serv_l, seg_l = R.links_do_case(c)
    def _chip(x, alvo=None):
        return f'<li><a href="{alvo[1]}" title="{e(alvo[0])}">{e(limpa(x))}</a></li>' if alvo else f'<li>{e(limpa(x))}</li>'
    chips = ''.join(_chip(x, a) for x, a in ((c.get('categoria'), serv_l), (c.get('segmento'), seg_l), (c.get('ano'), None), (status, None)) if x)
    frase = (f'<section class="kfrase" aria-label="O projeto em uma frase"><div class="wrap"><p>{e(_frase1(c["resumo"]))}</p>'
             f'<ul class="kchips">{chips}</ul></div></section>')
    passos = (('desafio', 'O desafio', c['desafio']), ('solucao', 'A solução', c['solucao']), ('execucao', 'A execução', c['execucao']),
              ('resultados', 'O resultado esperado', c['resultados_esperados']))
    trilha = ('<nav class="ktrilha" aria-label="O case em quatro passos"><div class="wrap"><ol>' + ''.join(
        f'<li><a href="#{k}"><span class="ktrilha-n">{n:02d}</span>{M.ico(_ICO_ATO[k])}<b>{rot}</b><span>{e(_frase1(lst[0]) if lst else "")}</span></a></li>'
        for n, (k, rot, lst) in enumerate(passos, 1)) + '</ol></div></nav>')
    blocos = {'faixa': faixa, 'kbig': kbig, 'frase': frase, 'trilha': trilha, 'b3d': bloco3d, 'filme': filme, 'cel': cel, 'par': par, 'galeria': galeria,
              'tela1': _tela(i1, 'Vista 01') if i1 else '', 'tela2': _tela(i2, 'Vista 02') if i2 else '',
              'desafio': f'''<section class="kato kato--white" id="desafio" aria-labelledby="t1">
  <div class="wrap kato-grid">
    <div class="kato-cab"><div class="kato-n" aria-hidden="true">01</div><span class="kato-ico">{M.ico(_ICO_ATO['desafio'])}</span><h2 id="t1">O desafio</h2></div>
    <div class="kato-txt">{_paras(c['desafio'])}</div>
  </div>
</section>''',
              'solucao': f'''<section class="kato kato--ink" id="solucao" aria-labelledby="t2">
  <div class="wrap kato-grid">
    <div class="kato-cab"><div class="kato-n" aria-hidden="true">02</div><span class="kato-ico">{M.ico(_ICO_ATO['solucao'])}</span><h2 id="t2">A solução</h2></div>
    <div class="kato-txt">{_paras(c['solucao'])}</div>
  </div>
</section>''',
              'execucao': f'''<section class="kato kato--white" id="execucao" aria-labelledby="t3">
  <div class="wrap kato-grid">
    <div class="kato-cab"><div class="kato-n" aria-hidden="true">03</div><span class="kato-ico">{M.ico(_ICO_ATO['execucao'])}</span><h2 id="t3">A execução</h2></div>
    <div class="kato-txt">{_paras(c['execucao'])}{f'<div class="acoes">{links}</div>' if links else ''}</div>
  </div>
</section>''',
              'resultados': f'''<section class="kato kato--cor" id="resultados" aria-labelledby="t4">
  <div class="wrap kato-grid">
    <div class="kato-cab"><div class="kato-n" aria-hidden="true">04</div><span class="kato-ico">{M.ico(_ICO_ATO['resultados'])}</span><h2 id="t4">Resultados esperados</h2></div>
    <div class="kato-txt"><ul class="kres">{''.join(f'<li>{e(limpa(r))}</li>' for r in c['resultados_esperados'])}</ul>{medidos}
      <p class="kres-nota">Resultados esperados são os objetivos para os quais o projeto foi desenhado. Não são números medidos.</p></div>
  </div>
</section>'''}
    corpo = '\n'.join(blocos[k] for k in _ORDENS[ko - 1] if blocos.get(k))
    miolo = f'''<article class="kase {variante}" style="{cores(c.get('cor'))}">
{aviso}
<div class="kprog" aria-hidden="true"></div>
<header class="kapa{tam}">
  <img src="/{e(capa['arq'])}" alt="{e(limpa(capa.get('alt') or capa.get('leg', '')))}" fetchpriority="high">
  <div class="kapa-topo"><div class="wrap">
    <nav class="crumbs" aria-label="Você está em"><a href="/">Início</a> / <a href="/cases.html">Cases</a> / {e(cli)}</nav>
    {M.claq('CASE', f"{limpa(c.get('categoria', 'Projeto'))} · {c.get('ano', '')}")}
  </div></div>
  <div class="wrap kapa-c">
    <p class="cli"><b>{e(cli)}</b><span>{e(proj)}</span></p>{selo}
    <h1>{e(limpa(c['titulo']))}</h1>
    <div class="kapa-base"><p>{e(limpa(c['resumo']))}</p><span class="rolar" aria-hidden="true">Role</span></div>
  </div>
</header>
<dl class="kficha"><div class="wrap">{ficha_html}</div></dl>
{corpo}
{M.faq_html(faq, f'Sobre o projeto {e(cli)}', 'O que mais perguntam sobre este case.') if faq else ''}
{M.chamada('Quer um projeto assim <em>na sua gôndola?</em>', 'Conte o produto, o canal e o prazo. A gente responde com o caminho e o cronograma.')}
{viz}
</article>
'''
    ld = [{'@type': 'CreativeWork', '@id': url + '#case', 'name': limpa(c['titulo']), 'headline': limpa(c['titulo']),
           'description': limpa(c.get('descricao') or c['resumo']), 'creator': {'@id': SITE + '/#org'},
           'about': {'@type': 'Organization', 'name': cli}, 'genre': limpa(c.get('categoria', '')),
           'image': [SITE + '/' + i['arq'] for i in im[:4]], 'url': url, 'inLanguage': 'pt-BR',
           'creativeWorkStatus': status, 'dateCreated': str(c.get('ano', '')),
           'keywords': ', '.join(x for x in (limpa(c.get('categoria', '')), limpa(c.get('segmento', '')), cli) if x),
           'isPartOf': {'@id': SITE + '/cases.html#colecao'},
           'mentions': [{'@type': 'Service', 'name': serv_l[0], 'url': SITE + serv_l[1]}]}]
    if faq:
        ld.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': html.unescape(q), 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(a)}} for q, a in faq]})
    reg = {'titulo': limpa(c.get('titulo_seo') or f'Case {cli}: {proj} · 75 LAB')[:70],
           'descricao': limpa(c.get('descricao') or c['resumo'])[:170], 'prioridade': '0.8', 'tipo': 'article',
           'imagem': '/' + capa['arq'], 'ld': ld, 'migalhas': [('Cases', '/cases.html'), (cli, f'/{slug}.html')],
           'precisa_3d': bool(bloco3d)}
    return miolo, reg


_VITRINE = ('mars-whiskas-pedigree-displays', 'movplan-stand-b01', 'seara-gondola-ideal', 'ngv-stand-conexao-farma-2027', 'president-display-fatiados',
            'alltak-estande-haus-decor-2027', 'scala-flow-display-gravitacional', 'fini-display-universal', 'panasonic-modulo-lavanderia',
            'parmalat-fit-hub-ilha-360', 'snickers-separador-de-compras', 'panco-estacao-cafe-da-manha', 'bombril-limpol-perfumes-kv-a-gondola',
            'cepera-enxoval-favo', 'friboi-churrasco-verao-carnaval', 'ketel-one-botanical-pdv', 'coop-aceleracao-trade', 'cafe-com-deus-pai-display-balcao',
            'nutrify-lab', 'rastreamento-de-pdv', 'pringles-plataforma-modular-assai-marsil', 'codice-displays-por-assinatura',
            'boticario-natal-pdv-em-ar', 'alltak-estande-haus-decor-2026', 'tcl-cabine-de-som-soundbar', 'dpsp-mini-campeoes',
            'agricola-famosa-melao-pdv', 'lg-dia-das-maes-ativacao-pdv')


def alterna(cases):
    """Vitrine primeiro; depois um case de cada cliente por vez, para a grade não juntar dez da mesma marca."""
    por = {c['slug']: c for c in cases}
    ordem = [por.pop('case-' + s) for s in _VITRINE if 'case-' + s in por]
    filas = {}
    for c in por.values():
        filas.setdefault(limpa(c['cliente']).split(' (')[0].split()[0].lower(), []).append(c)
    while filas:
        for k in sorted(filas, key=lambda k: -len(filas[k])):
            ordem.append(filas[k].pop(0))
        filas = {k: v for k, v in filas.items() if v}
    return ordem


def sem_acento(s):
    return ''.join(ch for ch in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(ch) != 'Mn')


def rolo(cases_pub, n=24):
    """Carrossel de cases da home: um cartão por case, na ordem da vitrine."""
    por = {c['slug']: c for c in cases_pub}
    lista = [por['case-' + s] for s in _VITRINE if 'case-' + s in por][:n]
    total = len(lista) + 1

    def slide(i, c):
        img = c['imagens'][0]
        extra = ''.join(f'<i>{t}</i>' for t, ok in (('Vídeo', c.get('videos')), ('3D', (c.get('modelo3d') or {}).get('glb'))) if ok)
        return (f'<a class="slide" href="/{c["slug"]}.html" aria-label="{e(limpa(c["cliente"]))}: {e(limpa(c["projeto"]))}">'
                f'<span class="slide-f"><img loading="lazy" decoding="async" src="/{e(img["arq"])}" alt="{e(limpa(img.get("alt") or c["titulo"]))}">'
                f'<span class="slide-n" aria-hidden="true">{i:02d}</span></span>'
                f'<div class="slide-c"><span class="slide-k">{e(limpa(c.get("categoria", "")))} · {e(str(c.get("ano", "")))}{extra}</span>'
                f'<b class="slide-cli">{e(limpa(c["cliente"]))}</b><span class="slide-p">{e(limpa(c["projeto"]))}</span>'
                f'<span class="go">Ver o case <span class="arr">→</span></span></div></a>')
    q = ''.join(slide(i, c) for i, c in enumerate(lista, 1))
    q += (f'<a class="slide slide--fim" href="/cases.html"><div class="slide-c"><span class="slide-k">Portfólio</span>'
          f'<b class="slide-cli">Todos os {len(cases_pub)} cases</b><span class="slide-p">Display, gôndola, enxoval, estande, digital e estratégia de trade.</span>'
          f'<span class="go">Abrir a área de cases <span class="arr">→</span></span></div></a>')
    return q.replace('<!--TOTAL-->', f'{total:02d}')


# ---------- portfólio ----------
CATS = [('all', 'Todos'), ('pdv', 'Material de PDV'), ('ativacao', 'Ativações'), ('stand', 'Estandes'), ('evento', 'Eventos'),
        ('promo', 'Promoção'), ('campanha', 'Campanhas'), ('digital', 'Digital')]
FAQ_CASES = [
    ('Quantos cases a 75 LAB tem publicados?', 'São <!--N_DEST--> cases com página própria, com desafio, solução, execução e resultados esperados, e um acervo de <!--N_ACERVO--> trabalhos de material de PDV, ativações, estandes, eventos, promoções, campanhas e digital.'),
    ('Os resultados dos cases são reais?', 'Cada case separa o que foi medido do que era esperado. Resultado esperado é o objetivo para o qual o projeto foi desenhado. Número medido só aparece quando existe fonte.'),
    ('Posso ver um display em realidade aumentada antes de contratar?', 'Pode. Vários cases têm o modelo 3D na própria página: no celular, o display aparece em tamanho real no seu espaço, sem instalar aplicativo.'),
    ('Como peço um projeto parecido com um destes cases?', 'Mande o produto, o canal e o prazo pelo formulário ou pelo WhatsApp (11) 98676-5634. A 75 LAB responde com o caminho e o cronograma em até um dia útil.'),
]


def portfolio(cases_pub):
    acervo = json.load(open(os.path.join(B, 'conteudo', 'portfolio.json'), encoding='utf-8'))
    cases_pub = alterna(cases_pub)

    def busca(*partes):
        return e(sem_acento(limpa(' '.join(str(p) for p in partes))))
    dest = ''.join(
        f'<a class="dcase" data-tipo="{e(limpa(c.get("categoria", "")))}" data-q="{busca(c["cliente"], c["projeto"], c.get("categoria", ""), c.get("ano", ""))}" href="/{c["slug"]}.html" style="{cores(c.get("cor"))}">'
        f'<img loading="lazy" src="/{e(c["imagens"][0]["arq"])}" alt="{e(limpa(c["imagens"][0].get("alt") or c["titulo"]))}">'
        f'<div class="dcase-c"><span class="n" style="color:var(--cor-t)">{e(limpa(c["cliente"]))}</span><h3>{e(limpa(c["projeto"]))}</h3>'
        f'<p>{e(limpa(c["resumo"]))[:170].rsplit(" ", 1)[0]}...</p></div></a>' for c in cases_pub)
    fixos = [('case-ngv-display-universal', 'NGV', 'Um display para quatro marcas', 'Display Universal adaptado para Vitalitabs, De Llares, Bella Fio e Savedent, ilha de quatro faces e estande, tudo em realidade aumentada.', 'img/cases/ngv-ilha.webp', 'Material de PDV'),
             ('case-alltak-revest-facil', 'Alltak', 'Estande Revest Fácil', 'Estande de 12 por 7 metros aprovado em realidade aumentada e modo imersivo, com duas versões comparadas antes da construção.', 'img/cases/alltak-r05.webp', 'Estande')]
    dest += ''.join(f'<a class="dcase" data-tipo="{t}" data-q="{busca(c, p, t)}" href="/{s}.html"><img loading="lazy" src="/{i}" alt="{e(c)}: {e(p)}" style="object-fit:contain;background:#fff">'
                    f'<div class="dcase-c"><span class="n">{e(c)}</span><h3>{e(p)}</h3><p>{e(d)}</p></div></a>' for s, c, p, d, i, t in fixos)
    botoes = ''.join(f'<button type="button" data-filtro="{k}" aria-pressed="{"true" if k == "all" else "false"}">{n}</button>' for k, n in CATS)
    cards = ''.join(
        f'<article class="acase" data-cat="{e(a["cat"])}"><a class="acase-z" href="/img/{e(a["ph"][0])}" data-zoom data-leg="{e(a["cli"])}{": " + e(a["proj"]) if a["proj"] else ""}"><img loading="lazy" decoding="async" src="/img/{e(a["ph"][0])}" alt="{e(a["cli"])}{": " + e(a["proj"]) if a["proj"] else ""}, {e(a["tag"]).lower()}" width="1200" height="675"></a>'
        f'<div class="acase-c"><span class="n">{e(a["tag"])}</span><h3>{e(a["cli"])}{" · " + e(a["proj"]) if a["proj"] else ""}</h3><p>{e(limpa(a["story"]))}</p></div></article>'
        for a in acervo)
    n_dest = len(cases_pub) + len(fixos)
    tipos = {}
    for t in [limpa(c.get('categoria', '')) for c in cases_pub] + [f[5] for f in fixos]:
        tipos[t] = tipos.get(t, 0) + 1
    chips = f'<button type="button" data-tipo="" aria-pressed="true">Todos <small>{n_dest}</small></button>' + ''.join(
        f'<button type="button" data-tipo="{e(t)}" aria-pressed="false">{e(t)} <small>{n}</small></button>' for t, n in sorted(tipos.items(), key=lambda x: -x[1]) if t)
    faq = [(q, a.replace('<!--N_DEST-->', str(n_dest)).replace('<!--N_ACERVO-->', str(len(acervo)))) for q, a in FAQ_CASES]
    corpo = f'''
<section class="phero">
  <div class="wrap inner">
    <nav class="crumbs" aria-label="Você está em"><a href="/">Início</a> / Cases</nav>
    <span class="eyebrow">Cases</span>
    <h1>A prova está na <em>gôndola.</em></h1>
    <p>{n_dest} projetos contados por inteiro, do desafio aos resultados esperados, e um acervo de {len(acervo)} trabalhos de PDV, ativação, estande, evento e promoção.</p>
    <div class="acoes"><a class="btn btn--lime" href="/contato.html">Quero um projeto assim <span class="arr">→</span></a><a class="btn btn--fio" href="#acervo">Ver o acervo <span class="arr">↓</span></a></div>
  </div>
</section>
<section class="sec sec--paper" id="destaques">
  <div class="wrap">
    <div class="sec-cab">
      <div>{M.claq('01', 'Cases completos')}<h2>Cada projeto, <em>do desafio à loja.</em></h2></div>
      <p>Abra um case para ver o projeto por inteiro: o desafio, a solução, a execução e o que ele foi desenhado para entregar. Vários têm o modelo 3D para girar e levar para a loja em AR.</p>
    </div>
    <div class="achar" data-achar hidden>
      <label class="achar-q"><span class="sr">Buscar case por marca ou tipo</span><input type="search" placeholder="Busque por marca: LG, Alltak, estande..." autocomplete="off"></label>
      <div class="filtros" role="group" aria-label="Filtrar cases por tipo">{chips}</div>
      <p class="achar-n" role="status" aria-live="polite"></p>
    </div>
    <div class="destaques" id="lista-cases">{dest}</div>
    <p class="mais-cases" hidden><button class="btn btn--ink" type="button">Mostrar mais cases <span class="arr">↓</span></button></p>
  </div>
</section>
{M.videos('02', 'ink')}
{M.chamada('Seu projeto pode ser o <em>próximo.</em>', 'Em uma conversa de 30 minutos a gente entende o produto, o canal e o prazo.')}
<section class="sec sec--papel2" id="acervo">
  <div class="wrap">
    <div class="sec-cab">
      <div>{M.claq('03', 'Acervo')}<h2>{len(acervo)} trabalhos, <em>lado a lado.</em></h2></div>
      <p>Filtre por tipo de solução. São projetos reais de display, ponta de gôndola, enxoval, estande, evento, promoção e digital.</p>
    </div>
    <div class="filtros" role="group" aria-label="Filtrar por tipo">{botoes}</div>
    <div class="acervo">{cards}</div>
    <p class="mais-cases mais-acervo" hidden><button class="btn btn--ink" type="button">Mostrar mais trabalhos <span class="arr">↓</span></button></p>
  </div>
</section>
{M.mural_clientes('04', 'white')}
{M.faq_html(faq, 'Sobre os cases')}
{M.chamada()}
'''
    ld = [{'@type': 'CollectionPage', '@id': SITE + '/cases.html#colecao', 'name': 'Cases de PDV e trade marketing da 75 LAB',
           'mainEntity': {'@type': 'ItemList', 'numberOfItems': n_dest, 'itemListElement': [
               {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/{c["slug"]}.html', 'name': f'{limpa(c["cliente"])}: {limpa(c["projeto"])}'}
               for i, c in enumerate(cases_pub)]}},
          {'@type': 'FAQPage', '@id': SITE + '/cases.html#faq', 'mainEntity': [
              {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
    reg = {'titulo': 'Cases de PDV e trade marketing · 75 LAB',
           'descricao': f'{n_dest} cases completos, do desafio aos resultados esperados, e um acervo de {len(acervo)} projetos de display, ponta de gôndola, enxoval, estande e ativação.',
           'prioridade': '0.9', 'migalhas': [('Cases', '/cases.html')], 'ld': ld}
    return corpo, reg
