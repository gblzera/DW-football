"""DAG do Brasileirão DW: ingestão das fontes -> dbt build (modelos + testes).

Orquestra exatamente os mesmos passos do `make ingest` + `make build`, agendados
diariamente. As tasks rodam com o projeto montado em /opt/airflow/project.
"""
from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJETO = "/opt/airflow/project"
DBT_ARGS = "--project-dir dbt/brasileirao --profiles-dir dbt/brasileirao"

with DAG(
    dag_id="brasileirao_pipeline",
    description="Ingestão (adaoduque + openfootball) e dbt build do Brasileirão DW",
    schedule="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    tags=["brasileirao", "dbt", "duckdb"],
) as dag:

    ingest = BashOperator(
        task_id="ingest",
        cwd=PROJETO,
        bash_command=(
            "python ingestion/ingest_adaoduque.py && "
            "python ingestion/ingest_openfootball.py"
        ),
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        cwd=PROJETO,
        bash_command=f"dbt build {DBT_ARGS}",
    )

    ingest >> dbt_build
