"""Monta o acervo do mural da abertura: um quadro por imagem de trabalho, quase sem corte,
com cliente, projeto e link.

Fontes: imagens dos cases liberados (cases-json com "publicar": true), pranchas do
acervo (img/gNN.jpg) e renders já publicados em img/cases. Marcas que não podem
aparecer ficam de fora. Rodar quando entrar case novo:  python3 _build/mural.py
"""
import glob, json, os, random, re, shutil
from PIL import Image, ImageChops, ImageStat

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'img', 'abre', 'a')
FORA_ACERVO = {16, 28, 65}
FORA_NOME = ('savencia', 'semp', 'og-')
FORA_MARCA = ('pok', 'savencia', 'polengh', 'frescatino', 'semp')
FORMAS = {'L': (660, 440), 'Q': (520, 520), 'P': (480, 600), 'W': (720, 360)}   # deitado 3:2, quadrado, em pé 4:5
SOLTAS = {'alltak': ('Alltak', 'Estande Revest Fácil', '/case-alltak-revest-facil.html'),
          'ngv-stand': ('NGV', 'Estande', '/case-ngv-display-universal.html'),
          'ngv': ('NGV', 'Display Universal', '/case-ngv-display-universal.html')}


SIGLAS = {'Dpsp': 'DPSP', 'Crm': 'CRM', 'Bwd16': 'BWD16', 'Pdv': 'PDV', 'Lg': 'LG', 'Ftw': 'FTW', 'Gc': 'GC', 'Mpdv': 'MPDV', 'Premierpet': 'PremieRpet',
          'De': 'de', 'Da': 'da', 'Do': 'do', 'E': 'e', 'Em': 'em', 'Para': 'para', 'Ii': 'II', 'Rj': 'RJ', 'Kv': 'KV', "Hershey'S": "Hershey's", 'Experiëncia': 'Experiência'}


def nome(t):
    ps = t.title().split(' ')
    return ' '.join(SIGLAS.get(x, x) if i or x not in ('De', 'Da', 'Do', 'E', 'Em', 'Para') else x for i, x in enumerate(ps))


def limpa(t):
    return re.sub(r'\s*\([^)]*\)', '', re.sub(r'\*\*', '', t or '')).strip()


def fontes():
    """Grupos de (arquivo, cliente, projeto, link): um grupo por trabalho."""
    grupos = []
    ign = open(os.path.join(RAIZ, '.gitignore'), encoding='utf-8').read()
    for f in sorted(glob.glob(os.path.join(RAIZ, '_build/conteudo/cases-json/*.json'))):
        if f'!_build/conteudo/cases-json/{os.path.basename(f)}' not in ign:
            continue
        c = json.load(open(f, encoding='utf-8'))
        if c.get('publicar') is not True:
            continue
        grupos.append([(os.path.join(RAIZ, i['arq']), limpa(c['cliente']), limpa(c['projeto']), f"/{c['slug']}.html")
                       for i in c.get('imagens', []) if i.get('arq')])
    soltas = []
    for p in sorted(glob.glob(os.path.join(RAIZ, 'img/cases/*.webp'))):
        b = os.path.basename(p)
        if any(x in b for x in FORA_NOME):
            continue
        chave = next((k for k in ('ngv-stand', 'alltak', 'ngv') if b.startswith(k)), None)
        if chave:
            soltas.append((p,) + SOLTAS[chave])
    grupos.append(soltas)
    port = {ph: c for c in json.load(open(os.path.join(RAIZ, '_build/conteudo/portfolio.json'), encoding='utf-8')) for ph in c.get('ph', [])}
    for p in sorted(glob.glob(os.path.join(RAIZ, 'img/g*.jpg'))):
        b = os.path.basename(p)
        m = re.search(r'g(\d+)-', b)
        c = port.get(b)
        if not m or int(m.group(1)) in FORA_ACERVO or not c:
            continue
        if any(x in (c.get('cli', '') + c.get('proj', '')).lower() for x in FORA_MARCA):
            continue
        grupos.append([(p, nome(c['cli']), nome(c['proj']), '/cases.html#acervo')])
    return grupos


