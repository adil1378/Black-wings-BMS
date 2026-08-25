import type {
  StaffPermissionKey,
  StaffPermissionMap,
} from "@/lib/api/types";
import type { LocalBusinessPresentationKey } from "@/lib/dashboard/presentation-labels";

export const STAFF_PERMISSION_AREAS: Array<{
  key: StaffPermissionKey;
  label: string;
  description: string;
}> = [
  {
    key: "customers",
    label: "Customers",
    description: "Customer records and follow-ups.",
  },
  {
    key: "products_stock",
    label: "Products / Stock",
    description: "Products, prices, categories, and stock.",
  },
  {
    key: "payments_bills",
    label: "Payments & Bills",
    description: "Payments, expenses, dues, and bills.",
  },
  {
    key: "documents",
    label: "Documents",
    description: "Uploaded business documents.",
  },
  {
    key: "reports",
    label: "Reports",
    description: "Business reports and summaries.",
  },
  {
    key: "ask_ai",
    label: "Ask AI",
    description: "Business questions and answers.",
  },
  {
    key: "ai_studio",
    label: "AI Studio",
    description: "Content and media creation.",
  },
  {
    key: "staff_management",
    label: "Staff",
    description: "Team access and permissions.",
  },
  {
    key: "settings",
    label: "Settings",
    description: "Workspace and business settings.",
  },
];

export function createEmptyPermissionMap(): StaffPermissionMap {
  return STAFF_PERMISSION_AREAS.reduce((permissions, area) => {
    permissions[area.key] = { view: false, manage: false };
    return permissions;
  }, {} as StaffPermissionMap);
}

export function createFullPermissionMap(): StaffPermissionMap {
  return STAFF_PERMISSION_AREAS.reduce((permissions, area) => {
    permissions[area.key] = { view: true, manage: true };
    return permissions;
  }, {} as StaffPermissionMap);
}

export function hasStaffPermission(
  permissions: StaffPermissionMap | null | undefined,
  key: StaffPermissionKey,
  action: "view" | "manage",
): boolean {
  if (!permissions) {
    return true;
  }
  const area = permissions[key];
  if (!area) {
    return false;
  }
  if (action === "view" && area.manage) {
    return true;
  }
  return Boolean(area[action]);
}

export function canView(
  permissions: StaffPermissionMap | null | undefined,
  key: StaffPermissionKey,
): boolean {
  return hasStaffPermission(permissions, key, "view");
}

export function canManage(
  permissions: StaffPermissionMap | null | undefined,
  key: StaffPermissionKey,
): boolean {
  return hasStaffPermission(permissions, key, "manage");
}

type PresentationPermissionLookupKey =
  | LocalBusinessPresentationKey
  | "ai-studio"
  | "dashboard"
  | "profile"
  | "workspace"
  | "settings";

export const PRESENTATION_PERMISSION_KEYS: Partial<
  Record<PresentationPermissionLookupKey, StaffPermissionKey>
> = {
  "ask-ai": "ask_ai",
  "ai-studio": "ai_studio",
  customers: "customers",
  "products-stock": "products_stock",
  "money-payments": "payments_bills",
  documents: "documents",
  reports: "reports",
  staff: "staff_management",
  settings: "settings",
  "business-setup": "settings",
};

export function canViewPresentationKey(
  permissions: StaffPermissionMap | null | undefined,
  key: PresentationPermissionLookupKey,
): boolean {
  const permissionKey = PRESENTATION_PERMISSION_KEYS[key];
  return permissionKey ? canView(permissions, permissionKey) : true;
}
