"""Molde do site 75 LAB: cabeçalho, rodapé, ícones e blocos repetidos.
Todas as páginas saem daqui, então menu, rodapé e tags de medição mudam em um lugar só."""
import datetime, html, json, os, urllib.parse

SITE = 'https://75lab.com.br'
FONE = '5511986765634'
ANO = datetime.date.today().year
VERSAO = datetime.date.today().strftime('%Y%m%d') + 't'


def whats(texto='Olá, vim pelo site da 75 LAB e quero falar sobre um projeto.'):
    return f'https://wa.me/{FONE}?text=' + urllib.parse.quote(texto)


# ---------- ícones (24 x 24) ----------
_I = {
    'display': 'M6 3h12v18H6zM6 9h12M6 15h12M9 21v-2M15 21v-2',
    'gondola': 'M3 4h18M3 4v16M21 4v16M3 10h18M3 16h18M7 10V7h3v3M14 16v-3h4v3',
    'caixa': 'M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8',
    'estande': 'M2 20h20M4 20V8l8-5 8 5v12M9 20v-6h6v6M4 11h16',
    'ar': 'M7 2h10v20H7zM10 18h4M12 6l3 2v4l-3 2-3-2V8z',
    'qr': 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h3v3h-3zM20 14v3M17 20h4M14 20v1',
    'carrinho': 'M2 4h3l3 11h10l3-8H7M9 20h.01M18 20h.01',
    'evento': 'M4 6h16v14H4zM4 10h16M8 3v5M16 3v5M8 14h3v3H8z',
    'megafone': 'M3 10v4h4l8 5V5L7 10zM18 9v6M21 7v10',
    'presente': 'M3 9h18v4H3zM5 13v8h14v-8M12 9v12M12 9c-4 0-5-5-2-5s2 5 2 5c0 0-1-5 2-5s2 5-2 5',
    'grafico': 'M3 21h18M6 21v-7M11 21V8M16 21v-10M21 21V4',
    'pessoas': 'M8 8a3 3 0 100-.01M16 9a2.5 2.5 0 100-.01M2 20v-2a5 5 0 0110 0v2M13 20v-1a4 4 0 019 0v1',
    'raio': 'M13 2L4 14h7l-1 8 9-12h-7z',
    'check': 'M4 12l5 5L20 6',
    'mapa': 'M9 4L3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14',
    'relogio': 'M12 3a9 9 0 100 18 9 9 0 000-18M12 7v5l4 2',
    'tela': 'M3 4h18v12H3zM8 20h8M12 16v4',
    'moeda': 'M12 3a9 9 0 100 18 9 9 0 000-18M15 9c0-1.5-1.3-2-3-2s-3 .7-3 2 1.2 2 3 2.5 3 1 3 2.5-1.3 2-3 2-3-.5-3-2M12 5v2M12 17v2',
    'aperto': 'M2 9l5-3 5 3 5-3 5 3v7l-5 3-5-3-5 3-5-3zM7 6v13M17 6v13',
    'lupa': 'M10 3a7 7 0 100 14 7 7 0 000-14M15 15l6 6',
    'livro': 'M4 4h7a2 2 0 012 2v14a2 2 0 00-2-2H4zM20 4h-5a2 2 0 00-2 2v14a2 2 0 012-2h5z',
    'calc': 'M5 2h14v20H5zM8 6h8v4H8zM8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01M16 18h.01',
    'fabrica': 'M3 21V10l6 4v-4l6 4V5h6v16zM7 17h2M12 17h2M17 17h2',
    'troca': 'M4 8h13l-3-3M20 16H7l3 3',
    'sensor': 'M12 10a2 2 0 100 4 2 2 0 000-4M7 7a7 7 0 000 10M17 7a7 7 0 010 10M4 4a11 11 0 000 16M20 4a11 11 0 010 16',
    'escudo': 'M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5zM8 12l3 3 5-6',
    'play': 'M6 4l14 8-14 8z',
    'email': 'M3 5h18v14H3zM3 6l9 7 9-7',
    'pin': 'M12 2a7 7 0 00-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 00-7-7M12 7a2 2 0 100 4 2 2 0 000-4',
    'insta': 'M4 4h16v16H4zM12 8a4 4 0 100 8 4 4 0 000-8M17 7h.01',
    'in': 'M4 4h16v16H4zM8 10v7M8 7h.01M12 17v-4a2 2 0 014 0v4M12 10v7',
    'seta': 'M4 12h16M14 6l6 6-6 6',
    'camadas': 'M12 3l9 5-9 5-9-5zM3 13l9 5 9-5M3 17l9 5 9-5',
}
_ZAP = 'M12 3a9 9 0 00-7.8 13.5L3 21l4.7-1.2A9 9 0 1012 3zM9 8.5c0 3.6 2.9 6.5 6.5 6.5'


