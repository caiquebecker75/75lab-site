"""Gera as páginas de conteúdo do site (serviços, cases, guias e o índice de guias) a partir de
_build/conteudo/*.py e _build/conteudo/guias/*.json, usando o cabeçalho e o rodapé de sobre.html.
Registra cada página em _build/paginas_extra.json; depois rode _build/seo.py.

Uso, na raiz do repositório:
  python3 _build/paginas.py && python3 _build/seo.py

Marcação aceita nos textos: [texto](url) vira link e **texto** vira negrito. Nunca use travessão.
"""
import glob, html, importlib.util, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import molde as M
from cinema import case_cinema, portfolio, carregar_cases, rolo, limpa
import relacoes as R

PUB = []   # cases publicados; preenchido no main() antes das páginas de serviço

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(RAIZ, '_build')
SITE = 'https://75lab.com.br'
WHATS = M.whats()
HOJE = __import__('datetime').date.today().isoformat()


def carregar(nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(B, 'conteudo', nome + '.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    def link(m):
        t, u = m.group(1), m.group(2)
        ext = u.startswith('http') and '75lab.com.br' not in u.split('/')[2] if u.startswith('http') else False
        alvo = ' target="_blank" rel="noopener"' if ext else ''
        return f'<a href="{html.escape(u, quote=True)}"{alvo}>{t}</a>'
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, s)


def bloco(b):
    if 'p' in b: return f'<p>{inline(b["p"])}</p>'
    if 'h3' in b: return f'<h3>{inline(b["h3"])}</h3>'
    if 'lista' in b: return '<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in b['lista']) + '</ul>'
    if 'passos' in b: return '<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in b['passos']) + '</ol>'
    if 'tabela' in b:
        t = b['tabela']
        cab = ''.join(f'<th>{inline(c)}</th>' for c in t['cab'])
        lin = ''.join('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in l) + '</tr>' for l in t['linhas'])
        return f'<div class="tabela"><table><thead><tr>{cab}</tr></thead><tbody>{lin}</tbody></table></div>'
    if 'fichas' in b:
        return '<div class="fichas">' + ''.join(
            f'<div class="ficha"><b>{inline(v)}</b><span>{inline(k)}</span></div>' for v, k in b['fichas']) + '</div>'
    if 'galeria' in b:
        out = []
        for g in b['galeria']:
            fig = (f'<figure><img loading="lazy" src="{g["img"]}" alt="{html.escape(g["leg"], quote=True)}">'
                   f'<figcaption>{inline(g["leg"])}</figcaption></figure>')
            if g.get('href'):
                ext = g['href'].startswith('http')
                fig = f'<a href="{g["href"]}"' + (' target="_blank" rel="noopener"' if ext else '') + f'>{fig}</a>'
            out.append(fig)
        return '<div class="galeria">' + ''.join(out) + '</div>'
    if 'celulares' in b:
        return '<div class="cels">' + ''.join(
            f'<figure class="cel"><a href="{g["img"]}" data-zoom data-leg="{html.escape(g["leg"], quote=True)}"><img loading="lazy" decoding="async" src="{g["img"]}" alt="{html.escape(g["alt"], quote=True)}" width="760" height="1645"></a>'
            f'<figcaption><b>{inline(g["t"])}</b><span>{inline(g["leg"])}</span></figcaption></figure>' for g in b['celulares']) + '</div>'
    if 'telas' in b:
        return '<div class="telas-z">' + ''.join(
            f'<figure><a href="{g["img"]}" data-zoom data-leg="{html.escape(g["leg"], quote=True)}"><img loading="lazy" decoding="async" src="{g["img"]}" alt="{html.escape(g["alt"], quote=True)}"></a>'
            f'<figcaption>{inline(g["leg"])}</figcaption></figure>' for g in b['telas']) + '</div>'
    if 'demo' in b:
        return '<div class="demo">' + ''.join(
            f'<a class="btn" href="{d["href"]}" target="_blank" rel="noopener">{inline(d["t"])} <span class="arr">→</span></a>'
            for d in b['demo']) + '</div>'
    raise ValueError(b)


UI = {
    'pt': {'inicio': 'Início', 'home': 'index.html', 'faq': 'Perguntas frequentes', 'rel': 'Veja também', 'whats': 'Chamar no WhatsApp',
           'cta': {'k': 'Fale com a 75 LAB', 'h': 'Tem um PDV para tirar do papel?', 'p': 'Conte o produto, o canal e o prazo. A gente responde com o caminho e o cronograma.'},
           'band_k': 'Tem uma intenção comercial?', 'band_h': 'vamos fazer <em>acontecer</em>', 'band_btn': 'Pedir orçamento', 'html': 'pt-BR', 'og': 'pt_BR'},
    'en': {'inicio': 'Home', 'home': 'en/', 'faq': 'Frequently asked questions', 'rel': 'See also', 'whats': 'Message us on WhatsApp',
           'cta': {'k': 'Talk to 75 LAB', 'h': 'Have a POS project to get off the ground?', 'p': 'Tell us the product, the channel and the deadline. We reply with the path and the timeline.'},
           'band_k': 'Have a commercial goal?', 'band_h': "let's make it <em>happen</em>", 'band_btn': 'Request a quote', 'html': 'en', 'og': 'en_US'},
    'es': {'inicio': 'Inicio', 'home': 'es/', 'faq': 'Preguntas frecuentes', 'rel': 'Ver también', 'whats': 'Escríbenos por WhatsApp',
           'cta': {'k': 'Habla con 75 LAB', 'h': '¿Tienes un PDV para hacer realidad?', 'p': 'Cuéntanos el producto, el canal y el plazo. Te respondemos con el camino y el cronograma.'},
           'band_k': '¿Tienes una intención comercial?', 'band_h': 'hagámoslo <em>realidad</em>', 'band_btn': 'Pedir presupuesto', 'html': 'es', 'og': 'es_ES'},
}
# páginas equivalentes entre idiomas (hreflang)
PARES = [
    {'pt': '/', 'en': '/en/', 'es': '/es/'},
    {'pt': '/display-de-pdv.html', 'en': '/en/pop-display.html', 'es': '/es/exhibidor-pdv.html'},
    {'pt': '/realidade-aumentada-pdv.html', 'en': '/en/augmented-reality-pos.html', 'es': '/es/realidad-aumentada-pdv.html'},
    {'pt': '/rastreamento-material-pdv.html', 'en': '/en/pos-material-tracking.html', 'es': '/es/rastreo-material-pdv.html'},
    {'pt': '/case-ngv-display-universal.html', 'en': '/en/case-ngv-universal-display.html', 'es': '/es/caso-ngv-exhibidor-universal.html'},
    {'pt': '/case-semp-split-hw.html', 'en': '/en/case-semp-split-hw.html', 'es': '/es/caso-semp-split-hw.html'},
]


def molde(lang='pt'):
    return M.topo(lang), M.rodape(lang)


def data_br(iso):
    a, m, d = iso.split('-'); return f'{d}/{m}/{a}'


def fontes_html(fontes):
    if not fontes: return ''
    return '<div class="fontes"><h2>FONTES</h2><ol>' + ''.join(f'<li>{inline(f)}</li>' for f in fontes) + '</ol></div>'


def absolutiza(t):
    """Troca caminho relativo por absoluto em href/src, fora de <script>. Assim a página funciona em qualquer pasta, sem <base>."""
    partes = re.split(r'(<script.*?</script>)', t, flags=re.S)
    rx = re.compile(r'(\s(?:href|src|poster))="(?!https?:|/|#|mailto:|tel:|data:|javascript:|\{)([^"]+)"')
    return ''.join(x if x.startswith('<script') else rx.sub(r'\1="/\2"', x) for x in partes)


def pagina(p, tipo, lang='pt'):
    topo, rodape = molde(lang)
    u = UI[lang]
    migalhas = p['migalhas']  # [(nome, caminho)]
    crumbs = f'<a href="{u["home"] if lang != "pt" else "/"}">{u["inicio"]}</a>' + (' / ' if migalhas else '') + ' / '.join(
        (f'<a href="{c}">{html.escape(n)}</a>' if c else html.escape(n)) for n, c in migalhas)
    secoes = []
    for s in p['secoes']:
        secoes.append(f'<h2>{inline(s["h2"])}</h2>' + ''.join(bloco(b) for b in s['blocos']))
    faq = ''
    if p.get('faq'):
        faq = f'<h2 id="faq">{u["faq"]}</h2><div class="faq">' + ''.join(
            f'<details><summary>{inline(f["q"])}</summary><p>{inline(f["a"])}</p></details>' for f in p['faq']) + '</div>'
    rel = ''
    if p.get('relacionados'):
        rel = f'<nav class="rel" aria-label="{u["rel"]}"><span class="k">{u["rel"]}</span>' + ''.join(
            f'<a href="{u}">{html.escape(t)}</a>' for t, u in p['relacionados']) + '</nav>'
    cta = p.get('cta') or u['cta']
    contato = WHATS if lang != 'pt' else '/contato.html'
    MOD = '<time class="mod" datetime=""></time>'   # o seo.py preenche com o dia real da última mudança
    autor = (f'<p class="autor"><span>Por <b>75 LAB</b>, time de engenharia e trade</span><span>Atualizado em {MOD}</span></p>'
             if tipo == 'guia' else '')
    if tipo == 'guia' and p['eyebrow'].startswith('Blog'):
        autor = (f'<p class="autor"><span>Por <b>75 LAB</b>, time de trade marketing. Revisão de <a href="/sobre.html">Daniel Coimbra e Caique Becker</a>, sócios.</span>'
                 f'<span>Publicado em {data_br(p.get("data", HOJE))} · Atualizado em {MOD}</span></p>')
    provas = ''
    if tipo == 'servico' and lang == 'pt':
        sel = R.cases_da_pagina(p['slug'], PUB)
        if sel:
            itens = ''.join(f'<li><a href="/{c["slug"]}.html"><b>{html.escape(limpa(c["cliente"]))}</b> {html.escape(limpa(c["projeto"]))}</a></li>' for c in sel[:14])
            provas = (f'<h2 id="cases">Cases de {html.escape(R.rotulo(p["slug"]))}</h2>'
                      f'<p>{len(sel)} {"projeto publicado" if len(sel) == 1 else "projetos publicados"} nesta frente, cada um com desafio, solução, execução e resultado esperado.</p>'
                      f'<ul class="lcases">{itens}</ul><p><a class="lk-seta" href="/cases.html">Ver todos os cases →</a></p>')
    meio = f'''
<section class="phero">
  <div class="wrap inner">
    <nav class="crumbs" aria-label="Você está em">{crumbs}</nav>
    <span class="eyebrow">{html.escape(p['eyebrow'])}</span>
    <h1>{inline(p['h1']).replace('<strong>','<em>').replace('</strong>','</em>')}</h1>
    <p>{inline(p['lead'])}</p>
    <div class="acoes"><a class="btn btn--lime" href="{contato}">{u['band_btn']} <span class="arr">→</span></a><a class="btn btn--fio" href="{WHATS}" target="_blank" rel="noopener">{u['whats']} <span class="arr">→</span></a></div>
  </div>
</section>
<section class="artigo">
  <div class="wrap art-grid">
    <article class="art-main">
      <p class="resumo">{inline(p['resumo'])}</p>
      {autor}
      {''.join(secoes)}
      {provas}
      {faq}
      {fontes_html(p.get('fontes'))}
    </article>
    <aside class="art-aside">
      <div class="cta-card"><span class="k">{html.escape(cta['k'])}</span><h3>{html.escape(cta['h'])}</h3><p>{html.escape(cta['p'])}</p>
        <a class="btn btn--lime" href="{WHATS}" target="_blank" rel="noopener">{u['whats']} <span class="arr">→</span></a>
        {'<a class="btn btn--claro" href="/contato.html">Pedir orçamento <span class="arr">→</span></a>' if lang == 'pt' else ''}</div>
      {rel}
    </aside>
  </div>
</section>
<section class="cta-band">
  <div class="wrap">
    <span class="eyebrow">{u['band_k']}</span>
    <h2>{u['band_h']}</h2>
    <a class="btn btn--lg" href="{contato}">{u['band_btn']} <span class="arr">→</span></a>
  </div>
</section>

'''
    destino = os.path.join(RAIZ, p['slug'] + '.html')
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino, 'w', encoding='utf-8').write(topo + absolutiza(meio) + rodape)

    url = f'{SITE}/{p["slug"]}.html'
    ld = []
    if tipo == 'servico':
        ld.append({'@type': 'Service', '@id': url + '#servico', 'name': p['servico'], 'serviceType': p['servico'],
                   'description': p['descricao'], 'provider': {'@id': SITE + '/#org'},
                   'areaServed': {'@type': 'Country', 'name': 'Brasil'}, 'url': url})
    elif tipo == 'case':
        ld.append({'@type': 'CreativeWork', '@id': url + '#case', 'name': p['h1'].replace('**', ''),
                   'description': p['descricao'], 'creator': {'@id': SITE + '/#org'},
                   'about': {'@type': 'Organization', 'name': p['cliente']}, 'image': SITE + p['imagem'],
                   'url': url, 'inLanguage': u['html']})
    elif tipo == 'guia':
        ld.append({'@type': 'BlogPosting' if p['eyebrow'].startswith('Blog') else 'Article', '@id': url + '#artigo', 'headline': p['h1'], 'description': p['descricao'],
                   'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'},
                   'datePublished': p.get('data', HOJE), 'dateModified': '{{mod}}', 'inLanguage': u['html'],
                   'mainEntityOfPage': url, 'image': SITE + p.get('imagem', '/img/og-75lab.jpg'),
                   'citation': [re.sub(r'\*\*|\[|\]\([^)]*\)', '', f) for f in p.get('fontes', [])],
                   'keywords': ', '.join(p.get('palavras_chave', []))})
        if p['eyebrow'].startswith('Blog'):
            ld[-1]['editor'] = [{'@id': SITE + '/sobre.html#daniel-coimbra'}, {'@id': SITE + '/sobre.html#caique-becker'}]
    if p.get('faq'):
        ld.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': re.sub(r'\*\*|\[|\]\([^)]*\)', '', f['q']),
             'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\*\*|\]\([^)]*\)|\[', '', f['a'])}}
            for f in p['faq']]})
    return {'titulo': p['titulo_seo'], 'descricao': p['descricao'], 'prioridade': p.get('prioridade', '0.8'), 'lang': lang,
            'imagem': p.get('imagem_og'), 'tipo': 'article' if tipo in ('case', 'guia') else 'website',
            'ld': ld, 'migalhas': [(n, c or '/' + p['slug'] + '.html') for n, c in migalhas]}


