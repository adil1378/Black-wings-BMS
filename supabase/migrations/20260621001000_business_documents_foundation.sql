-- Black Wings business documents foundation.
-- Adds workspace-scoped document metadata and a safe setup completion marker.
-- File contents belong in storage; this table stores metadata only.

create extension if not exists pgcrypto;

insert into storage.buckets (id, name, public)
values ('business-documents', 'business-documents', false)
on conflict (id) do nothing;

alter table public.business_workspaces
  add column if not exists documents_setup_completed_at timestamptz;

comment on column public.business_workspaces.documents_setup_completed_at is
  'Marks the business documents setup step as completed for the workspace.';

create table if not exists public.business_documents (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  uploaded_by uuid references public.user_profiles (id) on delete set null,
  title text,
  category text not null,
  file_name text not null,
  storage_path text not null,
  content_type text,
  size_bytes bigint,
  status text not null default 'uploaded'
    check (status in ('uploaded', 'processing_pending', 'failed', 'deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.business_documents is
  'Workspace-scoped document metadata for future AI Business Brain retrieval.';

create unique index if not exists business_documents_storage_path_key
  on public.business_documents (storage_path)
  where deleted_at is null;

create index if not exists business_documents_workspace_id_idx
  on public.business_documents (workspace_id);

create index if not exists business_documents_uploaded_by_idx
  on public.business_documents (uploaded_by);

create index if not exists business_documents_category_idx
  on public.business_documents (category);

create index if not exists business_documents_status_idx
  on public.business_documents (status);

create index if not exists business_documents_deleted_at_idx
  on public.business_documents (deleted_at);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'business_documents_set_updated_at'
  ) then
    create trigger business_documents_set_updated_at
    before update on public.business_documents
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.business_documents enable row level security;

drop policy if exists business_documents_select_member_policy on public.business_documents;
create policy business_documents_select_member_policy
on public.business_documents
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);
