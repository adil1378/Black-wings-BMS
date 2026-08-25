-- Black Wings document text chunks foundation.
-- Adds extraction state to document metadata and workspace-scoped chunks for future AI retrieval.
-- This phase stores text chunks only; embeddings/vector search are intentionally deferred.

alter table public.business_documents
  add column if not exists text_extracted_at timestamptz,
  add column if not exists processing_error text;

comment on column public.business_documents.text_extracted_at is
  'Set when text extraction and chunk storage succeed for the document.';

comment on column public.business_documents.processing_error is
  'Safe processing error or unsupported-format reason for document text extraction.';

create table if not exists public.business_document_chunks (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  document_id uuid not null references public.business_documents (id) on delete cascade,
  chunk_index integer not null check (chunk_index >= 0),
  content_text text not null,
  content_hash text not null,
  char_count integer not null check (char_count > 0),
  token_count integer,
  embedding_model text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.business_document_chunks is
  'Workspace-scoped extracted document text chunks for future AI Business Brain retrieval.';

create unique index if not exists business_document_chunks_active_document_index_key
  on public.business_document_chunks (document_id, chunk_index)
  where deleted_at is null;

create index if not exists business_document_chunks_workspace_id_idx
  on public.business_document_chunks (workspace_id)
  where deleted_at is null;

create index if not exists business_document_chunks_document_id_idx
  on public.business_document_chunks (document_id)
  where deleted_at is null;

create index if not exists business_document_chunks_workspace_document_idx
  on public.business_document_chunks (workspace_id, document_id, chunk_index)
  where deleted_at is null;

create index if not exists business_document_chunks_content_hash_idx
  on public.business_document_chunks (content_hash)
  where deleted_at is null;

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'business_document_chunks_set_updated_at'
  ) then
    create trigger business_document_chunks_set_updated_at
    before update on public.business_document_chunks
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.business_document_chunks enable row level security;

drop policy if exists business_document_chunks_select_member_policy on public.business_document_chunks;
create policy business_document_chunks_select_member_policy
on public.business_document_chunks
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);
