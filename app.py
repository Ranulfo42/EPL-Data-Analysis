"""Dashboard interativo da Premier League (Período 2000-2025)"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ARQUIVO = Path(__file__).resolve().parent / "epl_final.csv"


ESTATISTICAS = {
    "gols_pro": ("FullTimeHomeGoals", "FullTimeAwayGoals"),
    "chutes": ("HomeShots", "AwayShots"),
    "chutes_no_gol": ("HomeShotsOnTarget", "AwayShotsOnTarget"),
    "escanteios": ("HomeCorners", "AwayCorners"),
    "faltas": ("HomeFouls", "AwayFouls"),
    "amarelos": ("HomeYellowCards", "AwayYellowCards"),
    "vermelhos": ("HomeRedCards", "AwayRedCards"),
}

METRICAS = {
    "Pontos por jogo": "pontos",
    "Gols marcados por jogo": "gols_pro",
    "Gols sofridos por jogo": "gols_contra",
    "Chutes por jogo": "chutes",
    "Chutes no gol por jogo": "chutes_no_gol",
    "Escanteios por jogo": "escanteios",
    "Faltas por jogo": "faltas",
    "Cartões amarelos por jogo": "amarelos",
    "Cartões vermelhos por jogo": "vermelhos",
}



EFICIENCIA = {
    "% de chutes no gol": ("chutes_no_gol", "chutes", 100),
    "Gols por chute no gol": ("gols_pro", "chutes_no_gol", 1),
}


@st.cache_data
def carregar_dados(caminho):
    """Lê o CSV e devolve uma linha por time em cada partida."""
    jogos = pd.read_csv(caminho, sep=";", parse_dates=["MatchDate"])
    lados = []
    for i, (local, time, adversario) in enumerate(
        [("Casa", "HomeTeam", "AwayTeam"), ("Fora", "AwayTeam", "HomeTeam")]
    ):
        lado = pd.DataFrame({
            "temporada": jogos["Season"],
            "data": jogos["MatchDate"],
            "time": jogos[time],
            "adversario": jogos[adversario],
            "local": local,
        })
        for nome, colunas in ESTATISTICAS.items():
            lado[nome] = jogos[colunas[i]]
        lado["gols_contra"] = jogos[ESTATISTICAS["gols_pro"][1 - i]]
        lados.append(lado)

    df = pd.concat(lados, ignore_index=True)
    saldo = df["gols_pro"] - df["gols_contra"]
    df["resultado"] = "Empate"
    df.loc[saldo > 0, "resultado"] = "Vitória"
    df.loc[saldo < 0, "resultado"] = "Derrota"
    df["pontos"] = df["resultado"].map({"Vitória": 3, "Empate": 1, "Derrota": 0})
    return df


def calcular_metrica(df, grupos, metrica):
    """Calcula a métrica escolhida para cada grupo, na coluna 'valor'."""
    if metrica in EFICIENCIA:
        numerador, denominador, fator = EFICIENCIA[metrica]
        # razão entre os totais: jogos com mais chutes pesam mais
        totais = df.groupby(grupos)[[numerador, denominador]].sum()
        valor = fator * totais[numerador] / totais[denominador].where(totais[denominador] > 0)
    else:
        valor = df.groupby(grupos)[METRICAS[metrica]].mean()
    return valor.rename("valor").reset_index()


def resumo(df):
    """Tabela com os totais de cada time no recorte escolhido."""
    t = df.groupby("time").agg(
        Jogos=("pontos", "size"),
        V=("resultado", lambda r: (r == "Vitória").sum()),
        E=("resultado", lambda r: (r == "Empate").sum()),
        D=("resultado", lambda r: (r == "Derrota").sum()),
        Pontos=("pontos", "sum"),
        GP=("gols_pro", "sum"),
        GC=("gols_contra", "sum"),
        Amarelos=("amarelos", "sum"),
        Vermelhos=("vermelhos", "sum"),
    )
    for nome in EFICIENCIA:
        t[nome] = calcular_metrica(df, "time", nome).set_index("time")["valor"].round(2)
    t["SG"] = t["GP"] - t["GC"]
    t["Aproveitamento (%)"] = (100 * t["Pontos"] / (3 * t["Jogos"])).round(1)
    return t.sort_values("Aproveitamento (%)", ascending=False)


def confronto_direto(dados, time_a, time_b):
    """Mostra o retrospecto entre dois times, do ponto de vista do primeiro."""
    st.subheader(f"Confronto direto: {time_a} x {time_b}")
    jogos = dados[(dados["time"] == time_a) & (dados["adversario"] == time_b)]
    if jogos.empty:
        st.info("Esses times não se enfrentaram com os filtros atuais.")
        return

    contagem = jogos["resultado"].value_counts()
    colunas = st.columns(4)
    colunas[0].metric("Jogos", len(jogos))
    colunas[1].metric(f"Vitórias {time_a}", int(contagem.get("Vitória", 0)))
    colunas[2].metric("Empates", int(contagem.get("Empate", 0)))
    colunas[3].metric(f"Vitórias {time_b}", int(contagem.get("Derrota", 0)))

    colunas = st.columns(4)
    colunas[1].metric(f"Gols {time_a}", int(jogos["gols_pro"].sum()))
    colunas[3].metric(f"Gols {time_b}", int(jogos["gols_contra"].sum()))

    jogos = jogos.sort_values("data", ascending=False)
    tabela = pd.DataFrame({
        "Data": jogos["data"],
        "Temporada": jogos["temporada"],
        "Mandante": jogos["time"].where(jogos["local"] == "Casa", jogos["adversario"]),
        "Placar": [
            f"{pro} x {contra}" if local == "Casa" else f"{contra} x {pro}"
            for pro, contra, local in zip(jogos["gols_pro"], jogos["gols_contra"], jogos["local"])
        ],
        "Visitante": jogos["adversario"].where(jogos["local"] == "Casa", jogos["time"]),
    })
    st.dataframe(tabela, hide_index=True, width="stretch",
                 column_config={"Data": st.column_config.DateColumn(format="DD/MM/YYYY")})


def main():
    st.set_page_config(page_title="Premier League", page_icon="EPL", layout="wide")
    st.title("- Premier League: Dados 2000-2025")

    df = carregar_dados(ARQUIVO)
    temporadas = sorted(df["temporada"].unique())

    with st.sidebar:
        st.header("Filtros")
        times = st.multiselect("Times", sorted(df["time"].unique()), default=["Arsenal", "Liverpool"])
        inicio, fim = st.select_slider("Temporadas", temporadas, value=(temporadas[0], temporadas[-1]))
        local = st.radio("Mando de campo", ["Todos", "Casa", "Fora"], horizontal=True)

    if not times:
        st.info("Selecione ao menos um time na barra lateral.")
        return

    filtro = df["time"].isin(times) & df["temporada"].between(inicio, fim)
    if local != "Todos":
        filtro &= df["local"] == local
    dados = df[filtro]
    if dados.empty:
        st.warning("Nenhum jogo encontrado com esses filtros.")
        return

    cores = dict(zip(times, px.colors.qualitative.Plotly * 5))

    st.subheader("Resumo")
    st.dataframe(resumo(dados), width="stretch")

    metrica = st.selectbox("Métrica", [*METRICAS, *EFICIENCIA])
    esquerda, direita = st.columns(2)

    medias = calcular_metrica(dados, "time", metrica)
    fig = px.bar(medias, x="time", y="valor", color="time", color_discrete_map=cores,
                 text_auto=".2f", title=f"{metrica}: no período",
                 labels={"time": "Time", "valor": metrica})
    fig.update_layout(showlegend=False)
    esquerda.plotly_chart(fig, width="stretch")

    evolucao = calcular_metrica(dados, ["temporada", "time"], metrica)

    grade = pd.MultiIndex.from_product(
        [[t for t in temporadas if inicio <= t <= fim], times], names=["temporada", "time"])
    evolucao = evolucao.set_index(["temporada", "time"]).reindex(grade).reset_index()
    fig = px.line(evolucao, x="temporada", y="valor", color="time", color_discrete_map=cores,
                  markers=True, title=f"{metrica}: evolução por temporada",
                  labels={"temporada": "Temporada", "valor": metrica, "time": "Time"})
    direita.plotly_chart(fig, width="stretch")

    usa_chutes_no_gol = metrica in EFICIENCIA or metrica == "Chutes no gol por jogo"
    if usa_chutes_no_gol and inicio < "2013/14" <= fim:
        st.warning("A proporção de chutes no gol cai bruscamente na base a partir de 2013/14, "
                   "o que sugere mudança no critério de coleta. Evite comparar antes e depois.")

    resultados = dados.groupby(["time", "resultado"], as_index=False).size()
    resultados["percentual"] = 100 * resultados["size"] / resultados.groupby("time")["size"].transform("sum")
    fig = px.bar(resultados, x="percentual", y="time", color="resultado", orientation="h",
                 text_auto=".1f", title="Distribuição de resultados (%)",
                 category_orders={"resultado": ["Vitória", "Empate", "Derrota"]},
                 color_discrete_map={"Vitória": "#2e7d32", "Empate": "#9e9e9e", "Derrota": "#c62828"},
                 labels={"percentual": "% dos jogos", "time": "Time", "resultado": "Resultado"})
    st.plotly_chart(fig, width="stretch")

    if len(times) == 2:
        if local != "Todos":
            st.caption(f"No confronto direto, o mando de campo se refere ao {times[0]}.")
        confronto_direto(dados, *times)
    else:
        st.caption("Selecione exatamente dois times para ver o confronto direto.")

    st.subheader("Últimos 10 jogos do recorte")
    for time in times:
        jogos = dados[dados["time"] == time].nlargest(10, "data")
        with st.expander(time):
            if jogos.empty:
                st.write("Sem jogos nesse recorte.")
                continue
            tabela = jogos[["data", "local", "adversario", "gols_pro", "gols_contra", "resultado"]]
            tabela.columns = ["Data", "Local", "Adversário", "GP", "GC", "Resultado"]
            st.dataframe(tabela, hide_index=True, width="stretch",
                         column_config={"Data": st.column_config.DateColumn(format="DD/MM/YYYY")})

    st.caption("Dados até 05/05/2025. As temporadas 2003/04 e 2004/05 estão incompletas na base.")


if __name__ == "__main__":
    main()