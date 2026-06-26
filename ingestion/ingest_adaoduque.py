"""M0 — Ingestão: baixa o dataset adaoduque (Brasileirão Série A, 2003+)
e o aterrissa, cru, na camada `raw.partidas` do DuckDB.

A camada raw é carregada como texto puro (all_varchar) de propósito: tipagem,
limpeza e regras de negócio ficam no dbt (staging), não na ingestão.
"""
from pathlib import Path
import urllib.request
import duckdb

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "warehouse" / "brasileirao.duckdb"
CSV_PATH = RAW_DIR / "campeonato-brasileiro-full.csv"
CSV_URL = (
    "https://raw.githubusercontent.com/adaoduque/"
    "Brasileirao_Dataset/master/campeonato-brasileiro-full.csv"
)


def download() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if CSV_PATH.exists():
        print(f"[skip] arquivo já existe: {CSV_PATH}")
        return
    print(f"[download] {CSV_URL}")
    urllib.request.urlretrieve(CSV_URL, CSV_PATH)
    print(f"[ok] salvo: {CSV_PATH} ({CSV_PATH.stat().st_size // 1024} KB)")


def load() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    con.execute("create schema if not exists raw;")
    con.execute(
        f"""
        create or replace table raw.partidas as
        select * from read_csv_auto(
            '{CSV_PATH.as_posix()}',
            all_varchar = true,
            header = true
        );
        """
    )
    n = con.execute("select count(*) from raw.partidas;").fetchone()[0]
    cols = con.execute("pragma table_info('raw.partidas');").fetchall()
    print(f"[ok] raw.partidas: {n} linhas, {len(cols)} colunas")
    con.close()


if __name__ == "__main__":
    download()
    load()
