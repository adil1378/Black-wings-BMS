-- Black Wings identity/workspace read RLS policies.
-- Minimal authenticated read-only policies for the Phase 3 foundation tables.
-- Backend authorization remains the business authority for all business actions.
-- Frontend state is not authority. AI is not a superuser.
-- No anonymous policies and no normal-user write policies are created here.

create or replace function public.current_user_profile_id()
returns uuid
language sql
stable
security definer
set search_path = public
as $$
  select up.id
  from public.user_profiles up
  where up.auth_user_id = auth.uid()
    and up.status = 'active'
    and up.deleted_at is null
  limit 1
$$;

comment on function public.current_user_profile_id() is
  'Returns the active application profile id for auth.uid(). Read-only helper for RLS; not business authorization.';

create or replace function public.is_active_workspace_member(target_workspace_id uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.workspace_memberships wm
    where wm.workspace_id = target_workspace_id
      and wm.user_profile_id = public.current_user_profile_id()
      and wm.status = 'active'
      and wm.deleted_at is null
  )
$$;

comment on function public.is_active_workspace_member(uuid) is
  'Returns whether auth.uid() maps to an active, non-deleted membership for the target workspace. RLS helper only.';

drop policy if exists user_profiles_select_own_policy on public.user_profiles;
create policy user_profiles_select_own_policy
on public.user_profiles
for select
to authenticated
using (
  auth_user_id = auth.uid()
  and status = 'active'
  and deleted_at is null
);

drop policy if exists business_workspaces_select_member_policy on public.business_workspaces;
create policy business_workspaces_select_member_policy
on public.business_workspaces
for select
to authenticated
using (
  status = 'active'
  and deleted_at is null
  and public.is_active_workspace_member(id)
);

drop policy if exists workspace_memberships_select_own_policy on public.workspace_memberships;
create policy workspace_memberships_select_own_policy
on public.workspace_memberships
for select
to authenticated
using (
  user_profile_id = public.current_user_profile_id()
  and status = 'active'
  and deleted_at is null
);

drop policy if exists roles_select_workspace_member_policy on public.roles;
create policy roles_select_workspace_member_policy
on public.roles
for select
to authenticated
using (
  workspace_id is not null
  and status = 'active'
  and deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

-- Global role visibility is intentionally deferred until backend authorization
-- and permission-aware UI requirements confirm the safe exposure model.

-- Direct permission visibility is intentionally deferred because permission
-- vocabulary may expose internal capability structure.

-- role_permissions visibility is intentionally deferred while direct permission
-- visibility remains deferred.

drop policy if exists membership_roles_select_own_policy on public.membership_roles;
create policy membership_roles_select_own_policy
on public.membership_roles
for select
to authenticated
using (
  deleted_at is null
  and exists (
    select 1
    from public.workspace_memberships wm
    where wm.id = membership_roles.membership_id
      and wm.user_profile_id = public.current_user_profile_id()
      and wm.status = 'active'
      and wm.deleted_at is null
  )
);

-- Deferred write policies:
-- business_workspaces insert/update/delete
-- user_profiles insert/update/delete
-- workspace_memberships insert/update/delete
-- roles insert/update/delete
-- permissions insert/update/delete
-- role_permissions insert/update/delete
-- membership_roles insert/update/delete
--
-- These remain backend-only until backend authorization, audit, approval,
-- and admin workflow rules are implemented.

