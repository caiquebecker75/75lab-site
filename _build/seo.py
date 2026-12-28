"""SEO da 75 LAB: aplica título, descrição, canonical, prévia de link (Open Graph) e dados
estruturados (schema.org) em todas as páginas listadas em PAGINAS, e gera sitemap.xml.

Uso, na raiz do repositório:  python3 _build/seo.py
É idempotente: o bloco gerado fica entre <!-- seo:inicio --> e <!-- seo:fim -->.
Página nova = acrescentar uma entrada em PAGINAS (ou em _build/paginas_extra.json) e rodar de novo.
"""
import html, json, os, re, sys, datetime
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datas as D

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://75lab.com.br'
OG_PADRAO = SITE + '/img/og-75lab.jpg'
HOJE = datetime.date.today().isoformat()

# ---------- folha de fatos oficial (a mesma em todo lugar) ----------
FATOS = {
    'nome': '75 LAB',
    'razao': '75 LAB ESTRATÉGIA, DESIGN E PRODUÇÃO LTDA',
    'cnpj': '55.470.982/0001-77',
    'fundacao': '2024',
    'email': 'contato@75lab.com.br',
    'telefone': '+55-11-98676-5634',
    'descricao': ('Agência de trade marketing em São Paulo, fundada por quem veio da indústria e do varejo. '
                  'Planeja, desenha, produz e comprova o trade da marca: plano e calendário, JBP, gôndola, '
                  'materiais de PDV, displays, enxovais e estandes, com teste em '
                  'realidade aumentada antes de produzir e rastreamento do material depois de instalado. '
                  'O grupo também opera a Ariuno (plataforma de gestão de operação), a Códice (display por '
                  'assinatura) e o TRATO (plataforma de JBP entre indústria e varejo).'),
    'endereco': {
        '@type': 'PostalAddress',
        'streetAddress': 'Av. das Nações Unidas, 12.901, Torre Norte (CENU)',
        'addressLocality': 'São Paulo', 'addressRegion': 'SP',
        'postalCode': '04578-910', 'addressCountry': 'BR'},
    'redes': ['https://www.instagram.com/setecincolab/', 'https://www.linkedin.com/company/75lab'],
}
# o que já saiu sobre a 75 LAB em veículo de terceiros (a mesma lista da página /midia.html)
IMPRENSA = [
    ('Propmark', 'Criamos o que gostaríamos de ter tido como clientes', 'https://propmark.com.br/artigos/criamos-o-que-gostariamos-de-ter-tido-como-clientes/', 'Daniel Coimbra', None),
    ('Giro News', 'A loja me ensinou o que nenhuma apresentação ensinava', 'https://gironews.com/opinioes/a-loja-me-ensinou-o-que-nenhuma-apresentacao-ensinava/', 'Caique Becker', '2026-06-26'),
    ('ABC da Comunicação', '75 LAB se torna mantenedora da ABCCOM', 'https://www.abcdacomunicacao.com.br/75-lab-se-torna-mantenedora-da-abccom-e-leva-o-trade-marketing-para-a-comunidade/', None, '2026-09-29'),
    ('ABC da Comunicação', '75 LAB lança site com guias de PDV e abre a pesquisa Raio-X do PDV 2027', 'https://www.abcdacomunicacao.com.br/75-lab-lanca-site-com-guias-de-pdv-e-abre-a-pesquisa-raio-x-do-pdv-2027/', None, '2026-11-17'),
]
SOCIOS = [
    {'@type': 'Person', '@id': SITE + '/sobre.html#daniel-coimbra', 'name': 'Daniel Coimbra', 'jobTitle': 'Cofundador e CEO',
     'description': 'Cofundador e CEO da 75 LAB. Veio da indústria.', 'url': SITE + '/sobre.html',
     'worksFor': {'@id': SITE + '/#org'}, 'knowsAbout': ['trade marketing', 'indústria de bens de consumo', 'ponto de venda']},
    {'@type': 'Person', '@id': SITE + '/sobre.html#caique-becker', 'name': 'Caique Becker', 'jobTitle': 'Cofundador e Head de Trade',
     'description': 'Cofundador e Head de Trade da 75 LAB. Veio do varejo.', 'url': SITE + '/sobre.html',
     'worksFor': {'@id': SITE + '/#org'}, 'knowsAbout': ['trade marketing', 'varejo', 'execução no ponto de venda'],
     'sameAs': ['https://www.linkedin.com/in/caiquebecker/']},
]
SERVICOS_LD = [('Trade marketing de ponta a ponta', '/trade-marketing.html'), ('FEE mensal de trade marketing', '/fee-de-trade-marketing.html'),
               ('Display de PDV', '/display-de-pdv.html'), ('Ilha e ponta de gôndola', '/ilha-e-ponta-de-gondola.html'),
               ('Enxoval de PDV', '/enxoval-de-pdv.html'), ('Estandes', '/estandes.html'),
               ('Realidade aumentada para PDV', '/realidade-aumentada-pdv.html'), ('Rastreamento de material de PDV', '/rastreamento-material-pdv.html'),
               ('Conteúdo rico para e-commerce', '/conteudo-rico-ecommerce.html')]

