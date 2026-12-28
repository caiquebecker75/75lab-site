# Ferramentas do site (não são servidas: o .htaccess bloqueia /_build)

Todas as páginas do site são geradas. Não edite os `.html` da raiz à mão: a próxima geração apaga a mudança.

Depois de mexer em conteúdo, sempre nesta ordem:

    python3 _build/paginas.py   # gera todas as páginas a partir de _build/conteudo/
    python3 _build/seo.py       # título, descrição, canonical, schema.org, sitemap.xml, robots.txt, llms.txt e llms-full.txt
    python3 _build/og.py        # só se quiser refazer img/og-75lab.jpg

Para ver antes de publicar: `python3 -m http.server 4776` na pasta do site e abrir `http://localhost:4776/`.

## Onde fica cada coisa

- **Cabeçalho, menu, rodapé, ícones, formulário e FAQ:** `molde.py`. O menu sai das listas `SOLUCOES`, `GRUPO`, `CONTEUDO` e `SEGMENTOS`.
- **Visual:** `style.css` na raiz. Movimento só em CSS e sempre com o conteúdo visível sem animação.
- **Páginas livres** (home, sobre, soluções, contato, mídia, grupo, Ariuno, Códice, TRATO, pesquisa, 404, calculadora, glossário e outras): `conteudo/livres/*.html`. A primeira linha é um comentário com o JSON da página: `slug`, `titulo`, `descricao`, `prioridade`, `migalhas`, `faq`, `faq_titulo`, `fontes`, `ld`, `cor`, `noindex`. Marcadores aceitos no corpo: `{{faq}}`, `{{chamada}}`, `{{chamada:Título|Texto}}`, `{{form}}`, `{{fontes}}`, `{{whats}}`, `{{ico:nome}}`, `{{claq:01|Rótulo}}`. Se a página tem `faq` e o corpo não tem `{{faq}}`, o bloco entra sozinho no fim.
- **Serviços e segmentos:** `conteudo/servicos.py` e `conteudo/segmentos.py`.
- **Guias:** um JSON por guia em `conteudo/guias/`.
- **Cases em cenas** (uma página por projeto, do desafio aos resultados esperados): um JSON por case em `conteudo/cases-json/`, no formato do `LEIAME.md` daquela pasta, com imagens em `img/cases/<slug>/`. `"publicar": true` põe a página no ar e no sitemap. `"publicar": false` gera a página só em `_build/rascunhos/` (com índice em `_build/rascunhos/index.html`), fora do servidor. O gerador recusa case que cite marca vetada.
- **Acervo de 84 trabalhos** da página de cases: `conteudo/portfolio.json`.
- **Cases antigos** (NGV e Alltak Revest Fácil, entre outros): `conteudo/cases.py`.
- **Inglês e espanhol:** `conteudo/i18n/`.
- **Fatos oficiais** (CNPJ, endereço, sócios, contato): `FATOS` em `seo.py`. Saem no schema.org e no `llms.txt`.
- **Robôs de IA liberados:** lista `ROBOS_IA` em `seo.py`.

## Datas, ligações e arquivos para IA

- **Data real por página:** `datas.py` guarda em `datas.json` a impressão digital do miolo de cada página e o dia da última mudança. Sitemap, schema e a linha "Atualizado em" dos guias e artigos usam esse dia. Rodar o gerador sem mudar conteúdo não mexe em data nenhuma. Não apague o `datas.json`.
- **Serviço e case ligados:** `relacoes.py` decide a página de serviço e de segmento de cada case (pela `categoria`, pelo `segmento` e por palavras do projeto). A página de serviço lista os cases; as etiquetas do case apontam de volta.
- **`llms.txt`:** fatos, perguntas e respostas da home e o índice das páginas. **`llms-full.txt`:** o texto das páginas em um arquivo só. Os dois saem do `seo.py` e pulam qualquer linha que cite marca vetada.
- **Imprensa:** matéria nova entra em `IMPRENSA`, no `seo.py`, e em `conteudo/livres/midia.html`.
- **Marcas vetadas:** as páginas antigas listadas em `VETADAS_ARQ` saem com `noindex` e ficam fora do mapa do site.

## Travas do gerador

- Nada de travessão no conteúdo: o gerador para.
- Exatamente um `h1` por página: o gerador para.
- Página sem FAQ, título acima de 62 caracteres ou descrição fora de 110 a 170: o gerador avisa.
- Título e descrição repetidos entre páginas: o `seo.py` avisa.

## Regras de conteúdo

- Case só de cliente liberado. Nunca citar as marcas vetadas pelo Caique.
- Número só com fonte. O que não foi medido entra como resultado esperado.
- Sem preço do TRATO, sem custo interno da Códice, sem dado de cliente em print.

## IndexNow (Bing, Copilot, busca do ChatGPT)
Depois de publicar página nova ou mudar página existente, rode `python3 _build/indexnow.py /pagina.html` (sem argumento manda o sitemap inteiro). A chave fica em `/<chave>.txt` na raiz; não apague.

## Google Analytics 4
Tag G-JL0KM1HHNM (propriedade "75 LAB") no `<head>` de todas as páginas, junto com a do Google Ads. Fica em `GTAG`, dentro de `molde.py`.

## Medições
`_build/medicoes/` guarda a checagem mensal de visibilidade (Google, assistentes, Search Console, leads).