def ico(n, cls='ico'):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="{_I[n]}"/></svg>'


def zap_svg():
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{_ZAP}"/></svg>'


SOLUCOES = [
    ('megafone', 'Trade marketing', 'Do plano à prova de execução', '/trade-marketing.html'),
    ('moeda', 'FEE mensal', 'O squad de trade por franquia de horas', '/fee-de-trade-marketing.html'),
    ('display', 'Display de PDV', 'Chão, balcão, clip strip e modular', '/display-de-pdv.html'),
    ('gondola', 'Ilha e ponta de gôndola', 'Os espaços mais disputados da loja', '/ilha-e-ponta-de-gondola.html'),
    ('caixa', 'Enxoval de PDV', 'Kit de lançamento, peça por peça', '/enxoval-de-pdv.html'),
    ('estande', 'Estandes', 'Feiras e eventos com tour em AR', '/estandes.html'),
    ('ar', 'Realidade aumentada', 'O display na loja antes de produzir', '/realidade-aumentada-pdv.html'),
    ('qr', 'Rastreamento de PDV', 'QR, foto e mapa de cada peça', '/rastreamento-material-pdv.html'),
    ('carrinho', 'Conteúdo rico (ClickLab)', 'A página de produto do e-commerce', '/conteudo-rico-ecommerce.html'),
    ('camadas', 'Todas as soluções', 'Eventos, promoção, incentivo e mais', '/solucoes.html'),
]
GRUPO = [
    ('megafone', '75 LAB', 'Agência de trade marketing', '/sobre.html'),
    ('tela', 'Ariuno', 'Plataforma de gestão de operação', '/ariuno-plataforma-de-gestao.html'),
    ('troca', 'Códice', 'Display por assinatura e mídia de loja', '/codice-display-por-assinatura.html'),
    ('aperto', 'TRATO', 'Plataforma de JBP entre indústria e varejo', '/trato-plataforma-de-jbp.html'),
    ('camadas', 'Conheça o grupo', 'Como as quatro frentes se ligam', '/grupo.html'),
]
CONTEUDO = [
    ('megafone', 'Blog de trade', 'Conceitos, estratégia, execução e indicadores', '/blog.html'),
    ('livro', 'Guias de PDV', 'Do briefing ao executivo técnico', '/guias.html'),
    ('grafico', 'Números da operação', 'Doze meses de PDV em dados próprios', '/pesquisa-operacao-pdv.html'),
    ('calc', 'Calculadora de display', 'Material, carga e flecha da prateleira', '/calculadora-display-pdv.html'),
    ('lupa', 'Glossário de trade', '65 termos explicados em duas frases', '/glossario-trade-marketing.html'),
    ('display', 'Display por categoria', 'Chocolate, cerveja, pet, farma e mais', '/displays-por-categoria.html'),
]
SEGMENTOS = [('Alimentos', '/pdv-para-alimentos.html'), ('Bebidas', '/pdv-para-bebidas.html'), ('Pet', '/pdv-para-pet.html'),
             ('Farma', '/pdv-para-farma.html'), ('Beleza e moda', '/pdv-para-beleza-e-moda.html'), ('Eletro', '/pdv-para-eletro.html')]