ORG = {
    '@type': ['Organization', 'ProfessionalService'],
    '@id': SITE + '/#org',
    'name': FATOS['nome'],
    'legalName': FATOS['razao'],
    'alternateName': ['75LAB', 'Sete Cinco Lab'],
    'url': SITE + '/',
    'logo': SITE + '/img/logo-wordmark-black.png',
    'image': OG_PADRAO,
    'description': FATOS['descricao'],
    'slogan': 'Ideia boa é a que acontece',
    'foundingDate': FATOS['fundacao'],
    'taxID': FATOS['cnpj'],
    'email': FATOS['email'],
    'telephone': FATOS['telefone'],
    'address': FATOS['endereco'],
    'areaServed': {'@type': 'Country', 'name': 'Brasil'},
    'founder': SOCIOS,
    'memberOf': {'@type': 'Organization', 'name': 'ABCCOM', 'alternateName': 'ABC da Comunicação',
                 'url': 'https://www.abcdacomunicacao.com.br/'},
    'subjectOf': [dict({'@type': 'Article', 'headline': t, 'url': u, 'publisher': {'@type': 'Organization', 'name': v}},
                       **({'author': {'@type': 'Person', 'name': a}} if a else {}), **({'datePublished': d} if d else {}))
                  for v, t, u, a, d in IMPRENSA],
    'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Serviços da 75 LAB', 'itemListElement': [
        {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n, 'url': SITE + c}} for n, c in SERVICOS_LD]},
    'sameAs': FATOS['redes'],
    'contactPoint': {'@type': 'ContactPoint', 'contactType': 'sales', 'telephone': FATOS['telefone'],
                     'email': FATOS['email'], 'availableLanguage': ['pt-BR', 'en', 'es'], 'areaServed': 'BR'},
    'brand': [
        {'@type': 'Brand', 'name': 'Ariuno', 'description': 'Plataforma de gestão de operação criada e usada pela 75 LAB',
         'url': SITE + '/ariuno-plataforma-de-gestao.html', 'sameAs': ['https://conheca.ariuno.com.br']},
        {'@type': 'Brand', 'name': 'Códice', 'description': 'Display por assinatura e mídia de loja, operado pela 75 LAB com fabricação NEOBAND',
         'url': SITE + '/codice-display-por-assinatura.html'},
        {'@type': 'Brand', 'name': 'TRATO', 'description': 'Plataforma de JBP: indústria e varejo no mesmo plano',
         'url': SITE + '/trato-plataforma-de-jbp.html'},
        {'@type': 'Brand', 'name': 'ClickLab', 'description': 'Conteúdo rico para página de produto no e-commerce',
         'url': SITE + '/conteudo-rico-ecommerce.html'},
    ],
    'knowsAbout': ['plano conjunto de negócios (JBP)', 'display por assinatura', 'gestão de operação de agência',
                   'trade marketing', 'material de ponto de venda', 'display de PDV',
                   'ponta de gôndola', 'ilha promocional', 'enxoval de PDV', 'estande',
                   'realidade aumentada no PDV', 'rastreamento de material de PDV',
                   'conteúdo rico para e-commerce'],
}
SITE_LD = {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': '75 LAB',
           'inLanguage': 'pt-BR', 'publisher': {'@id': SITE + '/#org'}}

