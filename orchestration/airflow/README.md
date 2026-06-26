# Orquestração com Airflow

Airflow local em um contêiner (modo `standalone`, metadados em SQLite) que agenda o
pipeline `ingest -> dbt build`. É um ambiente de desenvolvimento/portfólio, não produção.

## Rodar

```bash
cd orchestration/airflow
echo "AIRFLOW_UID=$(id -u)" > .env     # deixa o dbt escrever no projeto montado
docker compose up --build
```

Abra http://localhost:8080 (admin / admin) e ative a DAG `brasileirao_pipeline`.

## O que a DAG faz

```
ingest  ->  dbt_build
```

- `ingest` — roda `ingestion/ingest_adaoduque.py` e `ingestion/ingest_openfootball.py`
- `dbt_build` — roda `dbt build` (modelos + testes)

A raiz do projeto é montada em `/opt/airflow/project`; o `warehouse/brasileirao.duckdb`
gerado fica no host (mesmo arquivo usado pelo dashboard).
