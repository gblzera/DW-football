-- Uma linha por partida da Série A, tipada e limpa a partir de raw.partidas.
-- Trata os defeitos da fonte: coluna "rodata" (typo de rodada), data DD/MM/YYYY,
-- arena com espaço à esquerda, e placares como texto.

with raw as (

    select * from {{ source('raw', 'partidas') }}

)

select
    cast("ID" as integer)                                  as partida_id,
    cast("rodata" as integer)                              as rodada,
    strptime("data", '%d/%m/%Y')::date                     as data_jogo,
    extract(year from strptime("data", '%d/%m/%Y'))::int   as temporada,
    nullif(trim("hora"), '')                               as hora,
    trim("mandante")                                       as mandante,
    trim("visitante")                                      as visitante,
    try_cast("mandante_Placar" as integer)                 as gols_mandante,
    try_cast("visitante_Placar" as integer)                as gols_visitante,
    case
        when try_cast("mandante_Placar" as integer)
           > try_cast("visitante_Placar" as integer) then 'mandante'
        when try_cast("mandante_Placar" as integer)
           < try_cast("visitante_Placar" as integer) then 'visitante'
        else 'empate'
    end                                                    as resultado,
    nullif(trim("mandante_Estado"), '')                    as uf_mandante,
    nullif(trim("visitante_Estado"), '')                   as uf_visitante,
    nullif(trim("arena"), '')                              as arena
from raw
where try_cast("mandante_Placar" as integer) is not null
  and try_cast("visitante_Placar" as integer) is not null
