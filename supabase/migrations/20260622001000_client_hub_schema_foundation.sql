-- Black Wings Client Hub foundation.
-- Workspace-scoped clients, leads, partners, vendors, and relationship notes.

create extension if not exists pgcrypto;

create table if not exists public.client_hub_clients (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  created_by uuid references public.user_profiles (id) on delete set null,
  name text not null,
  type text not null default 'lead'
    check (type in ('customer', 'lead', 'partner', 'vendor', 'other')),
  phone text,
  email text,
  company text,
  status text not null default 'active'
    check (status in ('active', 'new', 'contacted', 'qualified', 'inactive', 'archived')),
  follow_up_status text not null default 'none'
    check (follow_up_status in ('none', 'needed', 'scheduled', 'completed', 'blocked')),
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz,
  deleted_at timestamptz
);

comment on table public.client_hub_clients is
  'Workspace-scoped Client Hub relationship records.';

create index if not exists client_hub_clients_workspace_id_idx
  on public.client_hub_clients (workspace_id);

create index if not exists client_hub_clients_created_by_idx
  on public.client_hub_clients (created_by);

create index if not exists client_hub_clients_type_idx
  on public.client_hub_clients (type);

create index if not exists client_hub_clients_status_idx
  on public.client_hub_clients (status);

create index if not exists client_hub_clients_follow_up_status_idx
  on public.client_hub_clients (follow_up_status);

create index if not exists client_hub_clients_deleted_at_idx
  on public.client_hub_clients (deleted_at);

create index if not exists client_hub_clients_workspace_name_idx
  on public.client_hub_clients (workspace_id, lower(name))
  where deleted_at is null;

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'client_hub_clients_set_updated_at'
  ) then
    create trigger client_hub_clients_set_updated_at
    before update on public.client_hub_clients
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.client_hub_clients enable row level security;

drop policy if exists client_hub_clients_select_member_policy on public.client_hub_clients;
create policy client_hub_clients_select_member_policy
on public.client_hub_clients
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);
