-- Settings preferences foundation.
-- User preferences are personal. Workspace preferences are business-wide.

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

create table if not exists public.user_app_preferences (
  id uuid primary key default gen_random_uuid(),
  user_profile_id uuid not null references public.user_profiles (id) on delete cascade,
  language text not null default 'english'
    check (language in ('english', 'hinglish', 'hindi', 'urdu')),
  theme text not null default 'dark'
    check (theme in ('dark')),
  date_format text not null default 'dd_mmm_yyyy'
    check (date_format in ('dd_mmm_yyyy', 'dd_mm_yyyy', 'mm_dd_yyyy', 'yyyy_mm_dd')),
  default_dashboard_view text not null default 'overview'
    check (default_dashboard_view in ('overview', 'modules', 'reports')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

comment on table public.user_app_preferences is
  'Personal app preferences for an authenticated user profile.';

create unique index if not exists user_app_preferences_user_profile_id_key
  on public.user_app_preferences (user_profile_id);

create index if not exists user_app_preferences_user_profile_id_idx
  on public.user_app_preferences (user_profile_id);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'user_app_preferences_set_updated_at'
  ) then
    create trigger user_app_preferences_set_updated_at
    before update on public.user_app_preferences
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.user_app_preferences enable row level security;

drop policy if exists user_app_preferences_select_own_policy on public.user_app_preferences;
create policy user_app_preferences_select_own_policy
on public.user_app_preferences
for select
to authenticated
using (
  user_profile_id = public.current_user_profile_id()
);

create table if not exists public.workspace_app_preferences (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete cascade,
  currency text not null default 'INR'
    check (currency ~ '^[A-Z]{3}$'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

comment on table public.workspace_app_preferences is
  'Business-wide app preferences for a workspace.';

create unique index if not exists workspace_app_preferences_workspace_id_key
  on public.workspace_app_preferences (workspace_id);

create index if not exists workspace_app_preferences_workspace_id_idx
  on public.workspace_app_preferences (workspace_id);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'workspace_app_preferences_set_updated_at'
  ) then
    create trigger workspace_app_preferences_set_updated_at
    before update on public.workspace_app_preferences
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.workspace_app_preferences enable row level security;

drop policy if exists workspace_app_preferences_select_member_policy on public.workspace_app_preferences;
create policy workspace_app_preferences_select_member_policy
on public.workspace_app_preferences
for select
to authenticated
using (
  public.is_active_workspace_member(workspace_id)
);