GTAG = '''<script async src="https://www.googletagmanager.com/gtag/js?id=AW-16822532279"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'AW-16822532279');
  gtag('config', 'G-JL0KM1HHNM');
  function gtagSendEvent(url){var cb=function(){if(typeof url==='string'){window.location=url;}};gtag('event','ads_conversion_Contact_Us_1',{'event_callback':cb,'event_timeout':2000});return false;}
  // troca de página: se o navegador pular a transição (aba em segundo plano), não registra erro
  ['pagereveal','pageswap'].forEach(function(n){addEventListener(n,function(e){var v=e.viewTransition,f=function(){};if(v){['ready','finished','updateCallbackDone'].forEach(function(k){if(v[k]&&v[k].catch){v[k].catch(f);}});}});});
</script>'''

_NAV = {
    'pt': None,
    'en': [('Home', '/en/'), ('POP displays', '/en/pop-display.html'), ('Augmented reality', '/en/augmented-reality-pos.html'),
           ('Tracking', '/en/pos-material-tracking.html'), ('Work', '/cases.html')],
    'es': [('Inicio', '/es/'), ('Exhibidores', '/es/exhibidor-pdv.html'), ('Realidad aumentada', '/es/realidad-aumentada-pdv.html'),
           ('Rastreo', '/es/rastreo-material-pdv.html'), ('Casos', '/cases.html')],
}
_T = {'pt': ('Pedir orçamento', 'Pular para o conteúdo', 'Chamar no WhatsApp', 'Menu'),
      'en': ('Request a quote', 'Skip to content', 'WhatsApp us', 'Menu'),
      'es': ('Pedir presupuesto', 'Saltar al contenido', 'Escríbenos por WhatsApp', 'Menú')}


def _sub(titulo, itens, largo=False, href=None):
    lis = ''.join(f'<a href="{u}">{ico(i)}<span><b>{html.escape(t)}</b><span>{html.escape(d)}</span></span></a>' for i, t, d, u in itens)
    return (f'<div class="sub"><a href="{href or itens[-1][3]}" aria-haspopup="true">{titulo}</a>'
            f'<div class="sub-cx{" sub-cx--2" if largo else ""}">{lis}</div></div>')


def topo(lang='pt', cor=None):
    cta, pular, zap, menu = _T[lang]
    html_lang = {'pt': 'pt-BR', 'en': 'en', 'es': 'es'}[lang]
    if lang == 'pt':
        nav = (_sub('Soluções', SOLUCOES, True) + '<a href="/cases.html">Cases</a>' + _sub('Grupo', GRUPO)
               + _sub('Conteúdo', CONTEUDO, href='/blog.html') + '<a href="/sobre.html">Sobre</a>')
        mob = ('<a href="/solucoes.html">Soluções</a>'
               + ''.join(f'<a class="pq" href="{u}">{t}</a>' for _, t, _, u in SOLUCOES[:-1])
               + '<a href="/cases.html">Cases</a><a href="/grupo.html">Grupo</a>'
               + ''.join(f'<a class="pq" href="{u}">{t}</a>' for _, t, _, u in GRUPO[1:-1])
               + '<a href="/blog.html">Blog</a><a class="pq" href="/guias.html">Guias de PDV</a><a class="pq" href="/glossario-trade-marketing.html">Glossário de trade</a><a href="/sobre.html">Sobre</a>')
        contato = '/contato.html'
    else:
        nav = ''.join(f'<a href="{u}">{t}</a>' for t, u in _NAV[lang])
        mob = nav
        contato = whats('Hi, I came from the 75 LAB website.' if lang == 'en' else 'Hola, vengo del sitio de 75 LAB.')
    estilo = f' style="--cor:{cor}"' if cor else ''
    return f'''<!DOCTYPE html>
<html lang="{html_lang}">
<head>
{GTAG}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="msvalidate.01" content="3A0B3FAAC7B7C14C720B7FF2E4B31561">
<!-- seo:inicio -->
<!-- seo:fim -->
<meta name="theme-color" content="#050505">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="icon" type="image/png" href="/img/favicon.png"><link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="stylesheet" href="/style.css?v={VERSAO}">
</head>
<body{estilo}>
<a class="pular" href="#conteudo">{pular}</a>
<header class="topo">
  <div class="wrap">
    <a class="marca" href="{'/' if lang == 'pt' else '/' + lang + '/'}" aria-label="75 LAB, página inicial"><img src="/img/marca/75lab-logo-preto.svg" alt="75 LAB" width="54" height="38"></a>
    <nav class="menu" aria-label="Principal">{nav}</nav>
    <div class="topo-cta">
      <a class="btn btn--lime" href="{contato}">{cta} <span class="arr">→</span></a>
      <a class="topo-zap" href="{whats()}" target="_blank" rel="noopener" aria-label="{zap}">{zap_svg()}</a>
    </div>
    <details class="menu-m"><summary aria-label="{menu}"><i></i></summary><nav aria-label="{menu}">{mob}<a class="btn btn--lime" href="{contato}">{cta} →</a></nav></details>
  </div>
</header>
<main id="conteudo">
'''


