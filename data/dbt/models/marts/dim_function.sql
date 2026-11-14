-- dim_function.sql
-- Dimension table: GCC functions with current headcount snapshot.

{{ config(materialized='table', schema='marts') }}

with functions as (
    select * from {{ source('gcc_raw', 'gcc_functions') }}
    where is_active = true
),

latest_hc as (
    select distinct on (function_id)
        function_id,
        headcount,
        open_roles,
        attrition_ytd,
        snapshot_date  as hc_as_of
    from {{ source('gcc_raw', 'headcount_snapshots') }}
    order by function_id, snapshot_date desc
),

function_leads as (
    select
        f.id,
        f.code,
        f.name,
        f.cost_center,
        u.full_name   as head_name,
        u.email       as head_email,
        lh.headcount,
        lh.open_roles,
        lh.attrition_ytd,
        lh.hc_as_of,
        f.created_at
    from functions         as f
    left join {{ source('gcc_raw', 'users') }} as u on f.head_user_id = u.id
    left join latest_hc    as lh on f.id = lh.function_id
)

select
    *,
    headcount + coalesce(open_roles, 0)  as budgeted_hc,
    '{{ var("data_label") }}'            as data_label
from function_leads
