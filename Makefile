# Rode sempre a partir da raiz do projeto (brasileirao-dw/).
PY=.venv/bin/python
DBT=.venv/bin/dbt
DBT_ARGS=--project-dir dbt/brasileirao --profiles-dir dbt/brasileirao

.PHONY: setup ingest build query all clean

setup:          ## cria a venv e instala dependências
	python3 -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

ingest:         ## baixa as fontes e aterrissa nas tabelas raw
	$(PY) ingestion/ingest_adaoduque.py
	$(PY) ingestion/ingest_openfootball.py

build:          ## roda os modelos dbt + testes
	$(DBT) build $(DBT_ARGS)

query:          ## consulta de exemplo: jogos do Grêmio por temporada
	$(PY) ingestion/query_gremio.py

dash:           ## abre o dashboard Streamlit
	.venv/bin/streamlit run app/dashboard.py

docs:           ## gera a documentação estática do dbt (catálogo + lineage)
	$(DBT) docs generate --static $(DBT_ARGS)

docs-serve:     ## serve a documentação do dbt localmente
	$(DBT) docs serve $(DBT_ARGS)

viz:            ## exporta os dados e serve a visualização 3D em http://localhost:8000
	$(PY) viz/export_3d.py
	@echo ">> abra http://localhost:8000  (Ctrl+C para parar)"
	cd viz && python3 -m http.server 8000

all: ingest build query

clean:          ## apaga o warehouse e os artefatos do dbt
	rm -f warehouse/*.duckdb warehouse/*.duckdb.wal
	rm -rf dbt/brasileirao/target dbt/brasileirao/logs