def rodape(lang='pt'):
    col = lambda t, links: f'<div><h2>{t}</h2>' + ''.join(f'<a href="{u}">{html.escape(n)}</a>' for n, u in links) + '</div>'
    return f'''</main>
<footer class="rodape">
  <div class="wrap">
    <div class="rod-topo">
      <p>Ideia boa é a que <em>acontece.</em></p>
      <div class="rod-marca"><img src="/img/marca/75lab-logo-lime.svg" alt="75 LAB" width="122" height="86" loading="lazy">
        <a class="assina-abccom" href="/midia.html"><span>Empresa afiliada</span><img src="/img/imprensa/abccom-logo.png" alt="ABCCOM, ABC da Comunicação" width="136" height="45" loading="lazy"><small>Mantenedora da ABCCOM desde 2026</small></a></div>
    </div>
    <nav class="creditos" aria-label="Rodapé">
      {col('SOLUÇÕES', [(t, u) for _, t, _, u in SOLUCOES])}
      {col('SEGMENTOS', [('PDV para ' + n.lower(), u) for n, u in SEGMENTOS] + [('Display por categoria', '/displays-por-categoria.html')])}
      {col('GRUPO 75 LAB', [('O grupo', '/grupo.html'), ('Ariuno · gestão de operação', '/ariuno-plataforma-de-gestao.html'), ('Códice · display por assinatura', '/codice-display-por-assinatura.html'), ('TRATO · plataforma de JBP', '/trato-plataforma-de-jbp.html'), ('ClickLab · conteúdo rico', '/conteudo-rico-ecommerce.html')])}
      {col('CONTEÚDO', [('Blog de trade', '/blog.html'), ('Guias de PDV', '/guias.html'), ('Números da operação', '/pesquisa-operacao-pdv.html'), ('Raio-X do PDV 2027', '/raio-x-pdv.html'), ('Calculadora de display', '/calculadora-display-pdv.html'), ('Glossário de trade', '/glossario-trade-marketing.html'), ('Kit Páscoa 2027', '/kit-pascoa-2027.html'), ('Café de Trade', '/cafe-de-trade.html')])}
      {col('75 LAB', [('Sobre', '/sobre.html'), ('Cases', '/cases.html'), ('Na imprensa', '/midia.html'), ('Sala de imprensa', '/imprensa.html'), ('Contato', '/contato.html'), ('Instagram', 'https://www.instagram.com/setecincolab/'), ('LinkedIn', 'https://www.linkedin.com/company/75lab'), ('English', '/en/'), ('Español', '/es/')])}
    </nav>
    <div class="rod-base">
      <span>© {ANO} 75 LAB Estratégia, Design e Produção Ltda · CNPJ 55.470.982/0001-77</span>
      <span>CENU, Torre Norte · Av. das Nações Unidas, 12.901 · Brooklin · São Paulo, SP</span>
      <span><a href="mailto:contato@75lab.com.br">contato@75lab.com.br</a> · <a href="{whats()}" target="_blank" rel="noopener">(11) 98676-5634</a></span>
    </div>
  </div>
</footer>
<a class="zap-fixo" href="{whats()}" target="_blank" rel="noopener" aria-label="Chamar a 75 LAB no WhatsApp">{zap_svg()}<span>WhatsApp</span></a>
<script src="/app.js?v={VERSAO}" defer></script>
</body>
</html>
'''