def paginas_traduzidas(extra):
    for lang in ('en', 'es'):
        arq = os.path.join(B, 'conteudo', 'i18n', f'paginas_{lang}.py')
        if not os.path.exists(arq):
            continue
        spec = importlib.util.spec_from_file_location('t' + lang, arq)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        home = dict(m.HOME, slug=f'{lang}/index', migalhas=[], faq=[], relacionados=[])
        extra[f'{lang}/index.html'] = pagina(home, 'home', lang)
        for p in m.PAGINAS:
            tipo = 'case' if 'cliente' in p else 'servico'
            extra[p['slug'] + '.html'] = pagina(p, tipo, lang)
    json.dump(PARES, open(os.path.join(B, 'hreflang.json'), 'w', encoding='utf-8'), indent=1)


def guia_de_json(g):
    secoes = []
    for s in g['secoes']:
        blocos = []
        for b in s['blocos']:
            if 'tabela' in b: blocos.append({'tabela': {'cab': b['tabela']['cab'], 'linhas': b['tabela']['linhas']}})
            else: blocos.append(b)
        secoes.append({'h2': s['h2'], 'blocos': blocos})
    artigo = g.get('tipo') == 'artigo'
    if artigo:
        rel = [('Trade marketing de ponta a ponta', 'trade-marketing.html'), ('FEE mensal de trade', 'fee-de-trade-marketing.html'),
               ('Cases da 75 LAB', 'cases.html'), ('Glossário de trade marketing', 'glossario-trade-marketing.html'), ('Todos os artigos', 'blog.html')]
        mig = [('Blog', '/blog.html'), (g['titulo'].split(':')[0], None)]
    else:
        rel = [('Kit Páscoa 2027 (PDF grátis)', 'kit-pascoa-2027.html'), ('Calculadora de display de PDV', 'calculadora-display-pdv.html'),
               ('Display de PDV', 'display-de-pdv.html'), ('Realidade aumentada para PDV', 'realidade-aumentada-pdv.html'), ('Todos os guias', 'guias.html')]
        mig = [('Guias', '/guias.html'), (g['titulo'].split(':')[0], None)]
    return {'slug': g['slug'], 'titulo_seo': g['titulo_seo'], 'descricao': g['descricao'],
            'eyebrow': ('Blog · ' + g.get('categoria', 'Trade marketing')) if artigo else 'Guia',
            'h1': g['titulo'], 'lead': g['descricao'], 'resumo': g['resumo'], 'secoes': secoes,
            'faq': g.get('faq', []), 'palavras_chave': g.get('palavras_chave', []), 'fontes': g.get('fontes', []),
            'migalhas': mig, 'relacionados': rel, 'imagem': g.get('capa') or '/img/og-75lab.jpg', 'imagem_og': g.get('capa'),
            'prioridade': '0.8' if artigo else '0.7', 'data': g.get('data', HOJE)}


