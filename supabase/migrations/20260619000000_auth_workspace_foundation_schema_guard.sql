-- Black Wings auth/workspace foundation schema guard.
-- Safe manual recovery migration for databases missing the current backend
-- identity/workspace foundation tables.
--
-- Backend authority remains the source of business authorization.
-- This migration creates only the tables needed by the current backend context
-- and CRM foundation endpoints; it does not seed data or create business rows.

create extension if not exists pgcrypto;

create or replace function public.set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create table if not exists public.business_workspaces (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  slug text not null,
  status text not null default 'active'
    check (status in ('active', 'suspended', 'archived')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.business_workspaces is
  'Primary tenant boundary. Backend authorization remains authority.';

create unique index if not exists business_workspaces_slug_active_key
  on public.business_workspaces (slug)
  where deleted_at is null;

create index if not exists business_workspaces_status_idx
  on public.business_workspaces (status);

create index if not exists business_workspaces_deleted_at_idx
  on public.business_workspaces (deleted_at);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'business_workspaces_set_updated_at'
  ) then
    create trigger business_workspaces_set_updated_at
    before update on public.business_workspaces
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.business_workspaces enable row level security;

create table if not exists public.user_profiles (
  id uuid primary key default gen_random_uuid(),
  auth_user_id uuid not null references auth.users (id) on delete restrict,
  display_name text,
  status text not null default 'active'
    check (status in ('active', 'disabled', 'deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.user_profiles is
  'Application profile mapped to Supabase Auth identity. Auth identity is not business authorization.';

create unique index if not exists user_profiles_auth_user_id_active_key
  on public.user_profiles (auth_user_id)
  where deleted_at is null;

create index if not exists user_profiles_status_idx
  on public.user_profiles (status);

create index if not exists user_profiles_deleted_at_idx
  on public.user_profiles (deleted_at);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'user_profiles_set_updated_at'
  ) then
    create trigger user_profiles_set_updated_at
    before update on public.user_profiles
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.user_profiles enable row level security;

create table if not exists public.workspace_memberships (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  user_profile_id uuid not null references public.user_profiles (id) on delete restrict,
  status text not null default 'active'
    check (status in ('invited', 'active', 'suspended', 'revoked')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.workspace_memberships is
  'Bridge between user identity and workspace-scoped business access.';

create unique index if not exists workspace_memberships_workspace_user_active_key
  on public.workspace_memberships (workspace_id, user_profile_id)
  where deleted_at is null;

create index if not exists workspace_memberships_workspace_id_idx
  on public.workspace_memberships (workspace_id);

create index if not exists workspace_memberships_user_profile_id_idx
  on public.workspace_memberships (user_profile_id);

create index if not exists workspace_memberships_status_idx
  on public.workspace_memberships (status);

create index if not exists workspace_memberships_deleted_at_idx
  on public.workspace_memberships (deleted_at);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'workspace_memberships_set_updated_at'
  ) then
    create trigger workspace_memberships_set_updated_at
    before update on public.workspace_memberships
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.workspace_memberships enable row level security;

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
