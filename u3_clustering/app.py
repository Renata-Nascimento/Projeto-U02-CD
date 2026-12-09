from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

st.set_page_config(
    page_title="Perfis de Saneamento do RN (2022) — Clustering & Verba per Capita",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme" not in st.session_state:
    st.session_state.theme = "light"


def toggle_theme():
    st.session_state.theme = "dark" if st.session_state.theme == "light" else "light"


IS_DARK = st.session_state.theme == "dark"
PLOTLY_TEMPLATE = "plotly_dark" if IS_DARK else "plotly_white"

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
:root {{
    --bg: {"#09090b" if IS_DARK else "#ffffff"};
    --bg-subtle: {"#0c0c0f" if IS_DARK else "#f9fafb"};
    --card: {"#111115" if IS_DARK else "#ffffff"};
    --border: {"#27272a" if IS_DARK else "#e4e4e7"};
    --text: {"#fafafa" if IS_DARK else "#09090b"};
    --text-muted: #71717a;
    --accent: #2563eb;
    --radius: 10px;
}}
html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"], .main, section[data-testid="stMain"] {{
    background-color: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', -apple-system, sans-serif !important;
}}
.block-container {{
    padding: 1.5rem 2.2rem 2.5rem !important;
    max-width: 1380px !important;
}}
.metric-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.15rem;
    transition: border-color 0.2s ease, transform 0.15s ease;
}}
.metric-card:hover {{
    border-color: var(--accent);
    transform: translateY(-1px);
}}
.metric-label {{
    font-size: 0.78rem;
    color: var(--text-muted);
    font-weight: 500;
}}
.metric-value {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text);
    margin-top: 0.2rem;
}}
.metric-sub {{
    font-size: 0.74rem;
    color: var(--text-muted);
    margin-top: 0.2rem;
}}
.chart-wrap {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 1rem 1.1rem 0.4rem;
    margin-bottom: 1rem;
}}
.chart-title {{
    font-size: 0.95rem;
    font-weight: 600;
    color: var(--text);
}}
.chart-subtitle {{
    font-size: 0.78rem;
    color: var(--text-muted);
    margin-bottom: 0.5rem;
}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

CORES = {
    1: "#1b9e77",
    2: "#7570b3",
    3: "#e6ab02",
    4: "#666666",
    5: "#d95f02",
}
SIMBOLOS = {
    1: "circle",
    2: "square",
    3: "triangle-up",
    4: "diamond",
    5: "cross",
}
NOMES_GRUPOS = {
    1: "1. Polos urbanos com melhor saneamento e menor pobreza",
    2: "2. Pequenos municípios com saneamento completo",
    3: "3. Água e lixo bons, falta esgoto e alta pobreza",
    4: "4. Déficit generalizado com lixo crítico",
    5: "5. Pequenos municípios com déficit severo de água e esgoto",
}
ORDEM_PORTE = ["até 5 mil", "5–10 mil", "10–20 mil", "20–50 mil", "mais de 50 mil"]


APP_DIR = Path(__file__).resolve().parent
REPO_DIR = APP_DIR.parent
RAW_RAIZ = "https://raw.githubusercontent.com/Renata-Nascimento/Projeto-U02-CD/main/"


def ler_csv_repo(nome_arquivo, caminhos_relativos=()):
    """Procura o CSV na pasta do app, em subpastas do repositório ou via GitHub raw."""
    candidatos = [
        APP_DIR / nome_arquivo,
        APP_DIR / "dados" / "tratados" / nome_arquivo,
        Path.cwd() / nome_arquivo,
    ]
    for rel in caminhos_relativos:
        candidatos.append(APP_DIR / rel)
        candidatos.append(REPO_DIR / rel)
    for caminho in candidatos:
        if caminho.is_file():
            return pd.read_csv(caminho)
    for rel in caminhos_relativos:
        try:
            return pd.read_csv(RAW_RAIZ + rel)
        except Exception:
            continue
    raise FileNotFoundError(f"Arquivo não encontrado: {nome_arquivo}")


@st.cache_data
def carregar_dados():
    u2 = ler_csv_repo(
        "04_base_unificada_2020_2023.csv",
        ("resultado_final/saida/04_base_unificada_2020_2023.csv",),
    )

    try:
        base = ler_csv_repo("saneamento_rn_2022_expandido.csv", ("u3_clustering/dados/tratados/saneamento_rn_2022_expandido.csv",))
        pad = ler_csv_repo("saneamento_rn_2022_expandido_padronizado.csv", ("u3_clustering/dados/tratados/saneamento_rn_2022_expandido_padronizado.csv",))
        grupos = ler_csv_repo("saneamento_rn_2022_expandido_grupos.csv", ("u3_clustering/dados/tratados/saneamento_rn_2022_expandido_grupos.csv",))
    except FileNotFoundError:
        saneamento = ler_csv_repo("saneamento_rn_2022.csv", ("dados/tratados/saneamento_rn_2022.csv", "u3_clustering/dados/tratados/saneamento_rn_2022.csv"))
        renda = ler_csv_repo("censo2022_renda_rn.csv", ("dados/ibge/censo2022_renda_rn.csv",))
        base = (
            saneamento[["cod_ibge", "municipio", "agua_pct", "esgoto_pct", "lixo_pct"]]
            .merge(renda[["cod_ibge", "pct_ate_meio_sm_censo"]], on="cod_ibge", how="inner")
            .merge(u2[["cod_ibge", "populacao"]], on="cod_ibge", how="inner")
        )
        X_raw = base[["agua_pct", "esgoto_pct", "lixo_pct", "pct_ate_meio_sm_censo"]].copy()
        X_raw["log_populacao"] = np.log1p(base["populacao"])
        Z_calc = StandardScaler().fit_transform(X_raw)
        pad = pd.concat(
            [base[["cod_ibge", "municipio"]], pd.DataFrame(Z_calc, columns=["agua_z", "esgoto_z", "lixo_z", "pobreza_z", "log_pop_z"])],
            axis=1,
        )
        rot_raw = KMeans(n_clusters=5, n_init=20, random_state=8).fit_predict(Z_calc)
        ordem = base[["agua_pct", "esgoto_pct", "lixo_pct"]].mean(axis=1).groupby(rot_raw).mean().sort_values(ascending=False).index
        mapa = {antigo: i + 1 for i, antigo in enumerate(ordem)}
        rotulos = np.array([mapa[r] for r in rot_raw])
        grupos = base[["cod_ibge", "municipio"]].assign(
            grupo=rotulos,
            nome_grupo=pd.Series(rotulos).map(lambda g: NOMES_GRUPOS[g].split(". ", 1)[1]),
        )

    df = (
        base.merge(grupos[["cod_ibge", "grupo", "nome_grupo"]], on="cod_ibge", how="inner")
        .merge(
            u2[
                [
                    "cod_ibge",
                    "mesorregiao",
                    "porte",
                    "total_pc_ano",
                    "rep_pc_ano",
                    "conv_pc_ano",
                    "emendas_sem_conv_pc_ano",
                    "destaque",
                ]
            ],
            on="cod_ibge",
            how="inner",
        )
    )
    df["grupo_label"] = df["grupo"].map(NOMES_GRUPOS)

    cols_z = ["agua_z", "esgoto_z", "lixo_z", "pobreza_z", "log_pop_z"]
    Z = pad[cols_z].to_numpy()
    pca = PCA(n_components=2).fit(Z)
    comp = pca.transform(Z)
    df["PC1"] = comp[:, 0]
    df["PC2"] = comp[:, 1]

    # Curvas de escolha de k (k=1..10) nos dados padronizados
    ks = list(range(1, 11))
    inercias, silhuetas = [], []
    for k in ks:
        m = KMeans(n_clusters=k, n_init=20, random_state=8).fit(Z)
        inercias.append(m.inertia_)
        silhuetas.append(silhouette_score(Z, m.labels_) if k > 1 else np.nan)
    quedas = [
        (1 - inercias[i] / inercias[i - 1]) * 100 if i > 0 else np.nan
        for i in range(len(inercias))
    ]
    metricas_k = pd.DataFrame(
        {"k": ks, "inercia": inercias, "queda_pct": quedas, "silhueta": silhuetas}
    )

    cargas_pca = pd.DataFrame(
        pca.components_,
        index=["PC1", "PC2"],
        columns=["Água (%)", "Esgoto (%)", "Lixo (%)", "Pobreza (%)", "log(População)"],
    ).round(3)

    return df, metricas_k, pca.explained_variance_ratio_ * 100, cargas_pca


def metric_card(label, value, sub=""):
    sub_html = f'<div class="metric-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def intervalo_txt(s, casas=1):
    fmt = f"{{:.{casas}f}}"
    return f"{fmt.format(s.median())} ({fmt.format(s.quantile(0.25))}–{fmt.format(s.quantile(0.75))})"


df, metricas_k, var_exp, cargas_pca = carregar_dados()

# --- Cabeçalho ---
col_head, col_theme = st.columns([9, 1])
with col_head:
    st.title("Quais perfis de saneamento e vulnerabilidade existem no RN — e a verba per capita acompanha esses perfis?")
    st.caption(
        "Agrupamento K-Means (k = 5) dos 167 municípios do Rio Grande do Norte usando água, esgoto, lixo, "
        "pobreza (≤ ½ SM) e população (log1p), cruzado com a variável externa de verba per capita (2020–2023)."
    )
with col_theme:
    st.write("")
    st.button("🌙 Tema" if not IS_DARK else "☀️ Tema", on_click=toggle_theme, use_container_width=True)

# --- Barra lateral (seleção vazia = todos) ---
with st.sidebar:
    st.header("Filtros")
    st.caption("Seleção vazia equivale a incluir todos os registros.")

    grupos_sel = st.multiselect(
        "Grupos (perfis)",
        options=[NOMES_GRUPOS[g] for g in sorted(NOMES_GRUPOS)],
        default=[],
    )
    meso_sel = st.multiselect(
        "Mesorregião",
        options=sorted(df["mesorregiao"].unique()),
        default=[],
    )
    porte_sel = st.multiselect(
        "Porte populacional",
        options=[p for p in ORDEM_PORTE if p in df["porte"].unique()],
        default=[],
    )
    destaque_sel = st.selectbox(
        "Cidades em destaque financeiro (U2)",
        options=["Todos os municípios", "Apenas cidades em destaque (U2)", "Demais municípios"],
        index=0,
    )

df_filt = df.copy()
if grupos_sel:
    df_filt = df_filt[df_filt["grupo_label"].isin(grupos_sel)]
if meso_sel:
    df_filt = df_filt[df_filt["mesorregiao"].isin(meso_sel)]
if porte_sel:
    df_filt = df_filt[df_filt["porte"].isin(porte_sel)]
if destaque_sel == "Apenas cidades em destaque (U2)":
    df_filt = df_filt[df_filt["destaque"]]
elif destaque_sel == "Demais municípios":
    df_filt = df_filt[~df_filt["destaque"]]

if df_filt.empty:
    st.warning("Nenhum município encontrado para a combinação atual de filtros.")
    st.stop()

# --- KPIs do recorte filtrado ---
k1, k2, k3, k4, k5, k6 = st.columns(6)
with k1:
    metric_card("Municípios", f"{len(df_filt)} / 167", f"{len(df_filt) / 167 * 100:.0f}% do RN")
with k2:
    metric_card("Água (mediana)", f"{df_filt['agua_pct'].median():.1f}%", f"Geral: {df['agua_pct'].median():.1f}%")
with k3:
    metric_card("Esgoto (mediana)", f"{df_filt['esgoto_pct'].median():.1f}%", f"Geral: {df['esgoto_pct'].median():.1f}%")
with k4:
    metric_card("Lixo (mediana)", f"{df_filt['lixo_pct'].median():.1f}%", f"Geral: {df['lixo_pct'].median():.1f}%")
with k5:
    metric_card("Pobreza ≤ ½ SM", f"{df_filt['pct_ate_meio_sm_censo'].median():.1f}%", f"Pop. med.: {int(df_filt['populacao'].median()):,}".replace(",", "."))
with k6:
    metric_card("Verba per capita", f"R$ {df_filt['total_pc_ano'].median():,.0f}".replace(",", "."), "mediana R$/hab/ano")

st.write("")

tab_grupos, tab_verba, tab_metodo = st.tabs(
    ["📊 Perfis e Dispersão (PCA 2D)", "💰 Variável Externa: Verba per Capita", "📐 Justificativa do k e Metodologia"]
)

# --- ABA 1: Perfis e Dispersão ---
with tab_grupos:
    col_left, col_right = st.columns([1.35, 1])

    with col_left:
        st.markdown(
            f"""<div class="chart-wrap">
            <div class="chart-title">Dispersão dos Grupos no Espaço PCA 2D (ou eixos originais)</div>
            <div class="chart-subtitle">PC1 ({var_exp[0]:.1f}%) + PC2 ({var_exp[1]:.1f}%) = {var_exp.sum():.1f}% da variância; cor e símbolo identificam cada grupo.</div>""",
            unsafe_allow_html=True,
        )
        eixos_opcoes = {
            "PCA 2D (PC1 × PC2)": ("PC1", "PC2", f"PC1 ({var_exp[0]:.1f}%): saneamento geral e porte vs. pobreza", f"PC2 ({var_exp[1]:.1f}%): água e pobreza × esgoto"),
            "Esgoto (%) × Água (%)": ("esgoto_pct", "agua_pct", "Esgoto adequado (%)", "Ligação à rede de água (%)"),
            "Esgoto (%) × Lixo (%)": ("esgoto_pct", "lixo_pct", "Esgoto adequado (%)", "Lixo coletado (%)"),
            "Pobreza (%) × Esgoto (%)": ("pct_ate_meio_sm_censo", "esgoto_pct", "Pobreza ≤ ½ SM (%)", "Esgoto adequado (%)"),
        }
        eixo_escolhido = st.selectbox("Eixos do gráfico de dispersão:", list(eixos_opcoes.keys()), index=0)
        x_col, y_col, x_lbl, y_lbl = eixos_opcoes[eixo_escolhido]

        fig_scatter = px.scatter(
            df_filt.sort_values("grupo"),
            x=x_col,
            y=y_col,
            color="grupo_label",
            symbol="grupo_label",
            color_discrete_map={NOMES_GRUPOS[g]: CORES[g] for g in CORES},
            symbol_map={NOMES_GRUPOS[g]: SIMBOLOS[g] for g in SIMBOLOS},
            hover_name="municipio",
            hover_data={
                "grupo_label": False,
                "mesorregiao": True,
                "populacao": ":,",
                "agua_pct": ":.1f",
                "esgoto_pct": ":.1f",
                "lixo_pct": ":.1f",
                "pct_ate_meio_sm_censo": ":.1f",
                "total_pc_ano": ":,.0f",
                "PC1": False,
                "PC2": False,
            },
            labels={
                "mesorregiao": "Mesorregião",
                "populacao": "População",
                "agua_pct": "Água (%)",
                "esgoto_pct": "Esgoto (%)",
                "lixo_pct": "Lixo (%)",
                "pct_ate_meio_sm_censo": "Pobreza (%)",
                "total_pc_ano": "Verba total (R$/hab/ano)",
            },
            template=PLOTLY_TEMPLATE,
            height=470,
        )
        fig_scatter.update_traces(marker=dict(size=9, line=dict(width=0.7, color="white")))
        fig_scatter.update_layout(
            xaxis_title=x_lbl,
            yaxis_title=y_lbl,
            legend_title="Grupo",
            legend=dict(orientation="h", yanchor="top", y=-0.18, xanchor="left", x=0),
            margin=dict(l=10, r=10, t=15, b=10),
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown(
            """<div class="chart-wrap">
            <div class="chart-title">Comparação das Medianas por Grupo (Radar Normalizado)</div>
            <div class="chart-subtitle">Escala relativa ao mínimo e máximo das medianas dos grupos filtrados.</div>""",
            unsafe_allow_html=True,
        )
        med_g = df_filt.groupby("grupo")[["agua_pct", "esgoto_pct", "lixo_pct", "pct_ate_meio_sm_censo", "total_pc_ano"]].median()
        fig_bar = go.Figure()
        for var, nome_var in [("agua_pct", "Água (%)"), ("esgoto_pct", "Esgoto (%)"), ("lixo_pct", "Lixo (%)"), ("pct_ate_meio_sm_censo", "Pobreza (%)")]:
            fig_bar.add_trace(
                go.Bar(
                    name=nome_var,
                    x=[f"Grupo {g}" for g in med_g.index],
                    y=med_g[var].round(1),
                    text=med_g[var].round(1),
                    textposition="auto",
                )
            )
        fig_bar.update_layout(
            barmode="group",
            template=PLOTLY_TEMPLATE,
            yaxis_title="% (mediana)",
            height=470,
            legend=dict(orientation="h", yanchor="top", y=-0.15, x=0),
            margin=dict(l=10, r=10, t=15, b=10),
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("Tabela de Perfis dos Grupos — Mediana (Q1–Q3)")
    linhas_perfil = []
    for g in sorted(df_filt["grupo"].unique()):
        sub = df_filt[df_filt["grupo"] == g]
        linhas_perfil.append(
            {
                "Grupo": NOMES_GRUPOS[g],
                "n": len(sub),
                "Água (%)": intervalo_txt(sub["agua_pct"]),
                "Esgoto (%)": intervalo_txt(sub["esgoto_pct"]),
                "Lixo (%)": intervalo_txt(sub["lixo_pct"]),
                "Pobreza ≤ ½ SM (%)": intervalo_txt(sub["pct_ate_meio_sm_censo"]),
                "População (hab.)": intervalo_txt(sub["populacao"], casas=0),
                "Verba total (R$/hab/ano)": intervalo_txt(sub["total_pc_ano"], casas=0),
            }
        )
    linhas_perfil.append(
        {
            "Grupo": "Recorte selecionado (geral)",
            "n": len(df_filt),
            "Água (%)": intervalo_txt(df_filt["agua_pct"]),
            "Esgoto (%)": intervalo_txt(df_filt["esgoto_pct"]),
            "Lixo (%)": intervalo_txt(df_filt["lixo_pct"]),
            "Pobreza ≤ ½ SM (%)": intervalo_txt(df_filt["pct_ate_meio_sm_censo"]),
            "População (hab.)": intervalo_txt(df_filt["populacao"], casas=0),
            "Verba total (R$/hab/ano)": intervalo_txt(df_filt["total_pc_ano"], casas=0),
        }
    )
    st.dataframe(pd.DataFrame(linhas_perfil), use_container_width=True, hide_index=True)

# --- ABA 2: Variável Externa (Verba per Capita) ---
with tab_verba:
    col_v1, col_v2 = st.columns([1.15, 1])

    with col_v1:
        st.markdown(
            """<div class="chart-wrap">
            <div class="chart-title">Verba Total por Habitante/Ano por Grupo</div>
            <div class="chart-subtitle">Escala logarítmica destaca a dispersão e os outliers financeiros (ex.: Guamaré, R$ 13.330/hab/ano).</div>""",
            unsafe_allow_html=True,
        )
        usar_log_verba = st.checkbox("Usar escala logarítmica no eixo de verba", value=True)
        fig_box_v = px.box(
            df_filt.sort_values("grupo"),
            x="grupo",
            y="total_pc_ano",
            color="grupo_label",
            color_discrete_map={NOMES_GRUPOS[g]: CORES[g] for g in CORES},
            points="all",
            hover_name="municipio",
            hover_data={"populacao": ":,", "esgoto_pct": ":.1f", "agua_pct": ":.1f", "grupo_label": False},
            labels={"grupo": "Grupo", "total_pc_ano": "Verba total (R$/hab/ano)"},
            log_y=usar_log_verba,
            template=PLOTLY_TEMPLATE,
            height=430,
        )
        fig_box_v.add_hline(
            y=df["total_pc_ano"].median(),
            line_dash="dash",
            line_color="gray",
            annotation_text=f"Mediana estadual: R$ {df['total_pc_ano'].median():,.0f}".replace(",", "."),
        )
        fig_box_v.update_layout(showlegend=False, margin=dict(l=10, r=10, t=15, b=10))
        st.plotly_chart(fig_box_v, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_v2:
        st.markdown(
            """<div class="chart-wrap">
            <div class="chart-title">Verba per Capita × Cobertura de Esgoto (%)</div>
            <div class="chart-subtitle">Relação direta entre recurso financeiro recebido e o principal gargalo sanitário.</div>""",
            unsafe_allow_html=True,
        )
        fig_sv = px.scatter(
            df_filt.sort_values("grupo"),
            x="esgoto_pct",
            y="total_pc_ano",
            color="grupo_label",
            symbol="grupo_label",
            color_discrete_map={NOMES_GRUPOS[g]: CORES[g] for g in CORES},
            symbol_map={NOMES_GRUPOS[g]: SIMBOLOS[g] for g in SIMBOLOS},
            log_y=usar_log_verba,
            hover_name="municipio",
            hover_data={"populacao": ":,", "agua_pct": ":.1f", "lixo_pct": ":.1f", "pct_ate_meio_sm_censo": ":.1f", "grupo_label": False},
            labels={"esgoto_pct": "Esgoto adequado (%)", "total_pc_ano": "Verba total (R$/hab/ano)"},
            template=PLOTLY_TEMPLATE,
            height=430,
        )
        fig_sv.update_traces(marker=dict(size=9, line=dict(width=0.7, color="white")))
        fig_sv.update_layout(showlegend=False, margin=dict(l=10, r=10, t=15, b=10))
        st.plotly_chart(fig_sv, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Teste de Kruskal-Wallis no recorte filtrado (quando há >=2 grupos)
    grupos_presentes = sorted(df_filt["grupo"].unique())
    if len(grupos_presentes) >= 2:
        st.subheader("Comparação Financeira por Grupo (Medianas em R$/hab/ano e Teste de Kruskal-Wallis)")
        col_t1, col_t2 = st.columns([1.3, 1])
        with col_t1:
            tab_fin = (
                df_filt.groupby("grupo")[["total_pc_ano", "rep_pc_ano", "conv_pc_ano", "emendas_sem_conv_pc_ano"]]
                .median()
                .round(0)
                .astype(int)
            )
            tab_fin.insert(0, "Nome do grupo", [NOMES_GRUPOS[g] for g in tab_fin.index])
            tab_fin.columns = ["Grupo", "Total (R$/hab/ano)", "Repasses", "Convênios", "Emendas s/ conv."]
            st.dataframe(tab_fin, use_container_width=True, hide_index=True)
        with col_t2:
            testes = []
            for col, nome in [
                ("total_pc_ano", "Total (R$/hab/ano)"),
                ("rep_pc_ano", "Repasses (R$/hab/ano)"),
                ("conv_pc_ano", "Convênios (R$/hab/ano)"),
                ("emendas_sem_conv_pc_ano", "Emendas sem convênio"),
            ]:
                amostras = [df_filt.loc[df_filt["grupo"] == g, col] for g in grupos_presentes]
                if all(len(a) > 0 for a in amostras):
                    h_stat, p_val = stats.kruskal(*amostras)
                    testes.append(
                        {
                            "Variável externa": nome,
                            "H": round(h_stat, 2),
                            "p-valor": round(p_val, 4),
                            "Diferença (p < 0,05)": "Sim" if p_val < 0.05 else "Não",
                        }
                    )
            st.dataframe(pd.DataFrame(testes), use_container_width=True, hide_index=True)

    st.subheader("Consulta por Município (ordenado por Verba per Capita)")
    busca = st.text_input("Buscar município pelo nome:", "")
    df_tab = df_filt[df_filt["municipio"].str.contains(busca, case=False, na=False)] if busca else df_filt
    cols_show = [
        "municipio",
        "grupo_label",
        "mesorregiao",
        "populacao",
        "agua_pct",
        "esgoto_pct",
        "lixo_pct",
        "pct_ate_meio_sm_censo",
        "total_pc_ano",
        "rep_pc_ano",
        "conv_pc_ano",
        "emendas_sem_conv_pc_ano",
    ]
    st.dataframe(
        df_tab[cols_show]
        .sort_values("total_pc_ano", ascending=False)
        .rename(
            columns={
                "municipio": "Município",
                "grupo_label": "Grupo",
                "mesorregiao": "Mesorregião",
                "populacao": "População",
                "agua_pct": "Água (%)",
                "esgoto_pct": "Esgoto (%)",
                "lixo_pct": "Lixo (%)",
                "pct_ate_meio_sm_censo": "Pobreza (%)",
                "total_pc_ano": "Verba Total (R$/hab/ano)",
                "rep_pc_ano": "Repasses",
                "conv_pc_ano": "Convênios",
                "emendas_sem_conv_pc_ano": "Emendas s/ conv.",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

# --- ABA 3: Justificativa de k, Fonte e Limitações ---
with tab_metodo:
    st.subheader("Justificativa da Escolha do Número de Grupos (k = 5)")
    st.write(
        "Com as 5 variáveis padronizadas (`agua_pct`, `esgoto_pct`, `lixo_pct`, `pct_ate_meio_sm_censo` e `log1p(populacao)`), "
        "o ponto `k = 4` apresenta queda simultânea na redução de inércia (**12,0%**) e na silhueta (**0,191**). "
        "Já **`k = 5`** recupera a silhueta média para **0,214** (praticamente empatada com o máximo de `k = 2` = 0,217) com queda de inércia de **12,8%** "
        "(antes de cair para 10,7% em `k = 6`), **71,9%** de concordância com o agrupamento hierárquico de Ward e **5 perfis claramente interpretáveis**."
    )

    fig_k = make_subplots(rows=1, cols=3, subplot_titles=("Cotovelo: inércia", "Queda percentual da inércia (%)", "Silhueta média"))
    fig_k.add_trace(go.Scatter(x=metricas_k["k"], y=metricas_k["inercia"], mode="lines+markers", name="Inércia"), row=1, col=1)
    fig_k.add_trace(go.Scatter(x=metricas_k["k"][1:], y=metricas_k["queda_pct"][1:], mode="lines+markers", name="Queda %", line=dict(color="#16a34a")), row=1, col=2)
    fig_k.add_trace(go.Scatter(x=metricas_k["k"][1:], y=metricas_k["silhueta"][1:], mode="lines+markers", name="Silhueta", line=dict(color="#dc2626")), row=1, col=3)
    for c in [1, 2, 3]:
        fig_k.add_vline(x=5, line_dash="dot", line_color="gray", row=1, col=c)
        fig_k.update_xaxes(title_text="k", dtick=1, row=1, col=c)
    fig_k.update_layout(showlegend=False, template=PLOTLY_TEMPLATE, height=360, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig_k, use_container_width=True)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.markdown("**Cargas dos Componentes Principais (PCA 2D)**")
        st.dataframe(cargas_pca, use_container_width=True)
    with col_m2:
        st.markdown("**Fontes dos Dados e Limitações Conhecidas**")
        st.markdown(
            """
            - **Fontes:** IBGE — Censo Demográfico 2022 (SIDRA tabelas **6803** água, **6805** esgoto, **6892** lixo e `censo2022_renda_rn.csv`); dados financeiros e demográficos da U2 (`04_base_unificada_2020_2023.csv`, médias 2020–2023 em R$ de 2023).
            - **Limitação 1 — Acesso vs. qualidade:** o Censo mede ligação à rede/coleta ou existência de fossa séptica, mas não mede regularidade da água nem tratamento efetivo do esgoto.
            - **Limitação 2 — Sobreposição contínua:** a silhueta média de **0,214** indica sobreposição natural nas fronteiras entre municípios de indicadores contínuos.
            - **Limitação 3 — Defasagem e causalidade:** o saneamento é de 2022 e a verba per capita refere-se a 2020–2023; associação estatística não implica causalidade direta.
            """
        )
