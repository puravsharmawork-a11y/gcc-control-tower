-- stg_headcount.sql
-- Staging model: clean & standardise raw headcount snapshots.
-- Source: public.headcount_snapshots (seeded from Workday HCM)

{{ config(materialized='view', schema='staging') }}

with source as (
    select
        hs.id                                   as headcount_snapshot_id,
        hs.function_id,
        fn.code                                 as function_code,
        fn.name                                 as function_name,
        fn.cost_center,
        hs.snapshot_date,
        date_trunc('month', hs.snapshot_date)   as snapshot_month,
        to_char(hs.snapshot_date, 'YYYY-MM')    as period,
        hs.headcount,
        hs.open_roles,
        hs.attrition_ytd,
        hs.avg_tenure_months,
        coalesce(hs.source, '{{ var("data_label") }}') as data_source,
        hs.created_at
    from {{ source('gcc_raw', 'headcount_snapshots') }}     as hs
    inner join {{ source('gcc_raw', 'gcc_functions') }}      as fn
        on hs.function_id = fn.id
    where fn.is_active = true
),

with_metrics as (
    select
        *,
        headcount + open_roles                              as budgeted_hc,
        round(
            case when headcount + open_roles > 0
                 then (open_roles::numeric / (headcount + open_roles)) * 100
                 else 0
            end, 2
        )                                                   as vacancy_rate_pct
    from source
)

select * from with_metrics
