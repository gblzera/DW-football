"""M1 — Verificação/demo: trajetória do Grêmio sobre o modelo estrela.

Um único time_id ('gremio') puxa o Grêmio através das DUAS fontes (adaoduque +
openfootball) e das DUAS divisões — incluindo a Série B de 2022 — sem nunca
confundir com Grêmio Novorizontino nem Grêmio Barueri/Prudente.
"""
from pathlib import Path
import duckdb

DB_PATH = Path(__file__).resolve().parents[1] / "warehouse" / "brasileirao.duckdb"
con = duckdb.connect(str(DB_PATH), read_only=True)

print("=== armadilhas: 3 clubes distintos com 'Grêmio'/'Grêmio' no nome ===")
for tid, nome in con.execute("""
    select time_id, nome from main.dim_time
    where time_id in ('gremio', 'novorizontino', 'gremio_prudente') order by time_id
""").fetchall():
    print(f"  {tid:<16} -> {nome}")

print("\n=== trajetória do Grêmio (todas as temporadas, todas as fontes) ===")
SQL = """
with g as (
    select
        f.temporada,
        f.divisao,
        f.fonte,
        case
            when (f.mandante_id  = 'gremio' and f.resultado = 'mandante')
              or (f.visitante_id = 'gremio' and f.resultado = 'visitante') then 'V'
            when f.resultado = 'empate' then 'E'
            else 'D'
        end as res
    from main.fato_partida f
    where f.mandante_id = 'gremio' or f.visitante_id = 'gremio'
)
select temporada, divisao as serie, fonte, count(*) as jogos,
       sum((res='V')::int) as v, sum((res='E')::int) as e, sum((res='D')::int) as d
from g group by temporada, divisao, fonte order by temporada
"""
print(f"{'temp':>4} | {'série':^5} | {'fonte':^12} | {'J':>3} {'V':>3} {'E':>3} {'D':>3}")
print("-" * 48)
for temp, serie, fonte, j, v, e, d in con.execute(SQL).fetchall():
    print(f"{temp:>4} | {serie:^5} | {fonte:^12} | {j:>3} {v:>3} {e:>3} {d:>3}")

tot = con.execute("select count(*) from main.fato_partida").fetchone()[0]
print(f"\nfato_partida: {tot} partidas | dim_time: "
      f"{con.execute('select count(*) from main.dim_time').fetchone()[0]} clubes | "
      f"dim_temporada: {con.execute('select count(*) from main.dim_temporada').fetchone()[0]} edições")
con.close()
