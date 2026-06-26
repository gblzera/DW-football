-- Unifica as duas fontes numa única lista de partidas, sem sobreposição:
--   adaoduque  -> toda a Série A até 2025 (formato BR, com stats no futuro)
--   openfootball -> Série B (todos os anos) + Série A 2026 (o que falta na adaoduque)

with adaoduque as (

    select
        fonte, divisao, temporada, rodada, data_jogo, hora,
        mandante, visitante, gols_mandante, gols_visitante, resultado
    from {{ ref('stg_partidas') }}

),

openfootball as (

    select
        fonte, divisao, temporada, rodada, data_jogo, hora,
        mandante, visitante, gols_mandante, gols_visitante, resultado
    from {{ ref('stg_openfootball') }}
    -- Série B (todos os anos) + qualquer ano de Série A que a adaoduque não cobrir
    -- (hoje: 2025 e 2026). Anti-join => se a adaoduque atualizar, o openfootball recua.
    where divisao = 'B'
       or (divisao = 'A' and temporada not in (
            select distinct temporada from {{ ref('stg_partidas') }}
       ))

)

select * from adaoduque
union all
select * from openfootball