FAQ_GUIAS = [
    ('Os guias da 75 LAB são gratuitos?', 'Sim. Todos os guias, o glossário, a calculadora de display e o Kit Páscoa são abertos e gratuitos, sem cadastro para ler.'),
    ('Quem escreve os guias?', 'O time de engenharia e trade da 75 LAB, a partir de projetos reais de display, ponta de gôndola, enxoval e estande. Cada guia traz a data da última revisão.'),
    ('Posso usar os guias em treinamento interno?', 'Pode. Cite a 75 LAB como fonte e, se precisar de uma versão com a sua marca e os seus produtos, fale com a gente.'),
]


FAQ_BLOG = [
    ('Quem escreve o blog da 75 LAB?', 'O time de trade, engenharia e estratégia da 75 LAB, com revisão dos sócios Daniel Coimbra, que veio da indústria, e Caique Becker, que veio do varejo.'),
    ('De onde vêm os números dos artigos?', 'De pesquisas públicas, com o nome da fonte e o link ao lado de cada número, e da operação da própria 75 LAB, medida no Ariuno. Quando não há fonte confiável, o número não entra.'),
    ('Posso sugerir um tema?', 'Pode. Mande a pergunta pelo contato ou pelo WhatsApp. As dúvidas que mais se repetem viram artigo.'),
]
ORDEM_CAT = ['Conceitos', 'Estratégia', 'Execução', 'Indicadores']


