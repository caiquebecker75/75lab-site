"""SEO da 75 LAB: aplica título, descrição, canonical, prévia de link (Open Graph) e dados
estruturados (schema.org) em todas as páginas listadas em PAGINAS, e gera sitemap.xml.

Uso, na raiz do repositório:  python3 _build/seo.py
É idempotente: o bloco gerado fica entre <!-- seo:inicio --> e <!-- seo:fim -->.
Página nova = acrescentar uma entrada em PAGINAS (ou em _build/paginas_extra.json) e rodar de novo.
"""
import html, json, os, re, datetime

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
    'founder': [
        {'@type': 'Person', 'name': 'Caique Becker', 'jobTitle': 'Cofundador e Head de Trade',
         'sameAs': ['https://www.linkedin.com/in/caiquebecker/']},
        {'@type': 'Person', 'name': 'Daniel Coimbra', 'jobTitle': 'Cofundador e CEO'},
    ],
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


def bloco(arquivo, caminho, titulo, desc, imagem=OG_PADRAO, tipo='website', ld_extra=None, migalhas=None, lang='pt', noindex=False):
    url = SITE + caminho
    e = lambda s: html.escape(s, quote=True)
    pagina = {'@type': 'WebPage', '@id': url + '#pagina', 'url': url, 'name': titulo,
              'description': desc, 'inLanguage': LOCAIS[lang][0], 'isPartOf': {'@id': SITE + '/#site'},
              'about': {'@id': SITE + '/#org'}, 'primaryImageOfPage': imagem, 'dateModified': HOJE}
    grafo = [ORG, SITE_LD, pagina]
    if migalhas:
        itens = [{'@type': 'ListItem', 'position': 1, 'name': 'Início', 'item': SITE + '/'}]
        for i, (nome, cam) in enumerate(migalhas, start=2):
            itens.append({'@type': 'ListItem', 'position': i, 'name': nome, 'item': SITE + cam})
        grafo.append({'@type': 'BreadcrumbList', 'itemListElement': itens})
    grafo += ld_extra or []
    ld = json.dumps({'@context': 'https://schema.org', '@graph': grafo}, ensure_ascii=False,
                    separators=(',', ':')).replace('</', '<\\/')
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
        f'<script type="application/ld+json">{ld}</script>',
        '<!-- seo:fim -->'])


def aplicar(arquivo, novo):
    p = os.path.join(RAIZ, arquivo)
    h = open(p, encoding='utf-8').read()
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
    l += [f'Sitemap: {SITE}/sitemap.xml', '', f'# Resumo do site para modelos de linguagem: {SITE}/llms.txt']
    open(os.path.join(RAIZ, 'robots.txt'), 'w', encoding='utf-8').write('\n'.join(l) + '\n')