# ---------- páginas ----------
# arquivo: (caminho canônico, título, descrição, prioridade no sitemap)
PAGINAS = {}  # as páginas fixas agora nascem em _build/conteudo/livres/ e chegam pelo paginas_extra.json
EXTRA = os.path.join(RAIZ, '_build', 'paginas_extra.json')
SEM_SITEMAP = {'404.html'}


def carregar_extra():
    """Páginas geradas (serviços, cases, guias) registram-se aqui:
    {"arquivo.html": {"titulo":..., "descricao":..., "prioridade":"0.8", "imagem": "/img/x.jpg",
                      "tipo": "article", "ld": [ {...schema extra...} ], "migalhas": [["Soluções","/solucoes.html"]]}}"""
    if not os.path.exists(EXTRA):
        return {}
    return json.load(open(EXTRA, encoding='utf-8'))


LOCAIS = {'pt': ('pt-BR', 'pt_BR'), 'en': ('en', 'en_US'), 'es': ('es', 'es_ES')}
HREFLANG = os.path.join(RAIZ, '_build', 'hreflang.json')


def alternativos(caminho):
    if not os.path.exists(HREFLANG):
        return []
    for grupo in json.load(open(HREFLANG, encoding='utf-8')):
        if caminho in grupo.values():
            linhas = [f'<link rel="alternate" hreflang="{LOCAIS[l][0]}" href="{SITE}{c}">' for l, c in grupo.items()]
            linhas.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}{grupo["pt"]}">')
            return linhas
    return []


def bloco(arquivo, caminho, titulo, desc, imagem=OG_PADRAO, tipo='website', ld_extra=None, migalhas=None, lang='pt', noindex=False, mod=HOJE):
    url = SITE + caminho
    e = lambda s: html.escape(s, quote=True)
    pagina = {'@type': 'WebPage', '@id': url + '#pagina', 'url': url, 'name': titulo,
              'description': desc, 'inLanguage': LOCAIS[lang][0], 'isPartOf': {'@id': SITE + '/#site'},
              'about': {'@id': SITE + '/#org'}, 'primaryImageOfPage': imagem, 'dateModified': mod}
    grafo = [ORG, SITE_LD, pagina]
    if migalhas:
        itens = [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': SITE + '/'}]
        for i, (nome, cam) in enumerate(migalhas, start=2):
            itens.append({'@type': 'ListItem', 'position': i, 'name': nome, 'item': SITE + cam})
        grafo.append({'@type': 'BreadcrumbList', 'itemListElement': itens})
    grafo += ld_extra or []
    ld = json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False,
                    separators=(',', ':')).replace('</', '<\\/').replace('{{mod}}', mod)
    return '\n'.join([
        '<!-- seo:inicio (gerado por _build/seo.py; não editar à mão) -->',
        f'<title>{e(titulo)}</title>',
        f'<meta name="description" content="{e(desc)}">',
        f'<link rel="canonical" href="{url}">',
        '<meta name="robots" content="noindex, follow">' if noindex else
        '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">',
        f'<meta property="og:locale" content="{LOCAIS[lang][1]}">',
        *alternativos(caminho),
        f'<meta property="og:type" content="{tipo}">',
        '<meta property="og:site_name" content="75 LAB">',
        f'<meta property="og:title" content="{e(titulo)}">',
        f'<meta property="og:description" content="{e(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{imagem}">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{e(titulo)}">',
        f'<meta name="twitter:description" content="{e(desc)}">',
        f'<meta name="twitter:image" content="{imagem}">',
        *([f'<meta property="article:modified_time" content="{mod}">'] if tipo == 'article' else []),
        f'<script type="application/ld+json">{ld}</script>',
        '<!-- seo:fim -->'])