def indice_blog(artigos, guias):
    topo, rodape = molde()
    artigos = sorted(artigos, key=lambda g: (ORDEM_CAT.index(g.get('categoria')) if g.get('categoria') in ORDEM_CAT else 9, g['slug']))

    def card(g, n):
        capa = (f'<img loading="lazy" decoding="async" src="{g["capa"]}" alt="" width="640" height="400">' if g.get('capa') else '')
        return (f'<a class="post" href="/{g["slug"]}.html"><div class="post-capa">{capa}<b>{n:02d}</b></div><div class="post-c"><span class="k">{html.escape(g.get("categoria", "Trade marketing"))}</span>'
                f'<h3>{html.escape(g["titulo"])}</h3><p>{html.escape(g["descricao"])}</p><span class="go">Ler o artigo →</span></div></a>')
    dest = artigos[0] if artigos else None
    cards = ''.join(card(g, i + 1) for i, g in enumerate(artigos))
    chips = ''.join(f'<li>{html.escape(c)} <b>{sum(1 for g in artigos if g.get("categoria") == c)}</b></li>' for c in ORDEM_CAT if any(g.get('categoria') == c for g in artigos))
    lg = ''.join(f'<a class="lcard" href="/{g["slug"]}.html"><span class="k">Guia de PDV</span><h3>{html.escape(g["titulo"].split(":")[0])}</h3>'
                 f'<p>{html.escape(g["resumo"][:150].rsplit(" ", 1)[0])}...</p><span class="go">Ler guia →</span></a>' for g in guias[:6])
    meio = f'''
<section class="phero">
  <div class="wrap inner">
    <nav class="crumbs" aria-label="Você está em"><a href="/">Início</a> / Blog</nav>
    <span class="eyebrow">Blog</span>
    <h1>Trade marketing <em>sem enrolação.</em></h1>
    <p>O que a gente aprendeu na indústria, no varejo e em mais de 500 projetos, escrito para quem cuida de trade no dia a dia. Todo número vem com a fonte.</p>
    <div class="acoes"><a class="btn btn--lime" href="/{dest["slug"] if dest else "guias"}.html">Começar pelo básico <span class="arr">→</span></a><a class="btn btn--fio" href="/glossario-trade-marketing.html">Abrir o glossário <span class="arr">→</span></a></div>
  </div>
</section>
<section class="sec sec--paper" aria-labelledby="h-posts">
  <div class="wrap">
    <div class="sec-cab">
      <div>{M.claq('01', 'Artigos')}<h2 id="h-posts">As perguntas que <em>o trade faz.</em></h2></div>
      <div><p>Cada artigo responde uma pergunta real de busca, com tabela, passo a passo e perguntas frequentes.</p><ul class="muro muro--p">{chips}</ul></div>
    </div>
    <div class="posts">{cards}</div>
  </div>
</section>
<section class="sec sec--white" aria-labelledby="h-guias">
  <div class="wrap">
    <div class="sec-cab">
      <div>{M.claq('02', 'Guias de PDV')}<h2 id="h-guias">Mão na massa: <em>da peça à loja.</em></h2></div>
      <p>Guias técnicos de display, material, ponta de gôndola, enxoval e rastreamento.</p>
    </div>
    <div class="lista-cards">{lg}</div>
    <div class="cta-linha"><a class="btn" href="/guias.html">Ver todos os guias <span class="arr">→</span></a><a class="lk-seta" href="/calculadora-display-pdv.html">Calculadora de display →</a><a class="lk-seta" href="/pesquisa-operacao-pdv.html">Números da operação →</a></div>
  </div>
</section>
{M.faq_html(FAQ_BLOG, 'Sobre o blog')}
{M.chamada()}
'''
    open(os.path.join(RAIZ, 'blog.html'), 'w', encoding='utf-8').write(topo + meio + rodape)
    lista = {'@type': 'Blog', '@id': SITE + '/blog.html#blog', 'name': 'Blog de trade marketing da 75 LAB', 'url': SITE + '/blog.html',
             'publisher': {'@id': SITE + '/#org'}, 'inLanguage': 'pt-BR',
             'blogPost': [{'@type': 'BlogPosting', 'headline': g['titulo'], 'url': f'{SITE}/{g["slug"]}.html', 'datePublished': g.get('data', HOJE)} for g in artigos]}
    return {'titulo': 'Blog de trade marketing · 75 LAB', 'descricao': 'Artigos da 75 LAB sobre trade marketing: conceitos, JBP, calendário promocional, ações no PDV, indicadores, verba e ROI, com fonte em cada número.',
            'prioridade': '0.9', 'migalhas': [('Blog', '/blog.html')], 'ld': [lista, faq_ld(SITE + '/blog.html', FAQ_BLOG)]}