# ---------- blocos repetidos ----------
def claq(n, t):
    return f'<span class="claq"><b>{n}</b><span>{html.escape(t)}</span></span>'

CLIENTES = [('3coracoes', '3 Corações', 220, 221), ('alltak', 'Alltak', 220, 165), ('boticario', 'O Boticário', 220, 41),
            ('brastemp', 'Brastemp', 220, 24), ('consul', 'Consul', 220, 56), ('dpsp', 'Grupo DPSP', 220, 95),
            ('drogasp', 'Drogaria São Paulo', 220, 40), ('pacheco', 'Drogarias Pacheco', 220, 55), ('eudora', 'Eudora', 220, 51),
            ('berenice', 'Quem disse, Berenice?', 220, 58), ('evino', 'Evino', 220, 43), ('grand-cru', 'Grand Cru', 220, 44),
            ('hersheys', "Hershey's", 220, 80), ('kelco', 'Kelco Pet Care', 220, 81), ('keldog', 'Keldog', 220, 220),
            ('kelcat', 'Kelcat', 220, 203), ('pipicat', 'Pipicat', 220, 220), ('lactalis', 'Lactalis', 220, 70),
            ('parmalat', 'Parmalat', 220, 124), ('loungerie', 'Loungerie', 220, 60), ('madalena', 'Madalena', 220, 240),
            ('panasonic', 'Panasonic', 220, 35), ('pedigree', 'Pedigree', 220, 130), ('whiskas', 'Whiskas', 220, 99),
            ('petz', 'Petz', 220, 49), ('premierpet', 'PremieRpet', 220, 54), ('seara', 'Seara', 220, 148),
            ('unilever', 'Unilever', 220, 243)]


def mural_clientes(n='05', fundo='white'):
    """Faixa corrida com o logo de cada marca atendida, em duas linhas."""
    def li(c, extra=''):
        a, nome, w, h = c
        return f'<li{extra}><img src="/img/clientes/{a}.png" alt="{html.escape(nome)}" width="{w}" height="{h}" loading="lazy" decoding="async"></li>'
    meio = (len(CLIENTES) + 1) // 2
    linhas = ''
    for k, grupo in enumerate((CLIENTES[:meio], CLIENTES[meio:])):
        base = ''.join(li(c) for c in grupo)
        copia = ''.join(li((c[0], '', c[2], c[3]), ' class="rep" aria-hidden="true"') for c in grupo)
        linhas += f'<ul class="logos-corre{" logos-corre--volta" if k else ""}">{base}{copia}</ul>'
    return f"""<section class="clientes clientes--{fundo}" aria-labelledby="h-clientes">
  <div class="wrap clientes-cab">{claq(n, 'Clientes')}<h2 id="h-clientes">Marcas e redes que já aceleraram <em>com a gente.</em></h2></div>
  <div class="logos-faixa">{linhas}</div>
</section>"""


MURAL_VIDEOS = {(0, 2): 1, (1, 4): 3, (2, 3): 2, (3, 4): 4}   # (coluna, posição): vídeo, sempre em vaga "em pé"
MURAL_FORMAS = ('LWPLQWL', 'WLQLPWL', 'LQWPLLW', 'QLWLPWL')
MURAL_DIM = {'L': (660, 440), 'Q': (520, 520), 'P': (480, 600), 'W': (720, 360)}


