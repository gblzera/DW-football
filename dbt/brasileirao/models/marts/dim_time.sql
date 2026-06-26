-- Dimensão de times: uma linha por clube canônico, resolvendo as variações de nome
-- das fontes (ex.: "Gremio", "Grêmio FBPA", "Grêmio Porto Alegre" -> um só time_id).

select distinct
    time_id,
    nome_canonico as nome
from {{ ref('seed_team_mapping') }}
