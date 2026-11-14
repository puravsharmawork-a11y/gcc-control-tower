-- stg_close_tasks.sql
-- Staging model: close stages and tasks, joined and enriched.

{{ config(materialized='view', schema='staging') }}

with stages as (
    select
        cs.id                                   as stage_id,
        cs.period,
        cs.name                                 as stage_name,
        cs.display_order,
        cs.planned_start,
        cs.planned_end,
        cs.actual_start,
        cs.actual_end,
        cs.completion_pct,
        cs.status                               as stage_status,
        cs.tasks_total,
        cs.tasks_complete,
        cs.at_risk_count,
        cs.tasks_total - cs.tasks_complete      as tasks_remaining,
        case
            when cs.actual_end is not null
                 and cs.actual_end > cs.planned_end then true
            else false
        end                                     as is_delayed,
        date_part('day', cs.planned_end - cs.planned_start) as planned_duration_days
    from {{ source('gcc_raw', 'close_stages') }} as cs
    where cs.period = '{{ var("current_period") }}'
),

tasks as (
    select
        ct.id                                   as task_id,
        ct.stage_id,
        fn.code                                 as function_code,
        fn.name                                 as function_name,
        ct.name                                 as task_name,
        ct.owner,
        ct.due_date,
        ct.completed_at,
        ct.status                               as task_status,
        ct.is_at_risk,
        ct.blocker_note,
        case
            when ct.due_date < current_date
                 and ct.status not in ('complete', 'resolved') then true
            else false
        end                                     as is_overdue,
        ct.created_at,
        ct.updated_at
    from {{ source('gcc_raw', 'close_tasks') }}     as ct
    left join {{ source('gcc_raw', 'gcc_functions') }} as fn
        on ct.function_id = fn.id
)

select
    t.*,
    s.period,
    s.stage_name,
    s.display_order,
    s.planned_start,
    s.planned_end,
    s.stage_status,
    s.completion_pct         as stage_completion_pct,
    s.is_delayed             as stage_is_delayed
from tasks as t
inner join stages as s on t.stage_id = s.stage_id
