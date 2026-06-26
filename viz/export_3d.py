"""M4 — Exporta a trajetória do Grêmio (do mart_classificacao) para um JSON
que a visualização 3D (Three.js) consome. Sem servidor: arquivo estático.
"""
from pathlib import Path
import json
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "warehouse" / "brasileirao.duckdb"
OUT = Path(__file__).resolve().parent / "data" / "gremio_trajetoria.json"

con = duckdb.connect(str(DB_PATH), read_only=True)

# tamanho da liga por edição (maior posição alcançada = nº de times)
tamanhos = dict(
    ((t, d), n) for t, d, n in con.execute(
        "select temporada, divisao, max(posicao) from main.mart_classificacao group by 1, 2"
    ).fetchall()
)

edicoes = con.execute("""
    select distinct temporada, divisao
    from main.mart_classificacao
    where time_id = 'gremio'
    order by temporada
""").fetchall()

temporadas = []
for temporada, divisao in edicoes:
    traj = con.execute("""
        select jogo_num, posicao, pontos
        from main.mart_classificacao
        where time_id = 'gremio' and temporada = ? and divisao = ?
        order by jogo_num
    """, [temporada, divisao]).fetchall()
    temporadas.append({
        "temporada": temporada,
        "divisao": divisao,
        "tamanho_liga": tamanhos[(temporada, divisao)],
        "pos_final": traj[-1][1],
        "pontos_final": traj[-1][2],
        "trajetoria": [[int(j), int(p), int(pt)] for j, p, pt in traj],
    })

con.close()

dados = {
    "time": "Grêmio",
    "geral": {
        "temporadas": len(temporadas),
        "min_ano": temporadas[0]["temporada"],
        "max_ano": temporadas[-1]["temporada"],
    },
    "temporadas": temporadas,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[ok] {OUT} — {len(temporadas)} temporadas, {OUT.stat().st_size // 1024} KB")
print("  amostra:", temporadas[-1]["temporada"], "Série", temporadas[-1]["divisao"],
      "| pos final:", temporadas[-1]["pos_final"], "| jogos:", len(temporadas[-1]["trajetoria"]))