def recorte(im):
    """Corta o mínimo: escolhe a forma mais próxima da imagem e tira só a sobra, pelo centro."""
    w, h = im.size
    r = w / h
    forma = 'L' if r >= 1.25 else ('Q' if r >= .9 else 'P')
    lw, lh = FORMAS[forma]
    alvo = lw / lh
    if r > alvo:
        jw = int(h * alvo)
        x0 = (w - jw) // 2
        im = im.crop((x0, 0, x0 + jw, h))
    else:
        jh = int(w / alvo)
        y0 = int((h - jh) * .42)
        im = im.crop((0, y0, w, y0 + jh))
    return forma, im.resize((lw, lh), Image.LANCZOS)


def prancha(im):
    """Prancha do acervo: tira o cabeçalho do molde, acha as peças e centraliza sem cortar nada."""
    w, h = im.size
    r = im.crop((int(w * .015), int(h * .30), int(w * .985), int(h * .972)))
    fundo = r.resize((1, 1), Image.BOX).getpixel((0, 0))
    canto = r.getpixel((6, r.height - 6))
    fundo = canto if sum(abs(a - b) for a, b in zip(fundo, canto)) < 90 else fundo
    dif = ImageChops.difference(r, Image.new('RGB', r.size, canto)).convert('L').point(lambda v: 255 if v > 18 else 0)
    caixa = dif.getbbox()
    if caixa:
        r = r.crop(caixa)
    rz = r.width / r.height
    forma = 'W' if rz >= 1.75 else ('L' if rz >= 1.25 else ('Q' if rz >= .9 else 'P'))
    lw, lh = FORMAS[forma]
    m = .05
    k = min(lw * (1 - 2 * m) / r.width, lh * (1 - 2 * m) / r.height)
    r = r.resize((max(1, int(r.width * k)), max(1, int(r.height * k))), Image.LANCZOS)
    tela = Image.new('RGB', (lw, lh), canto)
    tela.paste(r, ((lw - r.width) // 2, (lh - r.height) // 2))
    return forma, tela


def serve(q):
    """Fica de fora o quadro quase todo branco ou sem desenho nenhum."""
    p = q.convert('L').resize((60, 48))
    px = list(p.getdata())
    claro = sum(1 for v in px if v > 232) / len(px)
    return claro < .5 and ImageStat.Stat(p).stddev[0] > 24


def main():
    grupos = fontes()
    rnd = random.Random(75)
    for g in grupos:
        rnd.shuffle(g)
    rnd.shuffle(grupos)
    fila, vistos = [], set()
    while any(grupos):                      # uma de cada trabalho por rodada
        for g in grupos:
            if g:
                fila.append(g.pop())
    if os.path.isdir(SAIDA):
        shutil.rmtree(SAIDA)
    os.makedirs(SAIDA)
    itens = []
    for p, cli, proj, url in fila:
        if p in vistos or not os.path.exists(p):
            continue
        vistos.add(p)
        try:
            im = Image.open(p).convert('RGB')
            eh_prancha = bool(re.match(r'g\d+-\d+\.jpg$', os.path.basename(p)))
            forma, q = prancha(im) if eh_prancha else recorte(im)
        except Exception:
            continue
        if not eh_prancha and not serve(q):
            continue
        itens.append([forma, cli, proj, url])
        q.save(os.path.join(SAIDA, f'{len(itens):03d}.webp'), 'WEBP', quality=72, method=6)
    json.dump({'total': len(itens), 'itens': itens}, open(os.path.join(RAIZ, '_build/conteudo/mural.json'), 'w'), ensure_ascii=False)
    json.dump(itens, open(os.path.join(SAIDA, 'lista.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    cont = {f: sum(1 for i in itens if i[0] == f) for f in FORMAS}
    print(f'ok: {len(itens)} quadros no mural {cont} · {len(fila) - len(itens)} ficaram de fora')


if __name__ == '__main__':
    main()
