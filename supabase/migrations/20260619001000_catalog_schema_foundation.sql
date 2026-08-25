-- Black Wings catalog schema foundation.
--
-- Schema-only migration for workspace-scoped Catalog/Product persistence.
-- No seed data, product records, CRUD routes, or frontend behavior are added.
-- Backend authorization remains the authority for business actions.
-- RLS read policies are a safety layer; write policies remain deferred.

create extension if not exists pgcrypto;

create table if not exists public.catalog_products (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  name text not null,
  slug text not null,
  sku text,
  description text,
  type text not null default 'product'
    check (type in ('product', 'service', 'bundle', 'digital')),
  status text not null default 'draft'
    check (status in ('draft', 'active', 'archived')),
  created_by_profile_id uuid references public.user_profiles (id) on delete set null,
  updated_by_profile_id uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.catalog_products is
  'Workspace-scoped product and service records. Backend authorization remains authority.';

create index if not exists catalog_products_workspace_id_idx
  on public.catalog_products (workspace_id);

create index if not exists catalog_products_status_idx
  on public.catalog_products (status);

create index if not exists catalog_products_deleted_at_idx
  on public.catalog_products (deleted_at);

create unique index if not exists catalog_products_workspace_slug_active_key
  on public.catalog_products (workspace_id, slug)
  where deleted_at is null;

create unique index if not exists catalog_products_workspace_sku_active_key
  on public.catalog_products (workspace_id, sku)
  where sku is not null
    and deleted_at is null;

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'catalog_products_set_updated_at'
  ) then
    create trigger catalog_products_set_updated_at
    before update on public.catalog_products
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.catalog_products enable row level security;

create table if not exists public.catalog_categories (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  parent_category_id uuid references public.catalog_categories (id) on delete restrict,
  name text not null,
  slug text not null,
  description text,
  status text not null default 'active'
    check (status in ('active', 'archived')),
  created_by_profile_id uuid references public.user_profiles (id) on delete set null,
  updated_by_profile_id uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.catalog_categories is
  'Workspace-scoped catalog category taxonomy. Backend authorization remains authority.';

create index if not exists catalog_categories_workspace_id_idx
  on public.catalog_categories (workspace_id);

create index if not exists catalog_categories_parent_category_id_idx
  on public.catalog_categories (parent_category_id);

create index if not exists catalog_categories_status_idx
  on public.catalog_categories (status);

create index if not exists catalog_categories_deleted_at_idx
  on public.catalog_categories (deleted_at);

create unique index if not exists catalog_categories_workspace_slug_active_key
  on public.catalog_categories (workspace_id, slug)
  where deleted_at is null;

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'catalog_categories_set_updated_at'
  ) then
    create trigger catalog_categories_set_updated_at
    before update on public.catalog_categories
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.catalog_categories enable row level security;

create table if not exists public.catalog_product_categories (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  product_id uuid not null references public.catalog_products (id) on delete restrict,
  category_id uuid not null references public.catalog_categories (id) on delete restrict,
  created_by_profile_id uuid references public.user_profiles (id) on delete set null,
  updated_by_profile_id uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table public.catalog_product_categories is
  'Workspace-scoped bridge between catalog products and categories.';

create index if not exists catalog_product_categories_workspace_id_idx
  on public.catalog_product_categories (workspace_id);

create index if not exists catalog_product_categories_product_id_idx
  on public.catalog_product_categories (product_id);

create index if not exists catalog_product_categories_category_id_idx
  on public.catalog_product_categories (category_id);

create index if not exists catalog_product_categories_deleted_at_idx
  on public.catalog_product_categories (deleted_at);

create unique index if not exists catalog_product_categories_active_key
  on public.catalog_product_categories (product_id, category_id)
  where deleted_at is null;

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'catalog_product_categories_set_updated_at'
  ) then
    create trigger catalog_product_categories_set_updated_at
    before update on public.catalog_product_categories
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.catalog_product_categories enable row level security;

