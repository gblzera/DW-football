"""M2 — Dashboard do Brasileirão DW (Streamlit, lendo o DuckDB local).

Rode com: make dash
"""
from __future__ import annotations  # permite "list | None" no Python 3.9

from pathlib import Path
import duckdb
import streamlit as st

DB_PATH = Path(__file__).resolve().parents[1] / "warehouse" / "brasileirao.duckdb"


@st.cache_data
def consulta(sql: str, params: list | None = None):
    con = duckdb.connect(str(DB_PATH), read_only=True)
    try:
        return con.execute(sql, params or []).df()
    finally:
        con.close()


st.set_page_config(page_title="Brasileirão DW — Grêmio", layout="wide")
st.title("Brasileirão DW — desempenho do Grêmio")
st.caption("Data warehouse local (DuckDB + dbt). Fontes: adaoduque + openfootball · 2003–2026.")

desemp = consulta("select * from main.mart_desempenho_gremio order by temporada")

c1, c2, c3 = st.columns(3)
c1.metric("Temporadas", len(desemp))
c2.metric("Jogos (total)", int(desemp["jogos"].sum()))
c3.metric("Aproveitamento médio", f"{desemp['aproveitamento_pct'].mean():.1f}%")

st.subheader("Aproveitamento do Grêmio por temporada")
st.line_chart(desemp.set_index("temporada")["aproveitamento_pct"])

st.subheader("Resumo por temporada")
st.dataframe(desemp, width="stretch", hide_index=True)

st.divider()

temporadas = consulta("select distinct temporada, divisao from main.dim_temporada order by temporada desc")
opcoes = list(temporadas.itertuples(index=False))
sel = st.selectbox(
    "Escolha uma temporada",
    opcoes,
    format_func=lambda r: f"{r.temporada} — Série {r.divisao}",
)
ano, div = int(sel.temporada), sel.divisao

col_tab, col_graf = st.columns([3, 2])

with col_tab:
    st.subheader(f"Classificação final — {ano} Série {div}")
    # Pega a linha mais recente de CADA time (lida com jogos em atraso numa
    # temporada em andamento) e re-ranqueia — mostra a tabela atual com todos os times.
    final = consulta(
        """
        with ultimo as (
            select c.*,
                   row_number() over (partition by time_id order by jogo_num desc) as rn
            from main.mart_classificacao c
            where temporada = ? and divisao = ?
        ),
        atual as (select * from ultimo where rn = 1)
        select
            rank() over (order by pontos desc, vitorias desc, saldo desc, gols_pro desc) as posicao,
            dt.nome as time, a.pontos, a.jogos,
            a.vitorias, a.empates, a.derrotas, a.gols_pro, a.gols_contra, a.saldo
        from atual a
        join main.dim_time dt using (time_id)
        order by posicao
        """,
        [ano, div],
    )
    st.dataframe(final, width="stretch", hide_index=True)

with col_graf:
    traj = consulta(
        """
        select jogo_num, pontos, posicao
        from main.mart_classificacao
        where temporada = ? and divisao = ? and time_id = 'gremio'
        order by jogo_num
        """,
        [ano, div],
    )
    if traj.empty:
        st.info("O Grêmio não disputou esta edição.")
    else:
        st.subheader("Pontos do Grêmio (acumulado)")
        st.line_chart(traj.set_index("jogo_num")["pontos"])
        st.subheader("Posição na tabela")
        st.line_chart(traj.set_index("jogo_num")["posicao"])