def mural_abertura(colunas=4):
    """Mural da abertura: cada quadro mostra um trabalho inteiro, com cliente e projeto, e leva ao case.
    O script troca os quadros que saem da tela pelos próximos do acervo, sem repetir (ver _build/mural.py)."""
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conteudo', 'mural.json')
    dados = json.load(open(arq, encoding='utf-8'))
    itens, usados, cols = dados['itens'], set(), ''
    def pega(forma):
        for n, it in enumerate(itens):
            if n not in usados and it[0] == forma:
                usados.add(n)
                return n + 1, it
        raise ValueError('acervo do mural sem quadro ' + forma)
    for c in range(colunas):
        base, copia = '', ''
        for k, forma in enumerate(MURAL_FORMAS[c]):
            v = MURAL_VIDEOS.get((c, k))
            if v:
                base += (f'<figure class="abre-q abre-q--P"><video muted loop playsinline preload="none" poster="/img/abre/v{v}.webp" '
                         f'data-src="/video/abre-{v}.mp4" width="432" height="538"></video></figure>')
                copia += f'<figure class="abre-q abre-q--P"><img src="/img/abre/v{v}.webp" alt="" width="480" height="600" decoding="async"></figure>'
            else:
                n, (f, cli, proj, url) = pega(forma)
                w, h = MURAL_DIM[f]
                q = (f'<a class="abre-q abre-q--{f}" href="{html.escape(url, quote=True)}" tabindex="-1" data-f="{f}"><img src="/img/abre/a/{n:03d}.webp" alt="" width="{w}" height="{h}" decoding="async"{{}}>'
                     f'<span class="abre-rot"><b>{html.escape(cli)}</b><i>{html.escape(proj)}</i></span></a>')
                base += q.format(' data-troca')
                copia += q.format('')
        cols += f'<div class="abre-col"><div class="abre-trilho" data-n="{len(MURAL_FORMAS[c])}">{base}{copia}</div></div>'
    return f'<div class="abre-mural" aria-hidden="true" data-acervo="{dados["total"]}">{cols}</div>'



VIDEOS = [('depoimento-alltak-decor', '1min19', 'Depoimento · estande Alltak Decor', 'Marcelo Abreu, da Alltak, conta como foi o cronograma do estande.'),
          ('boticario-display-flex', '53s', 'O Boticário · display flex', 'Uma estrutura que troca de marca: Oui, O Boticário e Eudora.'),
          ('evino-corta-gotas', '1min25', 'Evino · corta-gotas', 'A arte do brinde, do rascunho à peça pronta, contada por quem contratou.'),
          ('alltak-fortaleza', '41s', 'Alltak em Fortaleza', 'O estande da Alltak Signs montado e cheio na feira.'),
          ('bastidores-display-kelco', '1min35', 'Bastidores · display Kelco', 'A realidade da produção: ajuste de prateleira antes de ir para a loja.')]


def instagram(n='15', fundo='lime'):
    """Últimos posts do Instagram da 75 LAB. A lista fica em conteudo/instagram.json e as capas em img/insta."""
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'conteudo', 'instagram.json')
    d = json.load(open(arq, encoding='utf-8'))
    perfil = 'https://www.instagram.com/' + d['perfil'] + '/'
    itens = ''.join(
        f'<a class="ig" href="{html.escape(p["url"], quote=True)}" target="_blank" rel="noopener" aria-label="Abrir no Instagram: {html.escape(p["titulo"], quote=True)}">'
        f'<span class="ig-f"><img src="{p["img"]}" alt="" width="600" height="750" loading="lazy" decoding="async"><i>{ico("play") if p["tipo"] == "Reel" else ico("camadas")}{p["tipo"]}</i></span>'
        f'<b>{html.escape(p["titulo"])}</b></a>' for p in d['posts'])
    itens += (f'<a class="ig ig--fim" href="{perfil}" target="_blank" rel="noopener">{ico("insta")}<b>Ver o perfil inteiro</b><span>@{d["perfil"]} <span class="arr">→</span></span></a>')
    return f"""<section class="sec sec--{fundo} insta" aria-labelledby="h-insta" data-ig="{perfil}">
  <div class="wrap insta-g">
    <div class="sec-cab">
      <div>{claq(n, 'No Instagram')}<h2 id="h-insta">O trade explicado <em>em um minuto.</em></h2></div>
      <p>Dica de execução, dado de varejo e bastidor de projeto no perfil <strong>@{d['perfil']}</strong>. Os posts vêm direto do Instagram, sempre os mais recentes.</p>
      <a class="btn btn--ink insta-seguir" href="{perfil}" target="_blank" rel="noopener">{ico('insta')} Seguir a 75 LAB <span class="arr">→</span></a>
    </div>
    <div class="ig-vivo" hidden><span class="ig-vivo-t"><i></i>Direto do perfil</span><div class="ig-vivo-q"></div></div>
  </div>
  <div class="igs" tabindex="0" role="group" aria-label="Posts recentes do Instagram da 75 LAB">{itens}</div>
</section>"""


