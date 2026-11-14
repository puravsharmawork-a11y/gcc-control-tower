-- fact_headcount_daily.sql
-- Fact table: monthly headcount snapshots per function (pivot-ready).

{{ config(materialized='table', schema='marts') }}

with base as (
    select * from {{ ref('stg_headcount') }}
),

-- Year-over-year comparison (Nov-2026 vs Nov-2025)
yoy as (
    select
        function_code,
        headcount        as hc_prior_year,
        snapshot_date    as prior_year_date
    from base
    where period = to_char(
        (to_date('{{ var("current_period") }}', 'YYYY-MM') - interval '1 year'),
        'YYYY-MM'
    )
),

-- Month-over-month: prior period
mom as (
    select
        function_code,
        headcount        as hc_prior_month,
        snapshot_date    as prior_month_date
    from base
    where period = to_char(
        (to_date('{{ var("current_period") }}', 'YYYY-MM') - interval '1 month'),
        'YYYY-MM'
    )
),

current_period as (
    select * from base
    where period = '{{ var("current_period") }}'
)

select
    cp.headcount_snapshot_id,
    cp.function_id,
    cp.function_code,
    cp.function_name,
    cp.cost_center,
    cp.snapshot_date,
    cp.period,
    cp.headcount                                                as current_hc,
    cp.open_roles,
    cp.vacancy_rate_pct,
    cp.attrition_ytd,
    cp.avg_tenure_months,
    mom.hc_prior_month,
    yoy.hc_prior_year,
    -- MoM delta
    cp.headcount - coalesce(mom.hc_prior_month, cp.headcount)  as hc_delta_mom,
    -- YoY delta
    cp.headcount - coalesce(yoy.hc_prior_year, cp.headcount)   as hc_delta_yoy,
    -- MoM growth rate
    case
        when coalesce(mom.hc_prior_month, 0) > 0
        then round(
            ((cp.headcount - mom.hc_prior_month)::numeric / mom.hc_prior_month) * 100,
            2
        )
        else null
    end                                                        as hc_growth_rate_mom_pct,
    '{{ var("data_label") }}'                                  as data_label
from current_period     as cp
left join mom           on cp.function_code = mom.function_code
left join yoy           on cp.function_code = yoy.function_code
order by cp.function_code
