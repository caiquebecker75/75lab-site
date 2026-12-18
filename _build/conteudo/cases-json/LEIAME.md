# Cases em JSON (um arquivo por case)

Cada arquivo `<slug>.json` vira `/<slug>.html` pelo `_build/paginas.py`. Imagens em `img/cases/<slug>/`.

## Formato
```json
{
 "slug": "case-<cliente>-<projeto>",            // minúsculas, sem acento, hífens; sempre começa com case-
 "cliente": "Alltak",                           // nome público da marca
 "projeto": "Torre de lã de aço",               // nome curto do projeto
 "categoria": "Material de PDV",                // Material de PDV | Estande | Evento | Ativação | Promoção e campanha | Digital e tecnologia | Estratégia de trade
 "segmento": "Limpeza",                         // Alimentos | Bebidas | Pet | Farma e saúde | Beleza e moda | Eletro | Casa e construção | Limpeza | Varejo | Serviços
 "ano": "2026",
 "status": "entregue",                          // entregue | em-producao | proposta
 "publicar": true,                              // false = página sai como rascunho (noindex, fora do sitemap e da lista)
 "motivo_publicar": "por que pode ou não ir ao ar",
 "cor": "#E30613",                              // cor principal da marca do cliente (do material do projeto)
 "titulo": "até 70 caracteres, concreto, com o nome do cliente",
 "titulo_seo": "até 60 caracteres, termina em · 75 LAB",
 "descricao": "meta description de 140 a 160 caracteres",
 "resumo": "2 ou 3 frases que respondem: quem é o cliente, o que a 75 LAB fez e para quê",
 "ficha": [["Cliente","..."],["Canal","..."],["Peças","..."],["Ano","..."]],
 "numeros": [["15","peças no enxoval"]],        // até 4, só fato do projeto
 "desafio": ["parágrafo", "parágrafo"],
 "solucao": ["parágrafo", "parágrafo"],
 "execucao": ["parágrafo", "parágrafo"],
 "resultados_esperados": ["item", "item"],     // o que o projeto foi desenhado para entregar
 "resultados_medidos": [],                      // só se houver número real com fonte no material
 "imagens": [{"arq":"img/cases/<slug>/01.webp","leg":"legenda","alt":"descrição"}],  // 3 a 8; a primeira é a capa (paisagem)
 "modelo3d": {"glb":"https://projetos.75lab.com.br/ar/<pasta>/<arq>.glb","usdz":"...usdz","poster":"img/cases/<slug>/3d.webp","leg":"..."},  // opcional
 "links": [{"t":"Ver em realidade aumentada","u":"https://projetos.75lab.com.br/..."}],
 "faq": [{"q":"pergunta que um gerente de trade faria sobre este projeto","a":"resposta direta"}],  // 3 itens
 "fontes_internas": ["caminho dos arquivos de onde saíram os fatos"],   // não vai para a página
 "duvidas": ["o que não deu para confirmar"]                            // não vai para a página
}
```
