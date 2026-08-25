-- Black Wings Product & Inventory expansion.
-- Local schema-only migration. No seed data and no remote database commands.

alter table public.catalog_products
  add column if not exists unit text not null default 'unit';

alter table public.catalog_inventory
  add column if not exists low_stock_threshold numeric(18, 4) not null default 0;

create index if not exists catalog_products_workspace_status_type_idx
  on public.catalog_products (workspace_id, status, type)
  where deleted_at is null;

create index if not exists catalog_products_workspace_name_search_idx
  on public.catalog_products (workspace_id, lower(name))
  where deleted_at is null;

create index if not exists catalog_product_categories_workspace_category_active_idx
  on public.catalog_product_categories (workspace_id, category_id)
  where deleted_at is null;
