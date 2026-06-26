-- Dimensão de temporada: uma linha por edição (ano + divisão).

select distinct
    temporada || '_' || divisao                                   as temporada_id,
    temporada,
    divisao,
    case divisao when 'A' then 'Série A' when 'B' then 'Série B' end as nivel
from {{ ref('int_partidas') }}
