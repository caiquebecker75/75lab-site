"""Liga cada case à página de serviço e de segmento que ele comprova, e devolve os cases de cada página.
Serve para o visitante e para os buscadores: a página de estande aponta para os estandes feitos, e cada
estande aponta de volta para o serviço."""
import re

SEGMENTOS = {'Alimentos': ('PDV para alimentos', '/pdv-para-alimentos.html'), 'Bebidas': ('PDV para bebidas', '/pdv-para-bebidas.html'),
             'Pet': ('PDV para pet', '/pdv-para-pet.html'), 'Farma e saúde': ('PDV para farma', '/pdv-para-farma.html'),
             'Beleza e moda': ('PDV para beleza e moda', '/pdv-para-beleza-e-moda.html'), 'Eletro': ('PDV para eletro', '/pdv-para-eletro.html')}
SERVICOS = {'display': ('Display de PDV', '/display-de-pdv.html'), 'ilha': ('Ilha e ponta de gôndola', '/ilha-e-ponta-de-gondola.html'),
            'enxoval': ('Enxoval de PDV', '/enxoval-de-pdv.html'), 'estande': ('Estandes', '/estandes.html'),
            'trade': ('Trade marketing de ponta a ponta', '/trade-marketing.html'), 'rastreio': ('Rastreamento de material de PDV', '/rastreamento-material-pdv.html'),
            'ar': ('Realidade aumentada para PDV', '/realidade-aumentada-pdv.html'), 'rico': ('Conteúdo rico para e-commerce', '/conteudo-rico-ecommerce.html'),
            'solucoes': ('Soluções da 75 LAB', '/solucoes.html')}


def _txt(c):
    return ' '.join(str(c.get(k, '')) for k in ('projeto', 'titulo', 'descricao')).lower()


def servico(c):
    """Chave do serviço principal que o case comprova."""
    t, cat = _txt(c), c.get('categoria', '')
    if cat == 'Estande': return 'estande'
    if cat == 'Material de PDV':
        if re.search(r'\bilha|ponta de g[oô]ndola|g[oô]ndola ideal', t): return 'ilha'
        if re.search(r'enxoval|kit de pdv|kit pdv|merchandising', t): return 'enxoval'
        return 'display'
    if cat == 'Digital e tecnologia':
        if 'rastre' in t: return 'rastreio'
        if 'realidade aumentada' in t: return 'ar'
        if 'conteúdo rico' in t or 'e-commerce' in t: return 'rico'
        return 'solucoes'
    return 'trade'


def tem_ar(c):
    return bool(c.get('modelo3d')) or 'realidade aumentada' in _txt(c) or any('aumentada' in (l.get('t', '')).lower() for l in c.get('links', []))


def links_do_case(c):
    """[(rótulo, caminho)] para a categoria e o segmento do case; None quando não há página."""
    return SERVICOS[servico(c)], SEGMENTOS.get(c.get('segmento'))


def cases_da_pagina(slug, pub):
    cam = '/' + slug + '.html'
    if cam == SERVICOS['ar'][1]:
        sel = [c for c in pub if tem_ar(c)]
    else:
        sel = [c for c in pub if SERVICOS[servico(c)][1] == cam or (SEGMENTOS.get(c.get('segmento')) or ('', ''))[1] == cam]
    ordem = {'entregue': 0, 'em-producao': 1, 'proposta': 2}
    return sorted(sel, key=lambda c: (ordem.get(c.get('status'), 3), -int(str(c.get('ano', '0'))[:4] or 0), c['cliente']))


def rotulo(slug):
    """Nome da página dentro de uma frase: 'display de PDV', 'estandes', 'PDV para alimentos'."""
    cam = '/' + slug + '.html'
    for nome, c in list(SERVICOS.values()) + list(SEGMENTOS.values()):
        if c == cam:
            return nome if nome[:3] == 'PDV' else nome[0].lower() + nome[1:]
    return 'PDV'
