-- Classificação após cada jogo: acumulados (window) + posição (rank).
-- Rankeia por `jogo_num` (sequência de jogos do time por data), não pelo número de
-- rodada da fonte — que tem defeitos (ex.: jogo adiado de 2003 rotulado na rodada errada).
-- Grão = (temporada, divisão, jogo_num, time). Desempate: pontos, vitórias, saldo, gols pró.

with r as (

    select
        *,
        row_number() over (
            partition by temporada, divisao, time_id
            order by data_jogo, rodada, partida_sk
        ) as jogo_num
    from {{ ref('int_resultados_time') }}

),

acumulado as (

    select
        temporada, divisao, jogo_num, rodada, time_id,
        sum(pontos)      over w as pontos,
        sum(vitoria)     over w as vitorias,
        sum(empate)      over w as empates,
        sum(derrota)     over w as derrotas,
        sum(gols_pro)    over w as gols_pro,
        sum(gols_contra) over w as gols_contra,
        sum(saldo)       over w as saldo
    from r
    window w as (
        partition by temporada, divisao, time_id
        order by jogo_num
        rows between unbounded preceding and current row
    )

)

select
    md5(concat_ws('|', temporada, divisao, jogo_num, time_id)) as classificacao_sk,
    temporada, divisao, jogo_num, rodada, time_id,
    jogo_num as jogos,
    pontos, vitorias, empates, derrotas,
    gols_pro, gols_contra, saldo,
    rank() over (
        partition by temporada, divisao, jogo_num
        order by pontos desc, vitorias desc, saldo desc, gols_pro desc
    ) as posicao
from acumulado
