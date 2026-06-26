-- Série A (2018–2026) e Série B (2018–2025) do openfootball, já tipadas na ingestão.
-- Mantém só jogos disputados (com placar) — descarta fixtures futuros/adiados.

with raw as (

    select * from {{ source('raw', 'openfootball_partidas') }}

)

select
    'openfootball'                                  as fonte,
    divisao,
    temporada,
    rodada,
    data_jogo,
    hora,
    mandante,
    visitante,
    gols_mandante,
    gols_visitante,
    case
        when gols_mandante > gols_visitante then 'mandante'
        when gols_mandante < gols_visitante then 'visitante'
        else 'empate'
    end                                             as resultado
from raw
where gols_mandante is not null
  and gols_visitante is not null
