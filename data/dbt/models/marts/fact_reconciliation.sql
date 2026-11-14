-- fact_reconciliation.sql
-- Fact table: reconciliation exceptions with aging analysis and risk tiers.

{{ config(materialized='table', schema='marts') }}

with base as (
    select * from {{ ref('stg_reconciliation') }}
),

-- Aggregate by function and materiality
by_function as (
    select
        function_code,
        function_name,
        count(*)                                        as total_exceptions,
        count(*) filter (where is_open = true)          as open_exceptions,
        count(*) filter (where sla_bucket = 'breach')   as sla_breach_count,
        count(*) filter (where status = 'escalated')    as escalated_count,
        sum(variance_amount) filter (where is_open)     as open_variance_total,
        sum(variance_amount)                            as total_variance,
        avg(aging_days) filter (where is_open)          as avg_aging_days_open,
        max(aging_days)                                 as max_aging_days
    from base
    group by function_code, function_name
)

select
    b.exception_id,
    b.function_id,
    b.function_code,
    b.function_name,
    b.cost_center,
    b.period,
    b.account_code,
    b.account_name,
    b.variance_amount,
    b.variance_currency,
    b.aging_days,
    b.status,
    b.assignee,
    b.root_cause,
    b.resolution_note,
    b.resolved_at,
    b.sla_bucket,
    b.materiality_tier,
    b.is_open,
    -- Function-level rollup
    agg.total_exceptions,
    agg.open_exceptions,
    agg.open_variance_total,
    agg.sla_breach_count,
    agg.avg_aging_days_open,
    -- Risk score (0-100): aging * materiality weight
    round(
        (
            (b.aging_days::numeric / 60) * 50
            + case b.materiality_tier
                when 'high'   then 40
                when 'medium' then 20
                else 5
              end
            + case b.status
                when 'escalated'   then 10
                when 'open'        then 5
                else 0
              end
        )::numeric,
        0
    )                                                   as risk_score,
    b.created_at,
    b.updated_at,
    '{{ var("data_label") }}'                           as data_label
from base               as b
left join by_function   as agg
    on b.function_code = agg.function_code
order by b.aging_days desc, b.variance_amount desc
