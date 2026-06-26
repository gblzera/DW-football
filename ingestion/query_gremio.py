"""M0 — Verificação/demo: jogos do Grêmio por temporada, lendo a camada staging.

As temporadas ausentes (ex.: 2022) são justamente os anos em que o Grêmio jogou
a Série B — que este dataset (Série A) não cobre. O openfootball preenche no M1.
"""
from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parents[1] / "warehouse" / "brasileirao.duckdb"

SQL = """
select
    temporada,
    count(*)                                                          as jogos,
    sum((mandante = 'Gremio' and resultado = 'mandante')::int
      + (visitante = 'Gremio' and resultado = 'visitante')::int)      as vitorias,
    sum((resultado = 'empate')::int)                                  as empates
from main.stg_partidas
where mandante = 'Gremio' or visitante = 'Gremio'
group by temporada
order by temporada;
"""

con = duckdb.connect(str(DB_PATH), read_only=True)
rows = con.execute(SQL).fetchall()
con.close()

print(f"{'temporada':>9} | {'jogos':>5} | {'vitórias':>8} | {'empates':>7}")
print("-" * 40)
for temporada, jogos, vitorias, empates in rows:
    print(f"{temporada:>9} | {jogos:>5} | {vitorias:>8} | {empates:>7}")
print(f"\n{len(rows)} temporadas de Série A com o Grêmio (2003+).")
