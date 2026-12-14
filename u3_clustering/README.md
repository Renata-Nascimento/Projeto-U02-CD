# U3: perfis de saneamento e vulnerabilidade dos municípios do RN

Projeto da 3ª unidade de **Ciência de Dados** (IMD1151, UFRN/IMD): agrupamento (clustering).

**Pergunta:** que tipos de município existem no RN quando olhamos, ao mesmo tempo, para o acesso a água, esgoto e coleta
de lixo, para a pobreza e para o tamanho da população? E o que cada tipo indica sobre o desafio de cumprir as metas de
universalização do saneamento até 2033 (Lei 14.026/2020: 99% da população com água potável e 90% com coleta e
tratamento de esgoto)?

## Estrutura

```
u3_clustering/
├── README.md
├── dicionario_de_dados.md
├── app.py                                   dashboard (Streamlit)
├── requirements.txt                         dependências do dashboard
├── notebooks/
│   ├── 01_coleta_saneamento.ipynb           baixa os dados de saneamento do IBGE e monta a base
│   ├── 02_preparacao.ipynb                  descreve e prepara as 3 variáveis de saneamento
│   ├── 03_kmeans.ipynb                      primeiro agrupamento, só com saneamento (k = 4)
│   ├── 04_kmeans_sem_padronizacao.ipynb     teste: o que muda sem padronizar as variáveis
│   ├── 05_kmeans_saneamento_pop_pobreza.ipynb   modelo final: saneamento, pobreza e população (k = 5)
│   ├── 06_variaveis_externas_e_metas.ipynb  perfis frente às metas de 2033 e testes com variáveis externas
│   └── perfis_socioeconomicos/              teste exploratório com outras variáveis (IDHM, PIB, saúde), não usado no modelo final
└── dados/
    ├── brutos/                              respostas das APIs (IBGE/SIDRA), sem alteração
    └── tratados/                            bases geradas pelos notebooks (descritas no dicionário de dados)
```

## Fontes dos dados

| Dado | Fonte |
|---|---|
| Água, esgoto e coleta de lixo | IBGE, Censo 2022, SIDRA tabelas [6803](https://sidra.ibge.gov.br/tabela/6803), [6805](https://sidra.ibge.gov.br/tabela/6805) e [6892](https://sidra.ibge.gov.br/tabela/6892) |
| Pobreza e população | IBGE, Censo 2022 (bases da U2 no repositório) |
| Grau de urbanização | IBGE, Censo 2022, SIDRA tabela [9923](https://sidra.ibge.gov.br/tabela/9923) |
| Mesorregião | IBGE, API de Localidades |
| Mortalidade infantil | Ministério da Saúde, DATASUS (SIM e SINASC), via API de pesquisas do IBGE |
| Verba recebida por habitante | Base unificada da U2 (SEFAZ/RN, Portal da Transparência, Transferegov e Controladoria-Geral do RN) |

As colunas, unidades e cálculos estão no [dicionário de dados](dicionario_de_dados.md).

## Como executar

Rode os notebooks **na ordem** (01 a 06). Cada um pode ser aberto no Google Colab pelo link da primeira célula. Os
notebooks procuram os arquivos na cópia local do repositório e, se não encontrarem (como no Colab), leem direto do
GitHub, sem precisar subir nenhum arquivo. Os notebooks 01 e 06 baixam dados das APIs do IBGE; se a API estiver fora do
ar, usam a cópia salva em `dados/brutos/`.

No computador:

```bash
pip install -r requirements.txt
jupyter notebook u3_clustering/notebooks/01_coleta_saneamento.ipynb
```

O `requirements.txt` dos notebooks fica na raiz do repositório. O dashboard tem o seu próprio
(`u3_clustering/requirements.txt`) e roda com `streamlit run u3_clustering/app.py`.