def indice_guias(guias):
    topo, rodape = molde()
    cards = ('<a class="lcard" href="kit-pascoa-2027.html"><span class="k">Kit grátis · Páscoa 2027</span><h3>Kit Páscoa 2027 para trade marketing</h3>'
             '<p>Cronograma reverso até 28/03, briefing da parreira, calculadora de carga e checklist de montagem. PDF para baixar.</p><span class="go">Baixar o kit →</span></a>'
             '<a class="lcard" href="calculadora-display-pdv.html"><span class="k">Ferramenta grátis</span><h3>Calculadora de display de PDV</h3>'
             '<p>Qual material usar, se a prateleira aguenta o produto com a fluência do MDF e a carga do clip strip por gancho.</p><span class="go">Usar a calculadora →</span></a>'
             '<a class="lcard" href="glossario-trade-marketing.html"><span class="k">Glossário</span><h3>Glossário de trade marketing e PDV</h3>'
             '<p>Ponta de gôndola, planograma, enxoval, ruptura, sell-out e mais 60 termos explicados em duas frases.</p><span class="go">Abrir o glossário →</span></a>'
             '<a class="lcard" href="displays-por-categoria.html"><span class="k">Por categoria</span><h3>Display de PDV por categoria de produto</h3>'
             '<p>Chocolate, cerveja, ração, cosméticos, MIP, pilhas e mais: que peça usar, material e cuidado de carga em cada categoria.</p><span class="go">Ver categorias →</span></a>') + ''.join(
        f'<a class="lcard" href="{g["slug"]}.html"><span class="k">Guia</span><h3>{html.escape(g["titulo"])}</h3>'
        f'<p>{html.escape(g["resumo"][:180].rsplit(" ", 1)[0])}...</p><span class="go">Ler guia →</span></a>' for g in guias)
    meio = f'''
<section class="phero">
  <div class="wrap inner">
    <nav class="crumbs" aria-label="Você está em"><a href="/">Início</a> / Guias</nav>
    <span class="eyebrow">Guias</span>
    <h1>Guias práticos de <em>PDV</em>.</h1>
    <p>O que a 75 LAB aprendeu projetando e produzindo PDV para a indústria, escrito para quem toca trade marketing no dia a dia.</p>
  </div>
</section>
<section class="section section--paper">
  <div class="wrap"><div class="lista-cards">{cards}</div></div>
</section>
{M.faq_html(FAQ_GUIAS, 'Sobre os guias')}
{M.chamada()}
'''
    open(os.path.join(RAIZ, 'guias.html'), 'w', encoding='utf-8').write(topo + meio + rodape)
    return {'faq_auto': True, 'titulo': 'Guias práticos de PDV e trade marketing · 75 LAB',
            'descricao': 'Guias da 75 LAB sobre display de PDV, materiais, estabilidade, executivo técnico, realidade aumentada e rastreamento de material de PDV.',
            'prioridade': '0.8', 'migalhas': [('Guias', '/guias.html')], 'ld': []}


