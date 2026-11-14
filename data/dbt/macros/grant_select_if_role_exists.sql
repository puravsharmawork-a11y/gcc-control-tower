{# Grants SELECT to a read-only role, but only if that role exists.
   (A bare GRANT fails the whole dbt run on databases where the role was never created.) #}
{% macro grant_select_if_role_exists(relation, role='readonly_user') %}
do $$
begin
    if exists (select 1 from pg_roles where rolname = '{{ role }}') then
        execute 'grant select on {{ relation }} to {{ role }}';
    end if;
end
$$
{% endmacro %}
