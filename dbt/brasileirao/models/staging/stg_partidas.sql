-- Série A da adaoduque (2003+), tipada e limpa a partir de raw.partidas.
-- Trata os defeitos da fonte: coluna "rodata" (typo de rodada), data DD/MM/YYYY,
-- arena com espaço à esquerda, placares como texto.

with raw as (

    select * from {{ source('raw', 'partidas') }}

),

tipado as (

    select
        cast("ID" as integer)                       as partida_id,
        cast("rodata" as integer)                   as rodada,
        strptime("data", '%d/%m/%Y')::date          as data_jogo,
        nullif(trim("hora"), '')                    as hora,
        trim("mandante")                            as mandante,
        trim("visitante")                           as visitante,
        try_cast("mandante_Placar" as integer)      as gols_mandante,
        try_cast("visitante_Placar" as integer)     as gols_visitante,
        nullif(trim("mandante_Estado"), '')         as uf_mandante,
        nullif(trim("visitante_Estado"), '')        as uf_visitante,
        nullif(trim("arena"), '')                   as arena
    from raw
    where try_cast("mandante_Placar" as integer) is not null
      and try_cast("visitante_Placar" as integer) is not null

)

select
    partida_id,
    'adaoduque'                                     as fonte,
    'A'                                             as divisao,
    -- Temporada corrigida (bug do M0): jogos de jan/fev pertencem à temporada do
    -- ano anterior — a Série A 2020, atrasada pela COVID, terminou em fev/2021.
    (extract(year from data_jogo)
        - case when extract(month from data_jogo) <= 2 then 1 else 0 end)::int as temporada,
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
    end                                             as resultado,
    uf_mandante,
    uf_visitante,
    arena
from tipado
