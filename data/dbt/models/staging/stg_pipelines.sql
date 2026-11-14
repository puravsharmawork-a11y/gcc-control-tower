-- stg_pipelines.sql
-- Staging model: data pipeline health enriched with SLA adherence.

{{ config(materialized='view', schema='staging') }}

with source as (
    select
        dp.id                                           as pipeline_id,
        dp.name                                         as pipeline_name,
        dp.code                                         as pipeline_code,
        dp.function_id,
        fn.code                                         as function_code,
        fn.name                                         as function_name,
        dp.source_system,
        dp.destination,
        dp.schedule_cron,
        dp.status,
        dp.last_run_at,
        dp.last_success_at,
        dp.rows_processed,
        dp.duration_seconds,
        dp.error_message,
        dp.sla_hours,
        dp.is_critical,
        dp.created_at,
        dp.updated_at,
        -- Derived
        extract(epoch from (now() - dp.last_success_at)) / 3600  as hours_since_success,
        case
            when dp.status = 'fresh' then true
            when dp.status = 'running' then true
            else false
        end                                             as is_healthy,
        case
            when dp.sla_hours is not null
                 and dp.last_success_at is not null
                 and extract(epoch from (now() - dp.last_success_at)) / 3600 > dp.sla_hours
            then true
            else false
        end                                             as is_sla_breached,
        case
            when dp.status = 'failed' then 'critical'
            when dp.status = 'stale'  then 'warning'
            when dp.status = 'running' then 'info'
            else 'ok'
        end                                             as health_level
    from {{ source('gcc_raw', 'data_pipelines') }}  as dp
    left join {{ source('gcc_raw', 'gcc_functions') }} as fn
        on dp.function_id = fn.id
)

select * from source
