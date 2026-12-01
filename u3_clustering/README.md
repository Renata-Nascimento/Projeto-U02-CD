# U3: perfis de saneamento dos municípios do RN

Projeto da 3ª unidade de **Ciência de Dados** (IMD1151, UFRN/IMD): agrupamento (clustering).

**Pergunta:** que perfis de saneamento existem nos municípios do RN, e o dinheiro recebido acompanha esses perfis?

## Estrutura

```
u3_clustering/
├── README.md
├── dicionario_de_dados.md
├── notebooks/
│   ├── 01_coleta_saneamento.ipynb    baixa os dados do IBGE e monta a base
│   ├── 02_preparacao.ipynb           descreve as variáveis e prepara os dados para o agrupamento
│   └── 03_kmeans.ipynb               agrupa os municípios (K-Means) e cruza os grupos com dinheiro, pobreza, porte e região
└── dados/
    ├── brutos/                       respostas da API do IBGE, sem alteração
    └── tratados/                     saneamento_rn_2022.csv (base), ..._padronizado.csv e ..._grupos.csv
```

## Fonte dos dados

IBGE, Censo Demográfico 2022, via SIDRA: tabelas [6803](https://sidra.ibge.gov.br/tabela/6803) (água),
[6805](https://sidra.ibge.gov.br/tabela/6805) (esgoto) e [6892](https://sidra.ibge.gov.br/tabela/6892) (lixo).
As colunas estão descritas no [dicionário de dados](dicionario_de_dados.md).

## Como executar

Rode os notebooks **na ordem**. Abra cada um no Google Colab pelo link da primeira célula e rode todas as células. O
notebook 01 baixa os dados direto da API do IBGE (se ela estiver fora do ar, usa a cópia salva em `dados/brutos/`); o 02
lê a base gerada pelo 01 e o 03 lê as bases geradas pelo 01 e pelo 02. O 03 também usa três arquivos da U2, que já estão
no repositório: `resultado_final/saida/04_base_unificada_2020_2023.csv`, `resultado_final/saida/04_cidades_destaque.csv`
e `dados/ibge/censo2022_renda_rn.csv`.

No computador:

```bash
pip install -r requirements.txt
jupyter notebook u3_clustering/notebooks/01_coleta_saneamento.ipynb
```

O `requirements.txt` fica na raiz do repositório.
