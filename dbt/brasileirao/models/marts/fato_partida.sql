-- Tabela fato: uma linha por partida disputada, com chaves para dim_time e dim_temporada.
-- Os nomes crus das duas fontes são resolvidos para o time_id canônico via seed.

with partidas as (

    select * from {{ ref('int_partidas') }}

),

mapa as (

    select nome_raw, time_id from {{ ref('seed_team_mapping') }}

)

select
    md5(concat_ws('|',
        p.fonte, p.temporada, p.divisao, p.rodada,
        mand.time_id, vis.time_id))                 as partida_sk,
    p.temporada || '_' || p.divisao                 as temporada_id,
    p.temporada,
    p.divisao,
    p.rodada,
    p.data_jogo,
    mand.time_id                                    as mandante_id,
    vis.time_id                                     as visitante_id,
    p.gols_mandante,
    p.gols_visitante,
    p.resultado,
    p.fonte
from partidas p
left join mapa mand on p.mandante  = mand.nome_raw
left join mapa vis  on p.visitante = vis.nome_raw