def extrair_faq(corpo):
    """Perguntas escritas no HTML (details/summary) viram dados estruturados, sem repetir o texto em outro lugar."""
    limpo = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x)).strip()
    return [(limpo(q), limpo(a)) for q, a in re.findall(r'<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', corpo, flags=re.S)]


def faq_ld(url, itens):
    return {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in itens]}


def fichas(corpo, meta):
    """Marcadores aceitos nas páginas livres: {{faq}} {{chamada}} {{form}} {{fontes}} {{whats}} {{ico:nome}} {{claq:01|Texto}} {{clientes:05|white}} {{videos:07|ink}} {{insta:15|lime}} {{mural}}."""
    faq = [(inline(q), inline(a)) for q, a in meta.get('faq', [])]
    bloco_faq = M.faq_html(faq, meta.get('faq_titulo', 'Perguntas frequentes'), meta.get('faq_apoio', '')) if faq else ''
    fontes = ''
    if meta.get('fontes'):
        fontes = ('<section class="sec sec--papel2" style="padding:44px 0"><div class="wrap"><div class="fontes" style="margin:0;padding:0;background:none"><h2 style="font-family:var(--mono);font-size:12px;letter-spacing:.12em;margin-bottom:10px">FONTES CITADAS NESTA PÁGINA</h2><ol style="list-style:decimal;padding-left:20px;display:grid;gap:6px;font-size:14px">'
                  + ''.join(f'<li>{inline(f)}</li>' for f in meta['fontes']) + '</ol></div></div></section>')
    if faq and '{{faq}}' not in corpo:
        corpo += '\n{{faq}}\n' + ('' if 'class="chamada"' in corpo or '{{chamada}}' in corpo or 'cta-band' in corpo else '{{chamada}}\n')
    if fontes and '{{fontes}}' not in corpo:
        corpo += '\n{{fontes}}\n'
    corpo = corpo.replace('{{faq}}', bloco_faq).replace('{{chamada}}', M.chamada()).replace('{{form}}', M.formulario(meta['slug']))
    corpo = corpo.replace('{{fontes}}', fontes).replace('{{whats}}', M.whats())
    corpo = re.sub(r'\{\{clientes(?::([^|}]*)\|([^}]*))?\}\}', lambda m: M.mural_clientes(m.group(1) or '05', m.group(2) or 'white'), corpo)
    corpo = re.sub(r'\{\{videos(?::([^|}]*)\|([^}]*))?\}\}', lambda m: M.videos(m.group(1) or '07', m.group(2) or 'ink'), corpo)
    corpo = re.sub(r'\{\{insta(?::([^|}]*)\|([^}]*))?\}\}', lambda m: M.instagram(m.group(1) or '15', m.group(2) or 'lime'), corpo)
    corpo = corpo.replace('{{mural}}', M.mural_abertura())
    corpo = re.sub(r'\{\{ico:([a-z]+)\}\}', lambda m: M.ico(m.group(1)), corpo)
    corpo = re.sub(r'\{\{claq:([^|}]+)\|([^}]+)\}\}', lambda m: M.claq(m.group(1), m.group(2)), corpo)
    corpo = re.sub(r'\{\{chamada:([^|}]+)\|([^}]+)\}\}', lambda m: M.chamada(m.group(1), m.group(2)), corpo)
    return corpo