def data_br(iso):
    a, m, d = iso.split('-'); return f'{d}/{m}/{a}'


def aplicar(arquivo, novo, mod):
    p = os.path.join(RAIZ, arquivo)
    h = open(p, encoding='utf-8').read()
    h = re.sub(r'<time class="mod"[^>]*>.*?</time>', f'<time class="mod" datetime="{mod}">{data_br(mod)}</time>', h, flags=re.S)
    if '<!-- seo:inicio' in h:
        h = re.sub(r'<!-- seo:inicio.*?<!-- seo:fim -->', lambda m: novo, h, flags=re.S)
    else:
        h = re.sub(r'\s*<title>.*?</title>', '', h, count=1, flags=re.S)
        h = re.sub(r'\s*<meta name="description"[^>]*>', '', h, count=1)
        h = re.sub(r'(<meta name="viewport"[^>]*>)', lambda m: m.group(1) + '\n' + novo, h, count=1)
    open(p, 'w', encoding='utf-8').write(h)


ROBOS_IA = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'anthropic-ai',
            'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'GoogleOther', 'Applebot', 'Applebot-Extended', 'bingbot',
            'Amazonbot', 'meta-externalagent', 'meta-externalfetcher', 'FacebookBot', 'CCBot', 'cohere-ai', 'MistralAI-User',
            'DuckAssistBot', 'YouBot', 'Bytespider', 'PetalBot', 'Diffbot', 'Timpibot', 'Kagibot', 'PhindBot', 'AI2Bot']


def robots():
    l = ['# 75 LAB · todo o site é aberto para busca e para os robôs de IA: queremos ser lidos e citados.',
         'User-agent: *', 'Allow: /', 'Disallow: /_build/', '']
    for r in ROBOS_IA:
        l += [f'User-agent: {r}', 'Allow: /', '']
    l += [f'Sitemap: {SITE}/sitemap.xml', '', f'# Resumo do site para modelos de linguagem: {SITE}/llms.txt',
          f'# Conteúdo completo em texto, em um arquivo só: {SITE}/llms-full.txt']
    open(os.path.join(RAIZ, 'robots.txt'), 'w', encoding='utf-8').write('\n'.join(l) + '\n')


# páginas de marcas que o dono pediu para não divulgar: ficam fora do índice, do mapa do site e dos resumos
VETADAS_ARQ = ('savencia', 'semp-split')
VETADAS_TXT = ('savencia', 'polenghi', 'polenguinho', 'frescatino', 'split hw', 'pokémon', 'pokemon')


class _Texto(HTMLParser):
    """Miolo da página em texto simples com títulos, listas e tabelas, para o llms-full.txt."""
    PULA = {'script', 'style', 'svg', 'form', 'nav', 'button', 'figure', 'video', 'model-viewer', 'aside', 'iframe', 'select', 'template', 'noscript'}
    PULA_CL = re.compile(r'\b(cta-band|chamada|acoes|kfaixa|crumbs|kprog|rolar|kprox|logos-faixa|logos-corre|mural|rolo|cta-card|demo|autor|eyebrow|claq|filtros|kviz)\b')
    VAZIA = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'track', 'wbr', 'col', 'embed'}
    TIT = {'h1': '### ', 'h2': '### ', 'h3': '#### ', 'h4': '#### '}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.o, self.pilha, self.pulando = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.VAZIA:
            if tag == 'br' and not self.pulando: self.o.append(' ')
            return
        a = dict(attrs)
        pula = tag in self.PULA or a.get('aria-hidden') == 'true' or bool(self.PULA_CL.search(a.get('class') or ''))
        self.pilha.append((tag, pula)); self.pulando += pula
        if self.pulando: return
        if tag in self.TIT: self.o.append('\n\n' + self.TIT[tag])
        elif tag in ('p', 'div', 'section', 'dt', 'dd', 'blockquote', 'details', 'table'): self.o.append('\n')
        elif tag == 'li': self.o.append('\n- ')
        elif tag == 'tr': self.o.append('\n| ')
        elif tag == 'summary': self.o.append('\n**')

    def handle_endtag(self, tag):
        for k in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[k][0] == tag:
                for _, pula in self.pilha[k:]: self.pulando -= pula
                del self.pilha[k:]
                break
        else:
            return
        if self.pulando: return
        if tag in ('td', 'th'): self.o.append(' | ')
        elif tag == 'summary': self.o.append('** ')
        elif tag in self.TIT or tag in ('p', 'div', 'li', 'tr', 'section', 'dd', 'blockquote'): self.o.append('\n')
        else: self.o.append(' ')

    def handle_data(self, d):
        if not self.pulando: self.o.append(d.replace('\n', ' '))


