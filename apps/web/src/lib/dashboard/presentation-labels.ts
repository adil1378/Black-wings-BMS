import type { WorkspaceSetupSummary } from "@/lib/api/types";

export type DashboardPresentationModule = {
  description: string;
  label: string;
};

export type LocalBusinessPresentationKey =
  | "ask-ai"
  | "customers"
  | "products-stock"
  | "documents"
  | "business-documents"
  | "money-payments"
  | "reports"
  | "reminders"
  | "staff"
  | "business-setup";

export type DashboardPresentationLink = DashboardPresentationModule & {
  href: string;
  key: LocalBusinessPresentationKey;
};

const LOCAL_BUSINESS_LABELS: Record<
  LocalBusinessPresentationKey,
  DashboardPresentationModule
> = {
  "ask-ai": {
    label: "Ask AI",
    description: "Ask questions about your business.",
  },
  customers: {
    label: "Customers",
    description: "Manage customers and follow-ups.",
  },
  "products-stock": {
    label: "Products / Stock",
    description: "Track products, stock, and prices.",
  },
  documents: {
    label: "Documents",
    description: "Upload and organize business documents.",
  },
  "business-documents": {
    label: "Business Documents",
    description: "Upload and organize business documents.",
  },
  "money-payments": {
    label: "Payments & Bills",
    description: "Track payments, expenses, dues, and bills.",
  },
  reports: {
    label: "Reports",
    description: "View simple business reports.",
  },
  reminders: {
    label: "Reminders",
    description: "Set reminders and repeat tasks.",
  },
  staff: {
    label: "Staff",
    description: "Manage staff access.",
  },
  "business-setup": {
    label: "Business Setup",
    description: "Update your business details.",
  },
};

const LEGACY_LABEL_KEYS: Record<string, LocalBusinessPresentationKey> = {
  "AI Business Brain": "ask-ai",
  "Open AI Brain": "ask-ai",
  "Client Hub": "customers",
  CRM: "customers",
  "Product & Inventory": "products-stock",
  "Products / Stock": "products-stock",
  Catalog: "products-stock",
  "Documents / Knowledge Base": "documents",
  Documents: "documents",
  "Business Documents": "business-documents",
  "Finance Control": "money-payments",
  "Business Analytics": "reports",
  Automation: "reminders",
  "Team Workspace": "staff",
  Team: "staff",
  "Business setup": "business-setup",
  "Business Profile": "business-setup",
};

const SIMPLE_QUICK_ACTION_LABELS: Record<string, string> = {
  "Open AI Brain": "Ask AI",
  "Add product": "Add Product",
  "Add client": "Add customer",
  "Upload document": "Upload document",
};

export const DASHBOARD_WORKING_MODULES: DashboardPresentationLink[] = [
  {
    key: "ask-ai",
    href: "/modules/ai-brain",
    ...LOCAL_BUSINESS_LABELS["ask-ai"],
  },
  {
    key: "customers",
    href: "/modules/crm",
    ...LOCAL_BUSINESS_LABELS.customers,
  },
  {
    key: "products-stock",
    href: "/modules/catalog",
    ...LOCAL_BUSINESS_LABELS["products-stock"],
  },
  {
    key: "documents",
    href: "/modules/documents",
    ...LOCAL_BUSINESS_LABELS.documents,
  },
  {
    key: "reports",
    href: "/modules/analytics",
    ...LOCAL_BUSINESS_LABELS.reports,
  },
  {
    key: "staff",
    href: "/modules/team",
    ...LOCAL_BUSINESS_LABELS.staff,
  },
];

export const DASHBOARD_FUTURE_MODULES: LocalBusinessPresentationKey[] = [
  "money-payments",
  "reminders",
];

export const APP_NAV_PRESENTATION: Array<
  [LocalBusinessPresentationKey | "dashboard" | "ai-studio" | "profile" | "workspace" | "settings", string]
> = [
  ["dashboard", "/"],
  ["ask-ai", "/modules/ai-brain"],
  ["ai-studio", "/modules/ai-studio"],
  ["customers", "/modules/crm"],
  ["products-stock", "/modules/catalog"],
  ["money-payments", "/modules/billing"],
  ["documents", "/modules/documents"],
  ["reminders", "/modules/automation"],
  ["reports", "/modules/analytics"],
  ["business-setup", "/business-profile"],
  ["profile", "/profile"],
  ["workspace", "/workspace"],
  ["staff", "/modules/team"],
  ["settings", "/settings"],
];

export const SETUP_NAV_PRESENTATION: Array<
  [LocalBusinessPresentationKey, string]
> = [
  ["business-setup", "/business-profile"],
  ["business-documents", "/business-documents"],
];

export function getLocalBusinessPresentation(
  labelOrKey: string,
): DashboardPresentationModule {
  if (labelOrKey in LOCAL_BUSINESS_LABELS) {
    return LOCAL_BUSINESS_LABELS[labelOrKey as LocalBusinessPresentationKey];
  }

  const key = LEGACY_LABEL_KEYS[labelOrKey];

  if (key) {
    return LOCAL_BUSINESS_LABELS[key];
  }

  return (
    {
      label: labelOrKey,
      description: "",
    }
  );
}

export function getDashboardModulePresentation(
  module: DashboardPresentationModule,
  _businessSetup?: WorkspaceSetupSummary | null,
): DashboardPresentationModule {
  const presentation = getLocalBusinessPresentation(module.label);

  return presentation.description ? presentation : module;
}

export function getDashboardQuickActionLabel(
  label: string,
  _businessSetup?: WorkspaceSetupSummary | null,
): string {
  return SIMPLE_QUICK_ACTION_LABELS[label] ?? label;
}
