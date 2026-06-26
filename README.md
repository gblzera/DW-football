# Brasileirão DW — data warehouse analítico do Campeonato Brasileiro (foco Grêmio)

Projeto de engenharia de dados: ingestão → modelagem dimensional → testes → docs,
todo o stack **gratuito e local (R$0)**, com o padrão da Modern Data Stack.

> **Escopo honesto.** Este é um DW de **resultados, classificação e estatísticas
> agregadas por jogo** (+ xG da Série A em fase posterior). Não existe fonte
> gratuita de eventos jogada-a-jogada / escalações em escala para o Brasileirão —
> a graça do projeto está na *engenharia do pipeline*, não na riqueza do dado.

## Stack

| Camada | Ferramenta |
|---|---|
| Ingestão | Python (`dlt` a partir do M1) |
| Data warehouse | DuckDB (arquivo local, sem servidor) |
| Transformação | dbt Core + `dbt-duckdb` |
| Orquestração | Airflow (a partir do M3) |
| Serve | Streamlit / Metabase (a partir do M2) |

## Arquitetura (medallion)

```
fontes gratuitas → ingestão (Python) → DuckDB
                                         ├── raw      (landing, texto puro)
                                         ├── staging  (limpo, tipado, IDs conformados)
                                         └── marts    (fato + dimensões)
```

## Como rodar

Pré-requisitos: Python 3.9+. Rode **da raiz do projeto**:

```bash
make setup     # cria a venv e instala duckdb + dbt-duckdb
make ingest    # baixa as fontes (adaoduque + openfootball) e carrega o schema raw
make build     # seed + modelos dbt + testes
make query     # demo: trajetória do Grêmio sobre o modelo estrela
make dash      # abre o dashboard Streamlit
make docs      # gera a documentação estática do dbt (catálogo + lineage)
make viz       # exporta os dados e serve a visualização 3D (Three.js) em localhost:8000
```

## Orquestração, docs e CI

- **Airflow** (`orchestration/airflow/`) — DAG `brasileirao_pipeline` (`ingest → dbt_build`),
  agendada diariamente. Suba com `docker compose up --build` (UI em `localhost:8080`).
- **dbt docs** — `make docs` gera o site estático (catálogo + grafo de linhagem).
- **CI** (`.github/workflows/ci.yml`) — a cada push/PR: instala deps, ingere e roda `dbt build`.
- **Pages** (`.github/workflows/docs.yml`) — publica a documentação do dbt no GitHub Pages.

> CI e Pages rodam ao conectar o repositório a um remote no GitHub. O Airflow exige o
> daemon do Docker ativo.

## Modelo dimensional (marts)

Esquema estrela, grão = uma partida disputada:

- `fato_partida` — partida (placar, resultado, fonte) + FKs para as dimensões
- `dim_time` — um clube canônico por linha; variações de nome reconciliadas via
  `seeds/seed_team_mapping.csv` (122 mapeamentos)
- `dim_temporada` — uma edição (ano + divisão) por linha
- `mart_classificacao` — classificação acumulada após cada jogo (window functions)
- `mart_desempenho_gremio` — resumo do Grêmio por temporada (aproveitamento, posição final)

## Decisões e limitações conhecidas

- **Temporada por edição, não por ano civil.** Jogos de jan/fev pertencem à
  temporada anterior (a Série A 2020, atrasada pela COVID, terminou em fev/2021).
- **Partição entre fontes (anti-join):** a adaoduque cobre a Série A até onde tiver
  (hoje, 2024); o openfootball preenche o que falta na Série A (2025–2026) e toda a
  Série B (2018–2025). Sem sobreposição nem buraco.
- **Reconciliação de nomes:** as fontes nomeiam o mesmo clube de formas diferentes
  (`Gremio` / `Grêmio FBPA` / `Grêmio Porto Alegre`). O seed resolve isso e evita
  armadilhas — `Grêmio` ≠ `Grêmio Novorizontino` ≠ `Grêmio Barueri/Prudente`.
- **Gaps documentados:** Série B antes de 2018 não tem fonte gratuita mantida
  (ex.: o Grêmio de 2005 não está coberto). As temporadas 2003–2004 têm 46 jogos
  (formato com mais clubes) — não é erro.

## Fontes de dados

| Fonte | Papel | Cobertura |
|---|---|---|
| [adaoduque/Brasileirao_Dataset](https://github.com/adaoduque/Brasileirao_Dataset) | **histórico (M0)** | Série A, 2003–2025, + stats agregadas |
| [openfootball/south-america](https://github.com/openfootball/south-america) | histórico (M1) | Série A **e B**, 2018–2026 |
| [football-data.org](https://www.football-data.org/) | temporada viva (M2) | Série A atual (`BSA`) |
| API-Football, TheSportsDB | granularidade / fallback | escalações, eventos, metadados |

## Roadmap

- **M0 — Fundação** ✅ repo + DuckDB + dbt + ingestão da adaoduque + `stg_partidas` com testes.
- **M1 — Backfill + estrela** ✅ openfootball (Série A+B, 2018–2026), modelo estrela (`dim_time`, `dim_temporada`, `fato_partida`), seed de reconciliação de IDs, fix da temporada. 12.048 partidas, 66 clubes, 32 testes verdes.
- **M2 — Camada analítica** ✅ `mart_classificacao` (window functions) + `mart_desempenho_gremio` + dashboard Streamlit (`make dash`). Resultados conferidos contra a história real (campeões, acessos, rebaixamentos).
- **M3 — Orquestração + docs + CI** ✅ (local) DAG do Airflow (`ingest → dbt build`), `dbt docs` estáticas e workflows de CI/Pages prontos em `.github/workflows/`. Falta só conectar um repositório no GitHub para CI e Pages rodarem.
- **M4 — Visualização 3D** ✅ trajetória do Grêmio (posição × rodada × temporada) como escultura 3D em Three.js (`make viz`), lendo o `mart_classificacao`. Série A em teal, a Série B de 2022 em âmbar, esferas finais coloridas pelo destino (top 6 / meio / rebaixamento).
