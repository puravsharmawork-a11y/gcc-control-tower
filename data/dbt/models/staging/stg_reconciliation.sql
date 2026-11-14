-- stg_reconciliation.sql
-- Staging model: reconciliation exceptions enriched with function data.

{{ config(materialized='view', schema='staging') }}

with source as (
    select
        re.id                                           as exception_id,
        re.function_id,
        fn.code                                         as function_code,
        fn.name                                         as function_name,
        fn.cost_center,
        re.period,
        re.account_code,
        re.account_name,
        re.variance_amount,
        re.variance_currency,
        re.aging_days,
        re.status,
        re.assignee,
        re.root_cause,
        re.resolution_note,
        re.resolved_at,
        re.created_at,
        re.updated_at,
        -- Derived fields
        case
            when re.aging_days > 30 then 'breach'
            when re.aging_days > 14 then 'at_risk'
            else 'within_sla'
        end                                             as sla_bucket,
        case
            when re.variance_amount > 100000 then 'high'
            when re.variance_amount > 25000  then 'medium'
            else 'low'
        end                                             as materiality_tier,
        case
            when re.status in ('open', 'in_progress', 'escalated') then true
            else false
        end                                             as is_open
    from {{ source('gcc_raw', 'reconciliation_exceptions') }} as re
    inner join {{ source('gcc_raw', 'gcc_functions') }}       as fn
        on re.function_id = fn.id
)

select * from source
