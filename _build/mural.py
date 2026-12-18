"""Monta o acervo do mural da abertura: um quadro 480x600 por imagem de trabalho.

Fontes: imagens dos cases liberados (cases-json com "publicar": true), pranchas do
acervo (img/gNN.jpg) e renders já publicados em img/cases. Marcas que não podem
aparecer ficam de fora. Rodar quando entrar case novo:  python3 _build/mural.py
"""
import glob, json, os, random, re, shutil
from PIL import Image, ImageFilter, ImageStat

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'img', 'abre', 'a')
FORA_ACERVO = {16, 28, 65}
FORA_NOME = ('savencia', 'semp', 'og-')
L, A = 480, 600


def fontes():
    grupos = []
    for f in sorted(glob.glob(os.path.join(RAIZ, '_build/conteudo/cases-json/*.json'))):
        c = json.load(open(f, encoding='utf-8'))
        if c.get('publicar') is not True:
            continue
        grupos.append([os.path.join(RAIZ, i['arq']) for i in c.get('imagens', []) if i.get('arq')])
    soltas = [p for p in sorted(glob.glob(os.path.join(RAIZ, 'img/cases/*.webp')))
              if not any(x in os.path.basename(p) for x in FORA_NOME)]
    grupos.append(soltas)
    for p in sorted(glob.glob(os.path.join(RAIZ, 'img/g*.jpg'))):
        m = re.search(r'g(\d+)-', os.path.basename(p))
        if m and int(m.group(1)) not in FORA_ACERVO:
            grupos.append([p])
    return grupos


def recorte(im):
    """Janela 4:5 na faixa com mais desenho (evita cair no vazio entre duas peças)."""
    w, h = im.size
    alvo = L / A
    if w / h > alvo:
        jw = int(h * alvo)
        p = im.convert('L').resize((96, 48)).filter(ImageFilter.FIND_EDGES)
        col = [sum(p.getpixel((x, y)) for y in range(2, 46)) for x in range(96)]
        jl = max(1, round(96 * jw / w))
        melhor = max(range(0, 96 - jl + 1), key=lambda x: (sum(col[x:x + jl]), -abs(x - (96 - jl) / 2)))
        x0 = min(w - jw, int(melhor * w / 96))
        return im.crop((x0, 0, x0 + jw, h))
    jh = int(w / alvo)
    y0 = int((h - jh) * .38)
    return im.crop((0, y0, w, y0 + jh))


def serve(q):
    """Fica de fora o quadro quase todo branco ou sem desenho nenhum."""
    p = q.convert('L').resize((48, 60))
    px = list(p.getdata())
    claro = sum(1 for v in px if v > 226) / len(px)
    return claro < .3 and ImageStat.Stat(p).stddev[0] > 26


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
    n = 0
    for p in fila:
        if p in vistos or not os.path.exists(p):
            continue
        vistos.add(p)
        try:
            q = recorte(Image.open(p).convert('RGB'))
        except Exception:
            continue
        if not serve(q):
            continue
        n += 1
        q.resize((L, A), Image.LANCZOS).save(os.path.join(SAIDA, f'{n:03d}.webp'), 'WEBP', quality=70, method=6)
    json.dump({'total': n}, open(os.path.join(RAIZ, '_build/conteudo/mural.json'), 'w'))
    print(f'ok: {n} quadros no mural · {len(fila) - n} ficaram de fora (branco demais ou repetidos)')


if __name__ == '__main__':
    main()