def main():
    extra = {}
    pub, ras, erros = carregar_cases()
    PUB[:] = pub
    serv = carregar('servicos')
    for p in serv.PAGINAS:
        extra[p['slug'] + '.html'] = pagina(p, 'servico')
    for p in carregar('segmentos').PAGINAS:
        extra[p['slug'] + '.html'] = pagina(p, 'servico')
    cases = carregar('cases')
    for p in cases.PAGINAS:
        extra[p['slug'] + '.html'] = pagina(p, 'case')
    guias = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(B, 'conteudo', 'guias', '*.json')))]
    for g in guias:
        extra[g['slug'] + '.html'] = pagina(guia_de_json(g), 'guia')
    artigos = [g for g in guias if g.get('tipo') == 'artigo']
    guias = [g for g in guias if g.get('tipo') != 'artigo']
    extra['guias.html'] = indice_guias(guias)
    extra['blog.html'] = indice_blog(artigos, guias)
    paginas_traduzidas(extra)
    topo, rodape = molde()

    # cases em cenas: _build/conteudo/cases-json/*.json
    for i, c in enumerate(pub):
        miolo, reg = case_cinema(c, pub[i - 1] if i else None, pub[i + 1] if i + 1 < len(pub) else None)
        open(os.path.join(RAIZ, c['slug'] + '.html'), 'w', encoding='utf-8').write(M.topo('pt') + miolo + rodape)
        extra[c['slug'] + '.html'] = reg
    pasta_ras = os.path.join(B, 'rascunhos')
    os.makedirs(pasta_ras, exist_ok=True)
    for velho in glob.glob(os.path.join(pasta_ras, '*.html')):
        os.remove(velho)
    for c in ras:
        miolo, _ = case_cinema(c, rascunho=True)
        t = M.topo('pt').replace('<!-- seo:inicio -->\n<!-- seo:fim -->', f'<title>RASCUNHO · {html.escape(c["cliente"])}</title>\n<meta name="robots" content="noindex, nofollow">')
        open(os.path.join(pasta_ras, c['slug'] + '.html'), 'w', encoding='utf-8').write(t + miolo + rodape)
    # índice local dos rascunhos, para o dono revisar e liberar (a pasta _build é bloqueada no servidor)
    linhas = ''.join(
        f'<tr><td><a href="/_build/rascunhos/{c["slug"]}.html">{html.escape(c["cliente"])}</a></td><td>{html.escape(c["projeto"])}</td>'
        f'<td>{html.escape(c.get("status", ""))}</td><td>{html.escape(c.get("motivo_publicar", ""))}</td></tr>' for c in ras)
    idx = (M.topo('pt').replace('<!-- seo:inicio -->\n<!-- seo:fim -->', '<title>Rascunhos de cases · uso interno</title>\n<meta name="robots" content="noindex, nofollow">')
           + f'<section class="sec sec--paper"><div class="wrap"><h1 style="font-size:clamp(40px,6vw,90px)">Rascunhos de cases</h1>'
             f'<p class="txt-g" style="margin:14px 0 26px">{len(ras)} páginas prontas e fora do ar. Para publicar uma, troque "publicar" para true no JSON em _build/conteudo/cases-json e rode o gerador.</p>'
             f'<div class="tabela"><table><thead><tr><th>Cliente</th><th>Projeto</th><th>Situação</th><th>Por que está fora do ar</th></tr></thead><tbody>{linhas}</tbody></table></div></div></section>' + rodape)
    open(os.path.join(pasta_ras, 'index.html'), 'w', encoding='utf-8').write(idx)
    corpo, reg = portfolio(pub)
    open(os.path.join(RAIZ, 'cases.html'), 'w', encoding='utf-8').write(topo + corpo + rodape)
    extra['cases.html'] = reg

    # páginas livres: _build/conteudo/livres/*.html, 1ª linha = <!--{json com slug, titulo, descricao, prioridade, migalhas, faq, fontes}-->
    for arq in sorted(glob.glob(os.path.join(B, 'conteudo', 'livres', '*.html'))):
        t = open(arq, encoding='utf-8').read()
        meta = json.loads(t[t.index('<!--') + 4:t.index('-->')])
        corpo = absolutiza(fichas(t[t.index('-->') + 3:], meta).replace('<!--CASES_ROLO-->', rolo(pub)).replace('<!--N_TRAB-->', str(len(pub) + 2 + len(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conteudo', 'portfolio.json'), encoding='utf-8'))))))
        open(os.path.join(RAIZ, meta['slug'] + '.html'), 'w', encoding='utf-8').write(M.topo('pt', meta.get('cor')) + '\n' + corpo + '\n' + rodape)
        ld = list(meta.get('ld', []))
        url = f'{SITE}/' + ('' if meta['slug'] == 'index' else meta['slug'] + '.html')
        perguntas = extrair_faq(corpo)
        if perguntas and not any(x.get('@type') == 'FAQPage' for x in ld):
            ld.append(faq_ld(url, perguntas))
        extra[meta['slug'] + '.html'] = {'titulo': meta['titulo'], 'descricao': meta['descricao'], 'tipo': meta.get('tipo', 'website'),
                                         'prioridade': meta.get('prioridade', '0.6'), 'migalhas': meta.get('migalhas', []), 'ld': ld,
                                         'imagem': meta.get('imagem'), 'noindex': meta.get('noindex', False)}
    if extra.get('guias.html', {}).pop('faq_auto', None):
        extra['guias.html']['ld'] = [faq_ld(SITE + '/guias.html', FAQ_GUIAS)]

    # travas de qualidade: sem travessão, um h1 por página e FAQ em toda página de conteúdo
    avisos = []
    for arq in extra:
        t = open(os.path.join(RAIZ, arq), encoding='utf-8').read()
        corpo = t[t.index('<main'):t.index('</main>')]
        if '—' in corpo or '–' in corpo:
            sys.exit(f'travessão em {arq}: corrija o conteúdo')
        if len(re.findall(r'<h1[ >]', corpo)) != 1:
            sys.exit(f'{arq}: precisa de exatamente um h1')
        if '<details' not in corpo and not arq.startswith(('en/', 'es/')) and arq not in ('links.html',) and not extra[arq].get('noindex'):
            avisos.append(arq)
        extra[arq]['precisa_3d'] = 'data-mv' in corpo
    json.dump(extra, open(os.path.join(B, 'paginas_extra.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'ok: {len(extra)} páginas geradas · {len(pub)} cases em cenas · {len(ras)} rascunhos em _build/rascunhos/')
    for x in erros: print('  case recusado:', x)
    if avisos: print('  sem FAQ:', ', '.join(avisos))


if __name__ == '__main__':
    main()
