-- Black Wings initial identity and workspace foundation.
-- Backend authorization remains the authority for business actions.
-- RLS is enabled as a safety layer; concrete RLS policies are deferred.
-- Rollback note: this migration is intended to be reviewed before first apply.
-- If reversal is needed before production use, drop dependent tables in reverse
-- order, then drop set_updated_at() only if no later migration depends on it.

create extension if not exists pgcrypto;

create or replace function set_updated_at()
returns trigger
language plpgsql
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create table business_workspaces (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  slug text not null,
  status text not null default 'active'
    check (status in ('active', 'suspended', 'archived')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table business_workspaces is
  'Primary tenant boundary. Backend authorization remains authority. RLS policies are deferred.';
comment on column business_workspaces.deleted_at is
  'Soft-delete marker; lifecycle semantics require backend governance.';

create unique index business_workspaces_slug_active_key
  on business_workspaces (slug)
  where deleted_at is null;

create index business_workspaces_status_idx
  on business_workspaces (status);

create index business_workspaces_deleted_at_idx
  on business_workspaces (deleted_at);

create trigger business_workspaces_set_updated_at
before update on business_workspaces
for each row
execute function set_updated_at();

alter table business_workspaces enable row level security;

create table user_profiles (
  id uuid primary key default gen_random_uuid(),
  auth_user_id uuid not null references auth.users (id) on delete restrict,
  display_name text,
  status text not null default 'active'
    check (status in ('active', 'disabled', 'deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table user_profiles is
  'Application profile mapped to Supabase Auth identity. Auth identity is not business authorization. RLS policies are deferred.';
comment on column user_profiles.auth_user_id is
  'References Supabase auth.users(id); backend authorization still decides business access.';

create unique index user_profiles_auth_user_id_active_key
  on user_profiles (auth_user_id)
  where deleted_at is null;

create index user_profiles_status_idx
  on user_profiles (status);

create index user_profiles_deleted_at_idx
  on user_profiles (deleted_at);

create trigger user_profiles_set_updated_at
before update on user_profiles
for each row
execute function set_updated_at();

alter table user_profiles enable row level security;

create table workspace_memberships (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid not null references business_workspaces (id) on delete restrict,
  user_profile_id uuid not null references user_profiles (id) on delete restrict,
  status text not null default 'active'
    check (status in ('invited', 'active', 'suspended', 'revoked')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table workspace_memberships is
  'Bridge between user identity and workspace-scoped business access. RLS policies are deferred.';

create unique index workspace_memberships_workspace_user_active_key
  on workspace_memberships (workspace_id, user_profile_id)
  where deleted_at is null;

create index workspace_memberships_workspace_id_idx
  on workspace_memberships (workspace_id);

create index workspace_memberships_user_profile_id_idx
  on workspace_memberships (user_profile_id);

create index workspace_memberships_status_idx
  on workspace_memberships (status);

create index workspace_memberships_deleted_at_idx
  on workspace_memberships (deleted_at);

create trigger workspace_memberships_set_updated_at
before update on workspace_memberships
for each row
execute function set_updated_at();

alter table workspace_memberships enable row level security;

create table roles (
  id uuid primary key default gen_random_uuid(),
  workspace_id uuid references business_workspaces (id) on delete restrict,
  key text not null,
  name text not null,
  description text,
  is_system boolean not null default false,
  status text not null default 'active'
    check (status in ('active', 'inactive')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table roles is
  'Role foundation. NULL workspace_id means system/global role; non-null workspace_id means workspace-specific role. RLS policies are deferred.';

create unique index roles_global_key_active_key
  on roles (key)
  where workspace_id is null
    and deleted_at is null;

create unique index roles_workspace_key_active_key
  on roles (workspace_id, key)
  where workspace_id is not null
    and deleted_at is null;

create index roles_workspace_id_idx
  on roles (workspace_id);

create index roles_key_idx
  on roles (key);

create index roles_status_idx
  on roles (status);

create index roles_deleted_at_idx
  on roles (deleted_at);

create trigger roles_set_updated_at
before update on roles
for each row
execute function set_updated_at();

alter table roles enable row level security;

create table permissions (
  id uuid primary key default gen_random_uuid(),
  key text not null,
  description text,
  category text,
  status text not null default 'active'
    check (status in ('active', 'inactive')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table permissions is
  'Permission vocabulary for backend authorization policy. RLS policies are deferred.';

create unique index permissions_key_active_key
  on permissions (key)
  where deleted_at is null;

create index permissions_category_idx
  on permissions (category);

create index permissions_status_idx
  on permissions (status);

create index permissions_deleted_at_idx
  on permissions (deleted_at);

create trigger permissions_set_updated_at
before update on permissions
for each row
execute function set_updated_at();

alter table permissions enable row level security;

create table role_permissions (
  id uuid primary key default gen_random_uuid(),
  role_id uuid not null references roles (id) on delete restrict,
  permission_id uuid not null references permissions (id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table role_permissions is
  'Maps roles to permission vocabulary; backend policy remains authoritative. RLS policies are deferred.';

create unique index role_permissions_role_permission_active_key
  on role_permissions (role_id, permission_id)
  where deleted_at is null;

create index role_permissions_role_id_idx
  on role_permissions (role_id);

create index role_permissions_permission_id_idx
  on role_permissions (permission_id);

create index role_permissions_deleted_at_idx
  on role_permissions (deleted_at);

create trigger role_permissions_set_updated_at
before update on role_permissions
for each row
execute function set_updated_at();

alter table role_permissions enable row level security;

create table membership_roles (
  id uuid primary key default gen_random_uuid(),
  membership_id uuid not null references workspace_memberships (id) on delete restrict,
  role_id uuid not null references roles (id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  deleted_at timestamptz
);

comment on table membership_roles is
  'Assigns roles to workspace memberships; tenant context is inherited through membership. RLS policies are deferred.';

create unique index membership_roles_membership_role_active_key
  on membership_roles (membership_id, role_id)
  where deleted_at is null;

create index membership_roles_membership_id_idx
  on membership_roles (membership_id);

create index membership_roles_role_id_idx
  on membership_roles (role_id);

create index membership_roles_deleted_at_idx
  on membership_roles (deleted_at);

create trigger membership_roles_set_updated_at
before update on membership_roles
for each row
execute function set_updated_at();

alter table membership_roles enable row level security;
