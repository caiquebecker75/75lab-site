"""Data real de alteração de cada página. O gerador roda o site inteiro a cada mudança; sem este
registro, todas as páginas diriam que mudaram hoje e a data deixaria de valer como sinal de atualização.

Guarda em _build/datas.json a impressão digital do miolo (<main>) de cada página e o dia em que ela
mudou pela última vez. A linha de autoria e a própria data ficam fora da conta."""
import datetime, hashlib, json, os, re

AQUI = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(AQUI, 'datas.json')
HOJE = datetime.date.today().isoformat()
BASE = json.load(open(ARQ, encoding='utf-8')) if os.path.exists(ARQ) else {}


def miolo(h):
    m = re.search(r'<main.*?</main>', h, flags=re.S)
    m = m.group(0) if m else h
    m = re.sub(r'<p class="autor">.*?</p>', '', m, flags=re.S)
    m = re.sub(r'<time class="mod"[^>]*>.*?</time>', '', m, flags=re.S)
    return re.sub(r'\s+', ' ', m)


def data(arquivo, h, semente=None):
    """Devolve o dia da última mudança do miolo. Página nova entra com o dia de hoje (ou com a semente)."""
    imp = hashlib.sha1(miolo(h).encode('utf-8')).hexdigest()[:16]
    reg = BASE.get(arquivo)
    if reg and reg['h'] == imp:
        return reg['d']
    BASE[arquivo] = {'h': imp, 'd': semente or HOJE}
    return BASE[arquivo]['d']


def salvar():
    json.dump(BASE, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
