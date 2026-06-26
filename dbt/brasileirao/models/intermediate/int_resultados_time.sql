-- "Despivota" cada partida em duas linhas (uma por time), no ponto de vista do time.
-- Base para classificação e métricas de desempenho.

with f as (

    select * from {{ ref('fato_partida') }}

),

mandante as (
    select
        partida_sk, temporada, divisao, rodada, data_jogo, fonte,
        mandante_id   as time_id,
        visitante_id  as adversario_id,
        'casa'        as mando,
        gols_mandante as gols_pro,
        gols_visitante as gols_contra
    from f
),

visitante as (
    select
        partida_sk, temporada, divisao, rodada, data_jogo, fonte,
        visitante_id  as time_id,
        mandante_id   as adversario_id,
        'fora'        as mando,
        gols_visitante as gols_pro,
        gols_mandante  as gols_contra
    from f
)

select
    partida_sk, temporada, divisao, rodada, data_jogo, fonte,
    time_id, adversario_id, mando,
    gols_pro, gols_contra,
    gols_pro - gols_contra                                        as saldo,
    case when gols_pro > gols_contra then 3
         when gols_pro = gols_contra then 1 else 0 end            as pontos,
    (gols_pro > gols_contra)::int                                 as vitoria,
    (gols_pro = gols_contra)::int                                 as empate,
    (gols_pro < gols_contra)::int                                 as derrota
from (
    select * from mandante
    union all
    select * from visitante
)
