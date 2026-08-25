-- Black Wings Money / Payments foundation.
-- Manual workspace-scoped income, expenses, receivables, and payables.

create extension if not exists pgcrypto;

create table if not exists public.money_transactions (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  created_by uuid references public.user_profiles (id) on delete set null,
  type text not null
    check (type in ('income', 'expense', 'receivable', 'payable')),
  status text not null
    check (status in ('paid', 'pending', 'failed', 'cancelled')),
  amount numeric not null check (amount >= 0),
  currency text not null default 'INR',
  payment_method text not null
    check (payment_method in ('cash', 'upi', 'bank', 'credit', 'other')),
  counterparty_name text,
  counterparty_type text
    check (counterparty_type is null or counterparty_type in ('customer', 'supplier', 'other')),
  category text,
  note text,
  transaction_date date not null,
  due_date date,
  paid_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.money_transactions is
  'Workspace-scoped manual Money / Payments records.';

create index if not exists money_transactions_workspace_id_idx
  on public.money_transactions (workspace_id);

create index if not exists money_transactions_workspace_transaction_date_idx
  on public.money_transactions (workspace_id, transaction_date);

create index if not exists money_transactions_workspace_status_idx
  on public.money_transactions (workspace_id, status);

create index if not exists money_transactions_workspace_type_idx
  on public.money_transactions (workspace_id, type);

create index if not exists money_transactions_deleted_at_idx
  on public.money_transactions (deleted_at);

do $$
begin
  if not exists (
    select 1
    from pg_trigger
    where tgname = 'money_transactions_set_updated_at'
  ) then
    create trigger money_transactions_set_updated_at
    before update on public.money_transactions
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.money_transactions enable row level security;

drop policy if exists money_transactions_select_member_policy on public.money_transactions;
create policy money_transactions_select_member_policy
on public.money_transactions
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);
