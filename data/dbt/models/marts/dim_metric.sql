-- dim_metric.sql
-- Dimension table: KPI metrics catalogue with trust metadata.

{{ config(materialized='table', schema='marts') }}

with source as (
    select
        m.id,
        m.code,
        m.name,
        m.category,
        m.function_id,
        fn.code                                     as function_code,
        fn.name                                     as function_name,
        m.current_value,
        m.previous_value,
        m.target_value,
        m.unit,
        m.trend_direction,
        m.trend_pct,
        m.sparkline_data,
        m.source_system,
        m.data_owner,
        m.certified,
        m.last_certified_at,
        m.as_of_date,
        m.created_at,
        m.updated_at,
        -- Derived
        case
            when m.target_value is not null and m.target_value != 0
            then round((m.current_value / m.target_value) * 100, 2)
            else null
        end                                         as pct_of_target,
        case
            when m.certified = true then 'certified'
            else 'indicative'
        end                                         as trust_level,
        '{{ var("data_label") }}'                   as data_label
    from {{ source('gcc_raw', 'metrics') }}         as m
    left join {{ source('gcc_raw', 'gcc_functions') }} as fn
        on m.function_id = fn.id
)

select * from source
