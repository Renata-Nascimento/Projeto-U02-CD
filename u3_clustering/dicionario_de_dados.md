# Dicionário de dados: saneamento nos municípios do RN (2022)

**Arquivo:** `dados/tratados/saneamento_rn_2022.csv` · 167 linhas (uma por município) · 9 colunas · sem valores ausentes.
**Gerado por:** `notebooks/01_coleta_saneamento.ipynb`.

## Fonte

IBGE, **Censo Demográfico 2022**, SIDRA, variável 381 (_Domicílios particulares permanentes ocupados_). Acesso em
01/12/2026.

| Tema   | Tabela | Link                                  |
| ------ | ------ | ------------------------------------- |
| Água   | 6803   | https://sidra.ibge.gov.br/tabela/6803 |
| Esgoto | 6805   | https://sidra.ibge.gov.br/tabela/6805 |
| Lixo   | 6892   | https://sidra.ibge.gov.br/tabela/6892 |

**Unidade de análise:** o município. **Unidade da contagem:** o domicílio particular permanente ocupado (não são
pessoas).

## Colunas

| Coluna                  | Tipo    | Unidade     | Descrição                                                                                         | Origem ou cálculo                                                  | Usada no agrupamento? |
| ----------------------- | ------- | ----------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | --------------------- |
| `cod_ibge`              | inteiro | código      | Código do município no IBGE, com 7 dígitos                                                        | SIDRA (`D1C`)                                                      | Não (identificação)   |
| `municipio`             | texto   | nome        | Nome do município                                                                                 | SIDRA (`D1N`), sem a sigla do estado                               | Não (identificação)   |
| `domicilios_total`      | inteiro | domicílios  | Total de domicílios particulares permanentes ocupados                                             | categoria "Total" (72129, igual a 46292 e 10972)                   | Não (conferência)     |
| `domicilios_com_agua`   | inteiro | domicílios  | Domicílios com ligação à rede geral de distribuição de água, usando-a ou não como forma principal | tabela 6803: 72129 − 72153 ("Não possui ligação com a rede geral") | Não (conferência)     |
| `domicilios_com_esgoto` | inteiro | domicílios  | Domicílios com esgoto adequado (definição abaixo)                                                 | tabela 6805: 46290 + 72112                                         | Não (conferência)     |
| `domicilios_com_lixo`   | inteiro | domicílios  | Domicílios com lixo coletado                                                                      | tabela 6892: 2520 ("Coletado")                                     | Não (conferência)     |
| `agua_pct`              | decimal | % (0 a 100) | Percentual dos domicílios do município com ligação à rede geral de água                           | `domicilios_com_agua` ÷ `domicilios_total` × 100                   | **Sim**               |
| `esgoto_pct`            | decimal | % (0 a 100) | Percentual dos domicílios do município com esgoto adequado                                        | `domicilios_com_esgoto` ÷ `domicilios_total` × 100                 | **Sim**               |
| `lixo_pct`              | decimal | % (0 a 100) | Percentual dos domicílios do município com lixo coletado                                          | `domicilios_com_lixo` ÷ `domicilios_total` × 100                   | **Sim**               |

As porcentagens têm duas casas decimais.

## Definições

- **Água:** conta a **ligação** do domicílio à rede geral. Inclui "possui ligação e a utiliza como forma principal"
  (72144) e "possui ligação, mas utiliza principalmente outra forma" (72145), como poço ou carro-pipa. Não informa se
  a água chega com regularidade.
- **Esgoto adequado:** soma de "Rede geral, rede pluvial ou fossa ligada à rede" (46290) e "Fossa séptica ou fossa
  filtro não ligada à rede" (72112). Ficam de fora fossa rudimentar ou buraco, vala, rio, lago, córrego ou mar, outra
  forma e domicílios sem banheiro nem sanitário. **O nome "esgoto adequado" foi adotado pelo grupo**; não é uma
  categoria da tabela. Não informa se o esgoto é tratado.
- **Lixo coletado:** categoria "Coletado", que reúne o lixo coletado no domicílio por serviço de limpeza e o
  depositado em caçamba de serviço de limpeza. Ficam de fora lixo queimado, enterrado, jogado em terreno baldio,
  encosta ou área pública e outros destinos.

## Exemplo de leitura

Guamaré tem 4.911 domicílios ocupados. Desses, 1.872 têm ligação à rede de água: 1.872 ÷ 4.911 × 100 = **38,12%**.

## Resumo das porcentagens (167 municípios)

| Coluna       | Mínimo | Mediana | Máximo |
| ------------ | ------ | ------- | ------ |
| `agua_pct`   | 14,7   | 81,9    | 99,2   |
| `esgoto_pct` | 0,35   | 38,3    | 97,8   |
| `lixo_pct`   | 48,0   | 85,9    | 99,6   |

## Base padronizada

**Arquivo:** `dados/tratados/saneamento_rn_2022_padronizado.csv` · 167 linhas · 5 colunas · gerado pelo
`notebooks/02_preparacao.ipynb`.

| Coluna                         | Descrição                                                                                                                                                                                                                       |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cod_ibge`, `municipio`        | Identificação, iguais à base original                                                                                                                                                                                           |
| `agua_z`, `esgoto_z`, `lixo_z` | Valor padronizado (z-score) de `agua_pct`, `esgoto_pct` e `lixo_pct`: (valor − média) ÷ desvio padrão, com a média e o desvio dos 167 municípios. Unidade: desvios padrão (0 é a média do estado; −1 é um desvio padrão abaixo) |

## Base com os grupos

**Arquivo:** `dados/tratados/saneamento_rn_2022_grupos.csv` · 167 linhas · 4 colunas · gerado pelo
`notebooks/03_kmeans.ipynb`.

| Coluna | Descrição |
|---|---|
| `cod_ibge`, `municipio` | Identificação, iguais à base original |
| `grupo` | Grupo do K-Means com k = 4, numerado de 1 a 4 do saneamento médio mais alto para o mais baixo |
| `nome_grupo` | Nome do grupo: 1 = Saneamento mais completo; 2 = Água e lixo bons, falta esgoto; 3 = Pouca água, falta esgoto; 4 = Lixo e água abaixo da média |

## Outras fontes consultadas

A PNSB (IBGE) e o SINISA (Ministério das Cidades) foram consultados. O grupo manteve o Censo 2022 por trazer a
informação por domicílio, com a mesma metodologia para os 167 municípios.
