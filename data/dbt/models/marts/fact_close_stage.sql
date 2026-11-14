-- fact_close_stage.sql
-- Fact table: close stage summary for the current period.

{{ config(materialized='table', schema='marts') }}

with stages as (
    select
        cs.id                                           as stage_id,
        cs.period,
        cs.name                                         as stage_name,
        cs.display_order,
        cs.planned_start,
        cs.planned_end,
        cs.actual_start,
        cs.actual_end,
        cs.completion_pct,
        cs.status,
        cs.tasks_total,
        cs.tasks_complete,
        cs.at_risk_count,
        cs.tasks_total - cs.tasks_complete              as tasks_remaining,
        -- SLA calculations
        case
            when cs.actual_end is not null
                 and cs.actual_end > cs.planned_end then true
            else false
        end                                             as is_delayed,
        case
            when cs.planned_end < current_date
                 and cs.status not in ('complete') then true
            else false
        end                                             as is_overdue,
        -- at-risk flag
        cs.at_risk_count > 0                            as has_risk,
        -- Completion band
        case
            when cs.completion_pct = 100 then 'complete'
            when cs.completion_pct >= 75  then 'on_track'
            when cs.completion_pct >= 50  then 'at_risk'
            when cs.completion_pct > 0    then 'behind'
            else 'not_started'
        end                                             as completion_band,
        cs.created_at,
        cs.updated_at
    from {{ source('gcc_raw', 'close_stages') }} as cs
),

-- Aggregate task-level risk per stage
task_risk as (
    select
        stage_id,
        count(*) filter (where is_at_risk = true)       as risk_task_count,
        count(*) filter (where status = 'blocked')      as blocked_task_count,
        count(*) filter (where
            due_date < current_date
            and status not in ('complete', 'resolved'))  as overdue_task_count
    from {{ source('gcc_raw', 'close_tasks') }}
    group by stage_id
)

select
    s.*,
    coalesce(tr.risk_task_count,    0) as risk_task_count,
    coalesce(tr.blocked_task_count, 0) as blocked_task_count,
    coalesce(tr.overdue_task_count, 0) as overdue_task_count,
    '{{ var("data_label") }}'          as data_label
from stages as s
left join task_risk as tr on s.stage_id = tr.stage_id
where s.period = '{{ var("current_period") }}'
order by s.display_order
