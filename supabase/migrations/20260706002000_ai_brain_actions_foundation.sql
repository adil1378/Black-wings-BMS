-- Ask AI action planning and action memory foundation.
-- Business actions are previewed and audited here; real execution stays disabled in Phase 1A.

create table if not exists public.ai_action_plans (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete cascade,
  user_profile_id uuid not null references public.user_profiles (id) on delete cascade,
  conversation_id text,
  action_type text not null,
  permission_key text not null,
  permission_action text not null,
  payload jsonb not null default '{}'::jsonb,
  preview_summary text not null,
  missing_details jsonb not null default '[]'::jsonb,
  confirmation_level text not null default 'normal',
  status text not null default 'pending',
  expires_at timestamptz not null,
  confirmed_at timestamptz,
  cancelled_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint ai_action_plans_status_check check (
    status in ('pending', 'confirmed', 'cancelled', 'expired', 'executed', 'failed')
  ),
  constraint ai_action_plans_confirmation_level_check check (
    confirmation_level in ('none', 'normal', 'strong')
  ),
  constraint ai_action_plans_missing_details_array_check check (jsonb_typeof(missing_details) = 'array'),
  constraint ai_action_plans_payload_object_check check (jsonb_typeof(payload) = 'object')
);

comment on table public.ai_action_plans is
  'Workspace-scoped Ask AI action previews awaiting confirmation. Real business mutations are handled by backend services only.';

create index if not exists ai_action_plans_workspace_id_idx
  on public.ai_action_plans (workspace_id);

create index if not exists ai_action_plans_user_profile_id_idx
  on public.ai_action_plans (user_profile_id);

create index if not exists ai_action_plans_action_type_idx
  on public.ai_action_plans (action_type);

create index if not exists ai_action_plans_status_idx
  on public.ai_action_plans (status);

create index if not exists ai_action_plans_expires_at_idx
  on public.ai_action_plans (expires_at);

create index if not exists ai_action_plans_workspace_status_idx
  on public.ai_action_plans (workspace_id, status);

create table if not exists public.ai_action_history (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete cascade,
  user_profile_id uuid not null references public.user_profiles (id) on delete cascade,
  action_plan_id uuid references public.ai_action_plans (id) on delete set null,
  action_type text not null,
  permission_key text not null,
  permission_action text not null,
  payload jsonb not null default '{}'::jsonb,
  status text not null,
  result jsonb,
  error_message text,
  confirmed_at timestamptz,
  executed_at timestamptz,
  created_at timestamptz not null default now(),
  constraint ai_action_history_status_check check (
    status in ('planned', 'confirmed', 'execution_disabled', 'executed', 'failed', 'cancelled')
  ),
  constraint ai_action_history_payload_object_check check (jsonb_typeof(payload) = 'object'),
  constraint ai_action_history_result_object_check check (result is null or jsonb_typeof(result) = 'object')
);

comment on table public.ai_action_history is
  'Workspace-scoped audit trail for Ask AI action planning, confirmations, and future execution results.';

create index if not exists ai_action_history_workspace_id_idx
  on public.ai_action_history (workspace_id);

create index if not exists ai_action_history_user_profile_id_idx
  on public.ai_action_history (user_profile_id);

create index if not exists ai_action_history_action_type_idx
  on public.ai_action_history (action_type);

create index if not exists ai_action_history_status_idx
  on public.ai_action_history (status);

create index if not exists ai_action_history_action_plan_id_idx
  on public.ai_action_history (action_plan_id);

create index if not exists ai_action_history_workspace_status_idx
  on public.ai_action_history (workspace_id, status);

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'ai_action_plans_set_updated_at'
  ) then
    create trigger ai_action_plans_set_updated_at
    before update on public.ai_action_plans
    for each row
    execute function public.set_updated_at();
  end if;
end $$;

alter table public.ai_action_plans enable row level security;
alter table public.ai_action_history enable row level security;

drop policy if exists ai_action_plans_select_member_policy on public.ai_action_plans;
create policy ai_action_plans_select_member_policy
on public.ai_action_plans
for select
to authenticated
using (
  exists (
    select 1
    from public.workspace_memberships wm
    where wm.workspace_id = ai_action_plans.workspace_id
      and wm.user_profile_id = public.current_user_profile_id()
      and wm.status = 'active'
      and wm.deleted_at is null
  )
);

drop policy if exists ai_action_history_select_member_policy on public.ai_action_history;
create policy ai_action_history_select_member_policy
on public.ai_action_history
for select
to authenticated
using (
  exists (
    select 1
    from public.workspace_memberships wm
    where wm.workspace_id = ai_action_history.workspace_id
      and wm.user_profile_id = public.current_user_profile_id()
      and wm.status = 'active'
      and wm.deleted_at is null
  )
);