def texto_da_pagina(arquivo):
    h = open(os.path.join(RAIZ, arquivo), encoding='utf-8').read()
    m = re.search(r'<main.*?</main>', h, flags=re.S)
    p = _Texto(); p.feed(m.group(0) if m else ''); t = ''.join(p.o)
    t = re.sub(r'[ \t\xa0]+', ' ', t)
    t = re.sub(r' *\n *', '\n', t)
    linhas = [l.strip() for l in t.split('\n')]
    veto = re.compile(r'savencia|polengh|frescatino|pok[eé]mon|split hw|\bsemp\b', re.I)
    linhas = [l for l in linhas if not veto.search(l)]
    linhas = [l for l in linhas if l not in ('-', '|', '→') and not re.fullmatch(r'[#\- |→*]*', l)]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(('\n' + l) if l.startswith('#') else l for l in linhas)).strip()


def llms(extra, datas):
    """llms.txt: o site em uma página, para quem responde perguntas com IA. llms-full.txt: o texto das páginas."""
    pt = {a: c for a, c in extra.items() if c.get('lang', 'pt') == 'pt' and not c.get('noindex') and a not in SEM_SITEMAP
          and not any(v in (c['titulo'] + ' ' + c['descricao']).lower() for v in VETADAS_TXT)}
    blog = lambda a: a == 'blog.html' or ((extra.get(a) or {}).get('migalhas') or [['']])[0][0] == 'Blog'
    grupos = [('Grupo 75 LAB', lambda a: a in ('grupo.html', 'ariuno-plataforma-de-gestao.html', 'codice-display-por-assinatura.html', 'trato-plataforma-de-jbp.html')),
              ('Serviços', lambda a: a in ('trade-marketing.html', 'fee-de-trade-marketing.html', 'solucoes.html', 'display-de-pdv.html', 'ilha-e-ponta-de-gondola.html', 'enxoval-de-pdv.html', 'estandes.html', 'realidade-aumentada-pdv.html', 'rastreamento-material-pdv.html', 'conteudo-rico-ecommerce.html')),
              ('Por segmento', lambda a: a.startswith('pdv-para-')),
              ('Pesquisa e dados próprios', lambda a: a in ('pesquisa-operacao-pdv.html', 'raio-x-pdv.html')),
              ('Blog de trade marketing', blog),
              ('Guias', lambda a: a.startswith('guia')),
              ('Ferramentas e referência', lambda a: a in ('calculadora-display-pdv.html', 'glossario-trade-marketing.html', 'kit-pascoa-2027.html', 'displays-por-categoria.html') or a.startswith('display-para-')),
              ('Institucional', lambda a: a in ('sobre.html', 'midia.html', 'imprensa.html', 'contato.html', 'cafe-de-trade.html'))]
    cases = [(a, c) for a, c in pt.items() if a.startswith('case-')]
    curto = lambda c: c['titulo'].replace(' · 75 LAB', '')
    resumo = ('> Agência de trade marketing em São Paulo, fundada por quem veio da indústria e do varejo. Planeja, desenha, produz e comprova o trade da marca: '
              'plano e calendário, JBP, gôndola, materiais de PDV, displays, ilhas, pontas de gôndola, enxovais e estandes, com teste em realidade aumentada antes '
              'de produzir e rastreamento do material por QR depois de instalado. Posicionamento: PDV comprovado. Assinatura: ideia boa é a que acontece. O grupo '
              'também opera a Ariuno (plataforma de gestão de operação), a Códice (display por assinatura e mídia de loja) e o TRATO (plataforma de JBP entre indústria e varejo).')
    fatos = ['Fatos:',
             f"- Razão social: {FATOS['razao']}, CNPJ {FATOS['cnpj']}, fundada em {FATOS['fundacao']}.",
             '- Sócios: Daniel Coimbra (cofundador e CEO, veio da indústria) e Caique Becker (cofundador e Head de Trade, veio do varejo).',
             '- Endereço: CENU, Torre Norte, Av. das Nações Unidas, 12.901, Brooklin, São Paulo, SP, 04578-910. Atende o Brasil todo.',
             f"- Contato: {FATOS['email']}, WhatsApp +55 11 98676-5634, {SITE}/contato.html. Atendimento em português, inglês e espanhol.",
             '- Redes: https://www.instagram.com/setecincolab/ e https://www.linkedin.com/company/75lab',
             '- Modelo comercial: projetos com escopo, prazo e preço fechados, ou FEE mensal por franquia de horas de squad, em sete pacotes, por 12 meses e sem fidelidade.',
             '- Números da operação (Ariuno, 28/10/2025 a 27/10/2026): 1.811 entregas concluídas, 513 jobs de ponta a ponta, 94 clientes com demanda.',
             '- Prazo mediano na mesma base: 8 dias úteis nas entregas de baixa complexidade e 41 dias úteis nas de alta complexidade, como estande e enxoval completo.',
             f'- Cases publicados no site: {len(cases)}, cada um com desafio, solução, execução e resultado esperado.',
             '- Marcas do grupo: Ariuno (gestão de operação, https://conheca.ariuno.com.br), Códice (display por assinatura), TRATO (plataforma de JBP), ClickLab (conteúdo rico para e-commerce).',
             '- Associação: mantenedora da ABCCOM (ABC da Comunicação) desde 2026.',
             '- Na imprensa: ' + '; '.join(f'{v}, "{t}"' + (f', {data_br(d)}' if d else '') + f' ({u})' for v, t, u, a, d in IMPRENSA) + '.',
             f'- Como citar os dados próprios: 75 LAB. Números da operação de PDV, 2026. {SITE}/pesquisa-operacao-pdv.html']
    perguntas = []
    for x in (extra.get('index.html') or {}).get('ld', []):
        if x.get('@type') == 'FAQPage':
            perguntas = [(q['name'], q['acceptedAnswer']['text']) for q in x['mainEntity']]
    l = ['# 75 LAB', '', resumo, '', *fatos, '',
         f'O texto completo das páginas, em um arquivo só, está em {SITE}/llms-full.txt', '']
    if perguntas:
        l += ['## Perguntas e respostas', '']
        for q, a in perguntas:
            l += [f'**{q}** {a}', '']
    usados = set()
    ordem_full = []
    for nome, f in grupos:
        itens = [(a, c) for a, c in pt.items() if f(a) and a not in usados and not a.startswith('case-')]
        if not itens: continue
        l.append(f'## {nome}')
        for a, c in itens:
            usados.add(a); ordem_full.append((nome, a, c))
            l.append(f"- [{curto(c)}]({SITE}/{a}): {c['descricao']}")
        l.append('')
    l += [f'## Cases ({len(cases)} projetos publicados)',
          f"- [Todos os cases, com busca e filtro por tipo]({SITE}/cases.html): {pt['cases.html']['descricao']}"]
    l += [f'- [{curto(c)}]({SITE}/{a})' for a, c in cases]
    open(os.path.join(RAIZ, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(l) + '\n')

    # texto completo
    f = ['# 75 LAB: conteúdo completo do site', '', resumo, '',
         f'Este arquivo reúne o texto das páginas de {SITE} para leitura por modelos de linguagem. O índice com links fica em {SITE}/llms.txt. '
         'Cada bloco traz o endereço da página de origem e a data da última alteração.', '', *fatos, '']
    grupo_atual = None
    for nome, a, c in [('Início', 'index.html', pt['index.html'])] + ordem_full:
        if nome != grupo_atual:
            f += ['', f'# {nome}', '']; grupo_atual = nome
        url = SITE + '/' + ('' if a == 'index.html' else a)
        f += [f'## {curto(c)}', f'Página: {url}', f'Atualizada em: {data_br(datas.get(a, HOJE))}', '', texto_da_pagina(a), '', '---', '']
    f += ['', '# Cases', '', f'Lista dos {len(cases)} cases publicados. A página de cada um traz desafio, solução, execução, resultado esperado e imagens.', '']
    for a, c in cases:
        f.append(f"- {curto(c)}. {c['descricao']} {SITE}/{a}")
    open(os.path.join(RAIZ, 'llms-full.txt'), 'w', encoding='utf-8').write('\n'.join(f) + '\n')


def main():
    todas = []
    extra = carregar_extra()
    grupos_lang = json.load(open(HREFLANG, encoding='utf-8')) if os.path.exists(HREFLANG) else []
    ordem = ['index.html', 'solucoes.html', 'cases.html', 'grupo.html', 'sobre.html', 'contato.html']
    datas = {}
    for arq in ordem + [a for a in extra if a not in ordem]:
        if arq not in extra: continue
        c = extra[arq]
        if any(v in arq for v in VETADAS_ARQ):
            c['noindex'] = True
        cam = '/' + (arq[:-len('index.html')] if arq.endswith('index.html') else arq)
        img = SITE + c['imagem'] if c.get('imagem') else OG_PADRAO
        mod = datas[arq] = D.data(arq, open(os.path.join(RAIZ, arq), encoding='utf-8').read())
        aplicar(arq, bloco(arq, cam, c['titulo'], c['descricao'], img, c.get('tipo', 'website'),
                           c.get('ld'), c.get('migalhas'), c.get('lang', 'pt'), c.get('noindex', False), mod), mod)
        if not c.get('noindex') and arq not in SEM_SITEMAP:
            todas.append((cam, c.get('prioridade', '0.7'), mod, img if c.get('imagem') else None))
    D.salvar()
    # títulos e descrições únicos em todo o site
    for campo in ('titulo', 'descricao'):
        vistos = {}
        for a, c in extra.items():
            if c.get('noindex'): continue
            if c[campo] in vistos:
                raise SystemExit(f'{campo} repetido em {a} e {vistos[c[campo]]}')
            vistos[c[campo]] = a
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    no_mapa = {cam for cam, *_ in todas}
    for cam, prio, mod, img in todas:
        extras = ''
        for g in grupos_lang:
            if cam in g.values() and all(v in no_mapa for v in g.values()):
                extras += ''.join(f'<xhtml:link rel="alternate" hreflang="{LOCAIS[lg][0]}" href="{SITE}{c2}"/>' for lg, c2 in g.items())
                extras += f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{g["pt"]}"/>'
        if img:
            extras += f'<image:image><image:loc>{html.escape(img)}</image:loc></image:image>'
        linhas.append(f'  <url><loc>{SITE}{cam}</loc><lastmod>{mod}</lastmod><priority>{prio}</priority>{extras}</url>')
    linhas.append('</urlset>')
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
    robots()
    llms(extra, datas)
    longos = [(a, len(c['titulo'])) for a, c in extra.items() if len(c['titulo']) > 62]
    curtas = [(a, len(c['descricao'])) for a, c in extra.items() if not 110 <= len(c['descricao']) <= 170 and not c.get('noindex')]
    mudou = sorted(a for a, d in datas.items() if d == HOJE)
    print(f'ok: {len(todas)} páginas no sitemap, robots.txt, llms.txt e llms-full.txt gerados')
    print(f'  páginas com mudança de conteúdo hoje: {len(mudou)}')
    if longos: print('  títulos acima de 62 caracteres:', longos)
    if curtas: print('  descrições fora de 110 a 170 caracteres:', curtas)


if __name__ == '__main__':
    main()
