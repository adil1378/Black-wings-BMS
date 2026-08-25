-- Black Wings AI Asset Manager foundation.
-- Permanent workspace-scoped catalog for generated and reusable AI Studio assets.

create extension if not exists pgcrypto;

create table if not exists public.ai_assets (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  created_by uuid references public.user_profiles (id) on delete set null,
  source_asset_id uuid references public.ai_assets (id) on delete set null,
  source_generation_id text,
  asset_type text not null
    check (asset_type in ('image', 'voice', 'video', 'document', 'campaign', 'other')),
  name text not null,
  prompt text,
  content_text text,
  description text,
  folder text,
  tags text[] not null default '{}',
  is_favorite boolean not null default false,
  status text not null default 'active'
    check (status in ('active', 'archived', 'deleted', 'processing', 'failed')),
  engine text,
  provider text,
  model text,
  platform text,
  aspect_ratio text,
  duration_seconds numeric,
  size_bytes bigint,
  mime_type text,
  media_url text,
  preview_url text,
  download_url text,
  storage_bucket text,
  storage_path text,
  generation_time_seconds numeric,
  metadata jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  archived_at timestamptz,
  restored_at timestamptz,
  deleted_at timestamptz
);

comment on table public.ai_assets is
  'Workspace-scoped AI Studio asset catalog for generated media, documents, campaigns, prompts, and future brand assets.';

create index if not exists ai_assets_workspace_id_idx
  on public.ai_assets (workspace_id);

create index if not exists ai_assets_workspace_type_idx
  on public.ai_assets (workspace_id, asset_type);

create index if not exists ai_assets_workspace_status_idx
  on public.ai_assets (workspace_id, status);

create index if not exists ai_assets_workspace_created_at_idx
  on public.ai_assets (workspace_id, created_at desc);

create index if not exists ai_assets_workspace_favorite_idx
  on public.ai_assets (workspace_id, is_favorite)
  where deleted_at is null;

create index if not exists ai_assets_workspace_folder_idx
  on public.ai_assets (workspace_id, folder)
  where deleted_at is null;

create index if not exists ai_assets_tags_gin_idx
  on public.ai_assets using gin (tags);

create index if not exists ai_assets_metadata_gin_idx
  on public.ai_assets using gin (metadata);

create index if not exists ai_assets_search_idx
  on public.ai_assets using gin (
    to_tsvector(
      'simple',
      coalesce(name, '') || ' ' ||
      coalesce(prompt, '') || ' ' ||
      coalesce(content_text, '') || ' ' ||
      coalesce(description, '') || ' ' ||
      coalesce(folder, '')
    )
  );

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'ai_assets_set_updated_at'
  ) then
    create trigger ai_assets_set_updated_at
    before update on public.ai_assets
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.ai_assets enable row level security;

drop policy if exists ai_assets_select_member_policy on public.ai_assets;
create policy ai_assets_select_member_policy
on public.ai_assets
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);