def videos(n='07', fundo='ink'):
    """Vídeos reais de projeto. Sem JS, o link abre o arquivo; com JS, toca no próprio quadro."""
    itens = ''.join(f"""<figure class="vid"><a class="vid-q" href="/video/{a}.mp4" data-video aria-label="Assistir: {html.escape(t)} ({d})"><img src="/video/{a}.webp" alt="" width="720" height="1280" loading="lazy" decoding="async"><span class="vid-play" aria-hidden="true"></span><span class="vid-d">{d}</span></a><figcaption><b>{html.escape(t)}</b><span>{html.escape(s)}</span></figcaption></figure>"""
                    for a, d, t, s in VIDEOS)
    return f"""<section class="sec sec--{fundo} videos" aria-labelledby="h-videos">
  <div class="wrap">
    <div class="sec-cab">
      <div>{claq(n, 'Em vídeo')}<h2 id="h-videos">Os projetos <em>em movimento.</em></h2></div>
      <p>Depoimento de cliente, bastidor de produção e peça montada. Toque em um vídeo para assistir.</p>
    </div>
    <div class="vids">{itens}</div>
  </div>
</section>"""



def faq_html(itens, titulo='Perguntas frequentes', apoio='', escuro=False, n='FAQ'):
    det = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in itens)
    return f'''<section class="sec {'sec--ink' if escuro else 'sec--white'}" id="faq">
  <div class="wrap faq-grid">
    <div>{claq(n, 'Dúvidas')}<h2>{titulo}</h2>{f'<p>{apoio}</p>' if apoio else ''}
      <div class="cta-linha"><a class="btn btn--zap" href="{whats()}" target="_blank" rel="noopener">Perguntar no WhatsApp <span class="arr">→</span></a></div></div>
    <div class="faq">{det}</div>
  </div>
</section>'''


def chamada(h='Tem um PDV para <em>tirar do papel?</em>', p='Conte o produto, o canal e o prazo. A gente responde com o caminho e o cronograma.', btn='Pedir orçamento', url='/contato.html'):
    return f'''<section class="chamada">
  <div class="wrap">
    <div><h2>{h}</h2><p>{p}</p></div>
    <div class="acoes"><a class="btn btn--lg" href="{url}">{btn} <span class="arr">→</span></a><a class="btn btn--lg btn--zap" href="{whats()}" target="_blank" rel="noopener">WhatsApp <span class="arr">→</span></a></div>
  </div>
</section>'''


def formulario(origem='site'):
    return f'''<form class="form" data-form="briefing" data-origem="{origem}" action="mailto:contato@75lab.com.br" method="post" enctype="text/plain">
  <h3>Conte a intenção</h3>
  <div class="campo"><label for="f-nome">Nome</label><input id="f-nome" name="nome" type="text" autocomplete="name" required></div>
  <div class="campo"><label for="f-empresa">Empresa</label><input id="f-empresa" name="empresa" type="text" autocomplete="organization" required></div>
  <div class="campo"><label for="f-email">E-mail de trabalho</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
  <div class="campo"><label for="f-tema">O que vocês precisam?</label><select id="f-tema" name="tema"><option>Display ou material de PDV</option><option>Ilha ou ponta de gôndola</option><option>Enxoval de lançamento</option><option>Estande ou evento</option><option>Realidade aumentada ou rastreamento</option><option>Ariuno (gestão de operação)</option><option>Códice (display por assinatura)</option><option>TRATO (plataforma de JBP)</option><option>Outro assunto</option></select></div>
  <div class="campo"><label for="f-msg">Produto, canal e prazo</label><textarea id="f-msg" name="mensagem" placeholder="Ex.: lançamento de biscoito no atacarejo, 120 lojas, na rua em março."></textarea></div>
  <div class="acoes"><button class="btn btn--zap" type="submit" data-via="whatsapp">Enviar pelo WhatsApp <span class="arr">→</span></button><button class="btn" type="submit" data-via="email">Enviar por e-mail <span class="arr">→</span></button></div>
  <small>Resposta em até um dia útil. Seus dados ficam só com a 75 LAB.</small>
</form>'''
