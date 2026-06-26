-- Desempenho do Grêmio por temporada/divisão: resumo + aproveitamento + posição final.
-- (Demonstra consumo dos marts; trocar o time_id parametriza para qualquer clube.)

with gremio as (

    select * from {{ ref('int_resultados_time') }}
    where time_id = 'gremio'

),

resumo as (

    select
        temporada, divisao,
        count(*)                                            as jogos,
        sum(vitoria)                                        as vitorias,
        sum(empate)                                         as empates,
        sum(derrota)                                        as derrotas,
        sum(gols_pro)                                       as gols_pro,
        sum(gols_contra)                                    as gols_contra,
        sum(saldo)                                          as saldo,
        sum(pontos)                                         as pontos,
        round(100.0 * sum(pontos) / (count(*) * 3), 1)      as aproveitamento_pct,
        sum(case when mando = 'casa' then pontos else 0 end) as pontos_casa,
        sum(case when mando = 'fora' then pontos else 0 end) as pontos_fora
    from gremio
    group by temporada, divisao

),

posicao_final as (

    select temporada, divisao, posicao as posicao_final
    from (
        select
            temporada, divisao, posicao,
            row_number() over (partition by temporada, divisao order by jogo_num desc) as rn
        from {{ ref('mart_classificacao') }}
        where time_id = 'gremio'
    )
    where rn = 1

)

select
    r.temporada,
    r.divisao,
    case r.divisao when 'A' then 'Série A' else 'Série B' end as nivel,
    r.jogos, r.vitorias, r.empates, r.derrotas,
    r.gols_pro, r.gols_contra, r.saldo, r.pontos,
    r.aproveitamento_pct, r.pontos_casa, r.pontos_fora,
    p.posicao_final
from resumo r
left join posicao_final p using (temporada, divisao)
order by r.temporada
