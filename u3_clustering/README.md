# U3: perfis de saneamento dos municípios do RN

Projeto da 3ª unidade de **Ciência de Dados** (IMD1151, UFRN/IMD): agrupamento (clustering).

**Pergunta:** que perfis de saneamento existem nos municípios do RN, e o dinheiro recebido acompanha esses perfis?

## Estrutura

```
u3_clustering/
├── README.md
├── dicionario_de_dados.md
├── notebooks/
│   └── 01_coleta_saneamento.ipynb    baixa os dados do IBGE e monta a base
└── dados/
    ├── brutos/                       respostas da API do IBGE, sem alteração
    └── tratados/                     saneamento_rn_2022.csv (base para o agrupamento)
```

## Fonte dos dados

IBGE, Censo Demográfico 2022, via SIDRA: tabelas [6803](https://sidra.ibge.gov.br/tabela/6803) (água),
[6805](https://sidra.ibge.gov.br/tabela/6805) (esgoto) e [6892](https://sidra.ibge.gov.br/tabela/6892) (lixo).
As colunas estão descritas no [dicionário de dados](dicionario_de_dados.md).

## Como executar

Abra o notebook no Google Colab pelo link da primeira célula e rode todas as células. Ele baixa os dados direto da API
do IBGE. Se a API estiver fora do ar, usa a cópia salva em `dados/brutos/`.

No computador:

```bash
pip install -r requirements.txt
jupyter notebook u3_clustering/notebooks/01_coleta_saneamento.ipynb
```

O `requirements.txt` fica na raiz do repositório.
