-- Black Wings manual first-user/workspace bootstrap.
--
-- Run this manually in the Supabase SQL Editor after:
-- 1. The auth/workspace foundation schema exists.
-- 2. The first user has already signed up or logged in through Supabase Auth.
--
-- Replace only the placeholder values in the `bootstrap_input` CTE.
-- Do not paste passwords, tokens, service role keys, database URLs, or JWTs here.

begin;

with bootstrap_input as (
  select
    'REPLACE_WITH_USER_EMAIL@example.com'::text as user_email,
    'Black Wings Owner'::text as display_name,
    'Black Wings Demo Workspace'::text as workspace_name,
    'black-wings-demo'::text as workspace_slug
),
auth_user as (
  select au.id as auth_user_id
  from auth.users au
  join bootstrap_input bi on lower(au.email) = lower(bi.user_email)
  where au.deleted_at is null
  limit 1
),
updated_profile as (
  update public.user_profiles up
  set
    display_name = bi.display_name,
    status = 'active',
    updated_at = now()
  from auth_user au
  cross join bootstrap_input bi
  where up.auth_user_id = au.auth_user_id
    and up.deleted_at is null
  returning up.id, up.auth_user_id
),
inserted_profile as (
  insert into public.user_profiles (
    auth_user_id,
    display_name,
    status
  )
  select
    au.auth_user_id,
    bi.display_name,
    'active'
  from auth_user au
  cross join bootstrap_input bi
  where not exists (
    select 1
    from public.user_profiles up
    where up.auth_user_id = au.auth_user_id
      and up.deleted_at is null
  )
  returning id, auth_user_id
),
selected_profile as (
  select id, auth_user_id
  from updated_profile
  union all
  select id, auth_user_id
  from inserted_profile
  union all
  select up.id, up.auth_user_id
  from public.user_profiles up
  join auth_user au on au.auth_user_id = up.auth_user_id
  where up.deleted_at is null
  order by id
  limit 1
),
updated_workspace as (
  update public.business_workspaces bw
  set
    name = bi.workspace_name,
    status = 'active',
    updated_at = now()
  from bootstrap_input bi
  where bw.slug = bi.workspace_slug
    and bw.deleted_at is null
  returning bw.id, bw.slug
),
inserted_workspace as (
  insert into public.business_workspaces (
    name,
    slug,
    status
  )
  select
    bi.workspace_name,
    bi.workspace_slug,
    'active'
  from bootstrap_input bi
  where not exists (
    select 1
    from public.business_workspaces bw
    where bw.slug = bi.workspace_slug
      and bw.deleted_at is null
  )
  returning id, slug
),
selected_workspace as (
  select id, slug
  from updated_workspace
  union all
  select id, slug
  from inserted_workspace
  union all
  select bw.id, bw.slug
  from public.business_workspaces bw
  join bootstrap_input bi on bi.workspace_slug = bw.slug
  where bw.deleted_at is null
  order by id
  limit 1
),
updated_membership as (
  update public.workspace_memberships wm
  set
    status = 'active',
    updated_at = now()
  from selected_workspace sw
  cross join selected_profile sp
  where wm.workspace_id = sw.id
    and wm.user_profile_id = sp.id
    and wm.deleted_at is null
  returning wm.id, wm.workspace_id, wm.user_profile_id
),
inserted_membership as (
  insert into public.workspace_memberships (
    workspace_id,
    user_profile_id,
    status
  )
  select
    sw.id,
    sp.id,
    'active'
  from selected_workspace sw
  cross join selected_profile sp
  where not exists (
    select 1
    from public.workspace_memberships wm
    where wm.workspace_id = sw.id
      and wm.user_profile_id = sp.id
      and wm.deleted_at is null
  )
  returning id, workspace_id, user_profile_id
)
select
  case
    when not exists (select 1 from auth_user)
      then 'auth_user_not_found_for_email'
    when not exists (select 1 from selected_profile)
      then 'profile_not_created'
    when not exists (select 1 from selected_workspace)
      then 'workspace_not_created'
    when exists (select 1 from inserted_membership)
      then 'bootstrap_created'
    when exists (select 1 from updated_membership)
      then 'bootstrap_reactivated'
    when exists (
      select 1
      from public.workspace_memberships wm
      join selected_workspace sw on sw.id = wm.workspace_id
      join selected_profile sp on sp.id = wm.user_profile_id
      where wm.deleted_at is null
    )
      then 'bootstrap_already_existed'
    else 'membership_not_created'
  end as bootstrap_status,
  (select id from selected_profile) as user_profile_id,
  (select id from selected_workspace) as workspace_id,
  coalesce(
    (select id from inserted_membership),
    (select id from updated_membership),
    (
      select wm.id
      from public.workspace_memberships wm
      join selected_workspace sw on sw.id = wm.workspace_id
      join selected_profile sp on sp.id = wm.user_profile_id
      where wm.deleted_at is null
      limit 1
    )
  ) as workspace_membership_id;

commit;
