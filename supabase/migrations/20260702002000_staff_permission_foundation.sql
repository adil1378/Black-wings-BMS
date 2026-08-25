-- Staff permission foundation for workspace-scoped access management.
-- This table does not replace Supabase Auth or workspace_memberships.
-- It stores owner-managed staff profiles and future login-linked permissions.

create table if not exists public.business_staff_members (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  user_profile_id uuid references public.user_profiles (id) on delete set null,
  name text not null,
  email text,
  phone text,
  role text not null
    check (role in ('owner', 'manager', 'staff', 'cashier')),
  status text not null default 'active'
    check (status in ('active', 'invited', 'archived')),
  permissions jsonb not null default '{}'::jsonb,
  created_by uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz
);

comment on table public.business_staff_members is
  'Owner-managed staff access profiles for a workspace. Auth identity remains in user_profiles and workspace_memberships.';

create index if not exists business_staff_members_workspace_id_idx
  on public.business_staff_members (workspace_id);

create index if not exists business_staff_members_workspace_status_idx
  on public.business_staff_members (workspace_id, status);

create index if not exists business_staff_members_workspace_role_idx
  on public.business_staff_members (workspace_id, role);

create index if not exists business_staff_members_user_profile_id_idx
  on public.business_staff_members (user_profile_id);

create index if not exists business_staff_members_archived_at_idx
  on public.business_staff_members (archived_at);

create index if not exists business_staff_members_permissions_gin_idx
  on public.business_staff_members using gin (permissions);

drop trigger if exists business_staff_members_set_updated_at on public.business_staff_members;
create trigger business_staff_members_set_updated_at
before update on public.business_staff_members
for each row
execute function public.set_updated_at();

alter table public.business_staff_members enable row level security;

drop policy if exists business_staff_members_select_member_policy on public.business_staff_members;
create policy business_staff_members_select_member_policy
on public.business_staff_members
for select
to authenticated
using (
  public.is_active_workspace_member(workspace_id)
);
