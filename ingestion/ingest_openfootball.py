"""M1 — Ingestão: openfootball/south-america (Brasileirão Série A e B).

Baixa os arquivos Football.TXT (`{ano}_br1.txt` = Série A, `{ano}_br2.txt` = Série B),
faz o parsing e aterrissa em `raw.openfootball_partidas`.

O formato é texto posicional com herança de contexto:
  ▪ Matchday 7              -> rodada
    Sun Apr 14 2024         -> data (o ano só aparece quando muda)
      16:00  Time A  v  Time B   2-1 (1-0)   -> hora (herda), mandante v visitante, placar
"""
from pathlib import Path
import re
import urllib.request
import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "openfootball"
DB_PATH = ROOT / "warehouse" / "brasileirao.duckdb"
BASE = "https://raw.githubusercontent.com/openfootball/south-america/master/brazil"

FILES = (
    [f"{y}_br1.txt" for y in range(2018, 2027)]   # Série A: 2018–2026
    + [f"{y}_br2.txt" for y in range(2018, 2026)]  # Série B: 2018–2025
)

MESES = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}
RE_RODADA = re.compile(r"Matchday\s+(\d+)")
RE_DATA = re.compile(
    r"^\s+[A-Z][a-z]{2}\s+([A-Z][a-z]{2})\s+(\d{1,2})(?:\s+(\d{4}))?\s*$"
)
RE_JOGO = re.compile(
    r"^\s+(?:(\d{1,2}:\d{2})\s+)?"        # hora (opcional)
    r"(.+?)\s+v\s+(.+?)"                  # mandante v visitante
    r"(?:\s+(\d+)-(\d+)(?:\s+\(\d+-\d+\))?)?"  # placar final (opcional), ignora 1º tempo
    r"\s*$"
)


def baixar() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for nome in FILES:
        destino = RAW_DIR / nome
        if destino.exists():
            continue
        urllib.request.urlretrieve(f"{BASE}/{nome}", destino)
    print(f"[ok] {len(FILES)} arquivos em {RAW_DIR}")


def parse_arquivo(nome: str) -> list[dict]:
    ano = int(nome[:4])
    divisao = "A" if "br1" in nome else "B"
    texto = (RAW_DIR / nome).read_text(encoding="utf-8")

    rodada = ano_ctx = mes_ctx = dia_ctx = hora_ctx = None
    jogos = []
    for linha in texto.splitlines():
        if not linha.strip() or linha.lstrip().startswith(("#", "=")):
            continue
        m = RE_RODADA.search(linha)
        if m:
            rodada = int(m.group(1))
            hora_ctx = None
            continue
        m = RE_DATA.match(linha)
        if m:
            mes_ctx = MESES[m.group(1)]
            dia_ctx = int(m.group(2))
            if m.group(3):
                ano_ctx = int(m.group(3))
            continue
        linha_jogo = re.sub(r"\s*\[[^\]]*\]", "", linha)  # remove [postponed]/[awarded]
        m = RE_JOGO.match(linha_jogo)
        if m and mes_ctx:
            hora, mandante, visitante, gm, gv = m.groups()
            if hora:
                hora_ctx = hora
            data = f"{ano_ctx:04d}-{mes_ctx:02d}-{dia_ctx:02d}" if ano_ctx else None
            jogos.append({
                "temporada": ano,
                "divisao": divisao,
                "rodada": rodada,
                "data_jogo": data,
                "hora": hora_ctx,
                "mandante": mandante.strip(),
                "visitante": visitante.strip(),
                "gols_mandante": int(gm) if gm is not None else None,
                "gols_visitante": int(gv) if gv is not None else None,
            })
    return jogos


def carregar(jogos: list[dict]) -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    con.execute("create schema if not exists raw;")
    con.execute("""
        create or replace table raw.openfootball_partidas (
            temporada     integer,
            divisao       varchar,
            rodada        integer,
            data_jogo     date,
            hora          varchar,
            mandante      varchar,
            visitante     varchar,
            gols_mandante integer,
            gols_visitante integer
        );
    """)
    con.executemany(
        "insert into raw.openfootball_partidas values (?,?,?,?,?,?,?,?,?)",
        [tuple(j.values()) for j in jogos],
    )
    n = con.execute("select count(*) from raw.openfootball_partidas;").fetchone()[0]
    print(f"[ok] raw.openfootball_partidas: {n} linhas")
    con.close()


def relatorio(jogos: list[dict]) -> None:
    print("\n=== sanity check: jogos por temporada/divisão ===")
    from collections import Counter
    c = Counter((j["temporada"], j["divisao"]) for j in jogos)
    for (ano, div), n in sorted(c.items()):
        flag = "" if n == 380 else "  <-- != 380 (parcial/formato diferente)"
        print(f"  {ano} Série {div}: {n} jogos{flag}")
    print("\n=== nomes distintos contendo 'Grêmio' (o desafio de reconciliação) ===")
    nomes = set()
    for j in jogos:
        for t in (j["mandante"], j["visitante"]):
            if "Grêmio" in t or "Gremio" in t:
                nomes.add(t)
    for nome in sorted(nomes):
        print(f"  - {nome}")


if __name__ == "__main__":
    baixar()
    todos = []
    for nome in FILES:
        todos.extend(parse_arquivo(nome))
    relatorio(todos)
    carregar(todos)
