-- Black Wings workspace business setup fields.
-- Adds safe nullable profile fields used by the onboarding/business details page.
-- No seed data, auth changes, or permission model changes are included here.

alter table public.business_workspaces
  add column if not exists business_type text,
  add column if not exists industry text,
  add column if not exists team_size text,
  add column if not exists location text;

comment on column public.business_workspaces.business_type is
  'Optional business setup type captured from the workspace onboarding form.';

comment on column public.business_workspaces.industry is
  'Optional business setup industry captured from the workspace onboarding form.';

comment on column public.business_workspaces.team_size is
  'Optional business setup team size captured from the workspace onboarding form.';

comment on column public.business_workspaces.location is
  'Optional business setup location captured from the workspace onboarding form.';