create table if not exists public.catalog_prices (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  product_id uuid not null references public.catalog_products (id) on delete restrict,
  currency_code text not null,
  amount_minor bigint not null check (amount_minor >= 0),
  price_type text not null default 'base'
    check (price_type in ('base', 'sale', 'contract')),
  status text not null default 'active'
    check (status in ('active', 'inactive', 'archived')),
  starts_at timestamptz,
  ends_at timestamptz,
  created_by_profile_id uuid references public.user_profiles (id) on delete set null,
  updated_by_profile_id uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  check (ends_at is null or starts_at is null or ends_at > starts_at)
);

comment on table public.catalog_prices is
  'Workspace-scoped product pricing foundation. Pricing rules engine is deferred.';

create index if not exists catalog_prices_workspace_id_idx
  on public.catalog_prices (workspace_id);

create index if not exists catalog_prices_product_id_idx
  on public.catalog_prices (product_id);

create index if not exists catalog_prices_workspace_product_currency_idx
  on public.catalog_prices (workspace_id, product_id, currency_code);

create index if not exists catalog_prices_status_idx
  on public.catalog_prices (status);

create index if not exists catalog_prices_deleted_at_idx
  on public.catalog_prices (deleted_at);

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'catalog_prices_set_updated_at'
  ) then
    create trigger catalog_prices_set_updated_at
    before update on public.catalog_prices
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.catalog_prices enable row level security;

create table if not exists public.catalog_inventory (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references public.business_workspaces (id) on delete restrict,
  product_id uuid not null references public.catalog_products (id) on delete restrict,
  location_name text not null default 'default',
  quantity_on_hand numeric(18, 4) not null default 0,
  quantity_reserved numeric(18, 4) not null default 0,
  status text not null default 'active'
    check (status in ('active', 'inactive', 'archived')),
  created_by_profile_id uuid references public.user_profiles (id) on delete set null,
  updated_by_profile_id uuid references public.user_profiles (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz,
  check (quantity_on_hand >= 0),
  check (quantity_reserved >= 0)
);

comment on table public.catalog_inventory is
  'Workspace-scoped product inventory foundation with simple location names.';

create index if not exists catalog_inventory_workspace_id_idx
  on public.catalog_inventory (workspace_id);

create index if not exists catalog_inventory_product_id_idx
  on public.catalog_inventory (product_id);

create index if not exists catalog_inventory_status_idx
  on public.catalog_inventory (status);

create index if not exists catalog_inventory_deleted_at_idx
  on public.catalog_inventory (deleted_at);

create unique index if not exists catalog_inventory_workspace_product_location_active_key
  on public.catalog_inventory (workspace_id, product_id, location_name)
  where deleted_at is null;

do $$
begin
  if not exists (
    select 1 from pg_trigger where tgname = 'catalog_inventory_set_updated_at'
  ) then
    create trigger catalog_inventory_set_updated_at
    before update on public.catalog_inventory
    for each row
    execute function public.set_updated_at();
  end if;
end;
$$;

alter table public.catalog_inventory enable row level security;

drop policy if exists catalog_products_select_workspace_member_policy on public.catalog_products;
create policy catalog_products_select_workspace_member_policy
on public.catalog_products
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

drop policy if exists catalog_categories_select_workspace_member_policy on public.catalog_categories;
create policy catalog_categories_select_workspace_member_policy
on public.catalog_categories
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

drop policy if exists catalog_product_categories_select_workspace_member_policy on public.catalog_product_categories;
create policy catalog_product_categories_select_workspace_member_policy
on public.catalog_product_categories
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

drop policy if exists catalog_prices_select_workspace_member_policy on public.catalog_prices;
create policy catalog_prices_select_workspace_member_policy
on public.catalog_prices
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

drop policy if exists catalog_inventory_select_workspace_member_policy on public.catalog_inventory;
create policy catalog_inventory_select_workspace_member_policy
on public.catalog_inventory
for select
to authenticated
using (
  deleted_at is null
  and public.is_active_workspace_member(workspace_id)
);

-- Deferred write policies:
-- catalog_products insert/update/delete
-- catalog_categories insert/update/delete
-- catalog_product_categories insert/update/delete
-- catalog_prices insert/update/delete
-- catalog_inventory insert/update/delete
--
-- These remain backend-only until role, permission, audit, and approval rules
-- are implemented.
