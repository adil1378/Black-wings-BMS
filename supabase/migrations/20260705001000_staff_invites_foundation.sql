-- Staff invite foundation.
-- Raw invite tokens must never be stored. Store only invite_token_hash.

create table if not exists public.business_staff_invites (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  staff_member_id uuid not null references public.business_staff_members (id) on delete cascade,
  email text,
  phone text,
  invite_token_hash text not null,
  status text not null default 'pending'
    check (status in ('pending', 'accepted', 'cancelled', 'expired')),
  expires_at timestamptz not null,
  accepted_at timestamptz,
  accepted_by_user_profile_id uuid references public.user_profiles (id) on delete set null,
  created_by uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  cancelled_at timestamptz,
  last_sent_at timestamptz
);

comment on table public.business_staff_invites is
  'Workspace-scoped Staff invite records. Stores token hashes only; raw invite tokens are returned only at create/resend time.';

create index if not exists business_staff_invites_workspace_id_idx
  on public.business_staff_invites (workspace_id);

create index if not exists business_staff_invites_workspace_status_idx
  on public.business_staff_invites (workspace_id, status);

create unique index if not exists business_staff_invites_token_hash_idx
  on public.business_staff_invites (invite_token_hash);

create unique index if not exists business_staff_invites_pending_email_idx
  on public.business_staff_invites (workspace_id, lower(email))
  where status = 'pending' and email is not null;

create unique index if not exists business_staff_members_workspace_user_profile_active_idx
  on public.business_staff_members (workspace_id, user_profile_id)
  where user_profile_id is not null
    and status = 'active'
    and archived_at is null;

drop trigger if exists business_staff_invites_set_updated_at on public.business_staff_invites;
create trigger business_staff_invites_set_updated_at
before update on public.business_staff_invites
for each row
execute function public.set_updated_at();

alter table public.business_staff_invites enable row level security;

drop policy if exists business_staff_invites_select_member_policy on public.business_staff_invites;
create policy business_staff_invites_select_member_policy
on public.business_staff_invites
for select
to authenticated
using (
  public.is_active_workspace_member(workspace_id)
);
