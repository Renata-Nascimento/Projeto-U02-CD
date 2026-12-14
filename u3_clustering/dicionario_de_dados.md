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

## Base com 5 variáveis (modelo final)

**Arquivo:** `dados/tratados/saneamento_rn_2022_expandido.csv` · 167 linhas · 7 colunas · gerado pelo
`notebooks/05_kmeans_saneamento_pop_pobreza.ipynb`.

| Coluna | Tipo | Unidade | Descrição | Fonte |
|---|---|---|---|---|
| `cod_ibge`, `municipio` | inteiro, texto | código, nome | Identificação | IBGE |
| `agua_pct`, `esgoto_pct`, `lixo_pct` | decimal | % (0 a 100) | Iguais à base de saneamento acima | IBGE, Censo 2022 (notebook 01) |
| `pct_ate_meio_sm_censo` | decimal | % (0 a 100) | Percentual da população com rendimento domiciliar por pessoa de até ½ salário mínimo (soma de "sem rendimento", "até ¼" e "de ¼ a ½" salário mínimo) | IBGE, Censo 2022; arquivo `dados/ibge/censo2022_renda_rn.csv` da U2 |
| `populacao` | inteiro | habitantes | População residente | IBGE, Censo 2022; base unificada da U2 (`resultado_final/saida/04_base_unificada_2020_2023.csv`) |

No agrupamento, a população entra como `log1p(populacao)` (logaritmo de 1 + população), porque é muito assimétrica.

## Base padronizada com 5 variáveis

**Arquivo:** `dados/tratados/saneamento_rn_2022_expandido_padronizado.csv` · 167 linhas · 7 colunas · gerado pelo
`notebooks/05_kmeans_saneamento_pop_pobreza.ipynb`.

| Coluna | Descrição |
|---|---|
| `cod_ibge`, `municipio` | Identificação |
| `agua_z`, `esgoto_z`, `lixo_z`, `pobreza_z`, `log_pop_z` | z-score de `agua_pct`, `esgoto_pct`, `lixo_pct`, `pct_ate_meio_sm_censo` e `log1p(populacao)`. Unidade: desvios padrão (0 é a média do estado) |

## Base com os grupos do modelo final

**Arquivo:** `dados/tratados/saneamento_rn_2022_expandido_grupos.csv` · 167 linhas · 4 colunas · gerado pelo
`notebooks/05_kmeans_saneamento_pop_pobreza.ipynb`.

| Coluna | Descrição |
|---|---|
| `cod_ibge`, `municipio` | Identificação |
| `grupo` | Grupo do K-Means com k = 5, numerado de 1 a 5 do saneamento médio (água, esgoto e lixo) mais alto para o mais baixo |
| `nome_grupo` | 1 = Polos urbanos com melhor saneamento e menor pobreza; 2 = Pequenos municípios com saneamento completo; 3 = Água e lixo bons, falta esgoto e alta pobreza; 4 = Déficit generalizado com lixo crítico; 5 = Pequenos municípios com déficit severo de água e esgoto |

## Variáveis externas

**Arquivo:** `dados/tratados/variaveis_externas_rn.csv` · 167 linhas · 15 colunas · sem valores ausentes · gerado pelo
`notebooks/06_variaveis_externas_e_metas.ipynb`. Nenhuma destas variáveis entra no agrupamento: elas são usadas depois,
para testar hipóteses sobre os grupos.

| Coluna | Tipo | Unidade | Descrição | Fonte |
|---|---|---|---|---|
| `cod_ibge`, `municipio` | inteiro, texto | código, nome | Identificação | IBGE |
| `mesorregiao` | texto | categoria | Mesorregião geográfica (Oeste, Central, Agreste ou Leste Potiguar) | IBGE, API de Localidades: https://servicodados.ibge.gov.br/api/v1/localidades/estados/24/municipios |
| `populacao_censo` | inteiro | pessoas | População residente total | IBGE, Censo 2022, SIDRA tabela 9923 (https://sidra.ibge.gov.br/tabela/9923), variável 93, categoria Total (6795) |
| `populacao_urbana` | inteiro | pessoas | População residente em área urbana | Mesma tabela, categoria Urbana (1) |
| `urbanizacao_pct` | decimal | % (0 a 100) | Grau de urbanização: `populacao_urbana` ÷ `populacao_censo` × 100 | Calculado |
| `nascidos_vivos_2019_2023` | inteiro | nascidos vivos | Soma dos nascidos vivos de 2019 a 2023 (pelo município de residência da mãe) | Ministério da Saúde, DATASUS (SINASC), via API de pesquisas do IBGE, pesquisa 39, indicador 78159 |
| `obitos_menor_1_ano_2019_2023` | inteiro | óbitos | Soma dos óbitos de menores de 1 ano de 2019 a 2023 (pelo município de residência) | Ministério da Saúde, DATASUS (SIM), via API de pesquisas do IBGE, pesquisa 39, indicador 78160 |
| `mortalidade_infantil_2019_2023` | decimal | óbitos por mil nascidos vivos | `obitos_menor_1_ano_2019_2023` ÷ `nascidos_vivos_2019_2023` × 1.000 | Calculado |
| `porte` | texto | categoria | Faixa de população (até 5 mil, 5–10 mil, 10–20 mil, 20–50 mil, mais de 50 mil) | Base unificada da U2 |
| `cidade_em_destaque_u2` | lógico | verdadeiro/falso | Uma das 6 cidades que mais recebem dinheiro por habitante na U2 | Base unificada da U2 |
| `total_pc_ano` | decimal | R$ de 2023 por habitante por ano | Dinheiro recebido pela prefeitura, média de 2020 a 2023 (repasses + convênios + emendas) | Base unificada da U2 (SEFAZ/RN, Portal da Transparência, Transferegov e Controladoria-Geral do RN) |
| `rep_pc_ano` | decimal | R$ de 2023 por habitante por ano | Repasses obrigatórios do Estado | Idem |
| `conv_pc_ano` | decimal | R$ de 2023 por habitante por ano | Convênios federais e estaduais | Idem |
| `emendas_sem_conv_pc_ano` | decimal | R$ de 2023 por habitante por ano | Emendas parlamentares que não chegaram por convênio (Pix e outras) | Idem |

As respostas das APIs ficam sem alteração em `dados/brutos/`: `sidra_9923_urbanizacao_rn_2022.json`,
`ibge_localidades_municipios_rn.json` e `ibge_pesquisa39_mortalidade_infantil_rn.json`. Acesso em 13/12/2026.

O contorno dos municípios usado no mapa do notebook 05 fica em `dados/brutos/ibge_malha_municipios_rn.json` (IBGE, API
de Malhas Territoriais: https://servicodados.ibge.gov.br/api/v3/malhas/estados/24?formato=application/vnd.geo%2Bjson&intrarregiao=municipio&qualidade=intermediaria).
Acesso em 14/12/2026.

## Outras fontes consultadas

A PNSB (IBGE) e o SINISA (Ministério das Cidades) foram consultados. O grupo manteve o Censo 2022 por trazer a
informação por domicílio, com a mesma metodologia para os 167 municípios.