def llms(extra):
    """llms.txt: o site em uma página, para quem responde perguntas com IA."""
    grupos = [('Grupo 75 LAB', lambda a: a in ('grupo.html', 'ariuno-plataforma-de-gestao.html', 'codice-display-por-assinatura.html', 'trato-plataforma-de-jbp.html')),
              ('Serviços', lambda a: a in ('trade-marketing.html', 'fee-de-trade-marketing.html', 'solucoes.html', 'display-de-pdv.html', 'ilha-e-ponta-de-gondola.html', 'enxoval-de-pdv.html', 'estandes.html', 'realidade-aumentada-pdv.html', 'rastreamento-material-pdv.html', 'conteudo-rico-ecommerce.html')),
              ('Por segmento', lambda a: a.startswith('pdv-para-')),
              ('Cases', lambda a: a.startswith('case-') or a == 'cases.html'),
              ('Pesquisa e dados próprios', lambda a: a in ('pesquisa-operacao-pdv.html', 'raio-x-pdv.html')),
              ('Blog de trade marketing', lambda a: a == 'blog.html' or ((extra.get(a) or {}).get('migalhas') or [['']])[0][0] == 'Blog'),
              ('Guias', lambda a: a.startswith('guia')),
              ('Ferramentas e referência', lambda a: a in ('calculadora-display-pdv.html', 'glossario-trade-marketing.html', 'kit-pascoa-2027.html', 'displays-por-categoria.html') or a.startswith('display-para-')),
              ('Institucional', lambda a: a in ('sobre.html', 'midia.html', 'imprensa.html', 'contato.html'))]
    l = ['# 75 LAB', '',
         '> Agência de trade marketing em São Paulo, fundada por quem veio da indústria e do varejo. Planeja, desenha, produz e comprova o trade da marca: plano e calendário, JBP, gôndola, materiais de PDV, displays, ilhas, pontas de gôndola, enxovais e estandes, com teste em realidade aumentada antes de produzir e rastreamento do material por QR depois de instalado. Posicionamento: PDV comprovado. Assinatura: ideia boa é a que acontece. O grupo também opera a Ariuno (plataforma de gestão de operação), a Códice (display por assinatura e mídia de loja) e o TRATO (plataforma de JBP entre indústria e varejo).',
         '', 'Fatos:',
         f"- Razão social: {FATOS['razao']}, CNPJ {FATOS['cnpj']}, fundada em {FATOS['fundacao']}.",
         '- Sócios: Daniel Coimbra (cofundador e CEO, veio da indústria) e Caique Becker (cofundador e Head de Trade, veio do varejo).',
         '- Endereço: CENU, Torre Norte, Av. das Nações Unidas, 12.901, Brooklin, São Paulo, SP, 04578-910.',
         f"- Contato: {FATOS['email']}, WhatsApp +55 11 98676-5634.",
         '- Redes: https://www.instagram.com/setecincolab/ e https://www.linkedin.com/company/75lab',
         '- Modelo comercial: projetos com escopo, prazo e preço fechados, ou FEE mensal por franquia de horas de squad, em sete pacotes, por 12 meses e sem fidelidade.',
         '- Números da operação (Ariuno, 28/10/2025 a 27/10/2026): 1.811 entregas concluídas, 513 jobs de ponta a ponta, 94 clientes com demanda.',
         '- Marcas do grupo: Ariuno (gestão de operação, https://conheca.ariuno.com.br), Códice (display por assinatura), TRATO (plataforma de JBP), ClickLab (conteúdo rico para e-commerce).', '']
    usados = set()
    for nome, f in grupos:
        # páginas de marcas que o dono pediu para não divulgar ficam fora do resumo para assistentes
        fora = ('savencia', 'polenghi', 'polenguinho', 'frescatino', 'split hw', 'pokémon', 'pokemon')
        itens = [(a, c) for a, c in extra.items() if f(a) and not c.get('noindex') and a not in usados
                 and not any(v in (c['titulo'] + ' ' + c['descricao']).lower() for v in fora)]
        if not itens: continue
        l.append(f'## {nome}')
        for a, c in itens:
            usados.add(a)
            l.append(f"- [{c['titulo'].replace(' · 75 LAB', '')}]({SITE}/{a}): {c['descricao']}")
        l.append('')
    open(os.path.join(RAIZ, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(l))


def main():
    todas = []
    extra = carregar_extra()
    ordem = ['index.html', 'solucoes.html', 'cases.html', 'grupo.html', 'sobre.html', 'contato.html']
    for arq in ordem + [a for a in extra if a not in ordem]:
        if arq not in extra: continue
        c = extra[arq]
        cam = '/' + (arq[:-len('index.html')] if arq.endswith('index.html') else arq)
        img = SITE + c['imagem'] if c.get('imagem') else OG_PADRAO
        aplicar(arq, bloco(arq, cam, c['titulo'], c['descricao'], img, c.get('tipo', 'website'),
                           c.get('ld'), c.get('migalhas'), c.get('lang', 'pt'), c.get('noindex', False)))
        if not c.get('noindex') and arq not in SEM_SITEMAP:
            todas.append((cam, c.get('prioridade', '0.7')))
    # títulos e descrições únicos em todo o site
    for campo in ('titulo', 'descricao'):
        vistos = {}
        for a, c in extra.items():
            if c.get('noindex'): continue
            if c[campo] in vistos:
                raise SystemExit(f'{campo} repetido em {a} e {vistos[c[campo]]}')
            vistos[c[campo]] = a
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for cam, prio in todas:
        linhas.append(f'  <url><loc>{SITE}{cam}</loc><lastmod>{HOJE}</lastmod><priority>{prio}</priority></url>')
    linhas.append('</urlset>')
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(linhas) + '\n')
    robots()
    llms(extra)
    longos = [(a, len(c['titulo'])) for a, c in extra.items() if len(c['titulo']) > 62]
    curtas = [(a, len(c['descricao'])) for a, c in extra.items() if not 110 <= len(c['descricao']) <= 170 and not c.get('noindex')]
    print(f'ok: {len(todas)} páginas no sitemap, robots.txt e llms.txt gerados')
    if longos: print('  títulos acima de 62 caracteres:', longos)
    if curtas: print('  descrições fora de 110 a 170 caracteres:', curtas)


if __name__ == '__main__':
    main()
