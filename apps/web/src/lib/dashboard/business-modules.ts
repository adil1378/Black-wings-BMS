export type BusinessModuleShellItem = {
  slug: string;
  name: string;
  area: string;
  description: string;
};

export const BUSINESS_MODULE_SHELL: BusinessModuleShellItem[] = [
  {
    slug: "crm",
    name: "Client Hub",
    area: "Clients",
    description: "Contacts, leads, follow-ups, and client history.",
  },
  {
    slug: "catalog",
    name: "Products / Stock",
    area: "Products",
    description: "Products, prices, categories, and stock.",
  },
  {
    slug: "billing-finance",
    name: "Payments & Bills",
    area: "Payments",
    description: "Payments, expenses, dues, and bills.",
  },
  {
    slug: "documents-knowledge",
    name: "Documents",
    area: "Knowledge",
    description: "Business documents and knowledge base.",
  },
  {
    slug: "ai-assistant",
    name: "AI Business Brain",
    area: "AI",
    description: "Business memory, questions, tasks, and next actions.",
  },
  {
    slug: "ai-studio",
    name: "AI Studio",
    area: "Creation",
    description: "Campaign, content, and prompt workspace.",
  },
  {
    slug: "automation",
    name: "Automation",
    area: "Workflows",
    description: "Rules, triggers, and workflows.",
  },
  {
    slug: "analytics",
    name: "Reports",
    area: "Reports",
    description: "Simple payment, stock, customer, document, and business health reports.",
  },
  {
    slug: "team",
    name: "Staff",
    area: "Staff",
    description: "Team members and permissions.",
  },
  {
    slug: "settings",
    name: "Settings",
    area: "Workspace",
    description: "Workspace preferences.",
  },
];

const MODULE_SLUG_ALIASES: Record<string, string> = {
  "ai-brain": "ai-assistant",
  billing: "billing-finance",
  documents: "documents-knowledge",
  staff: "team",
};

const MODULE_PUBLIC_PATHS: Record<string, string> = {
  "ai-assistant": "/modules/ai-brain",
  "billing-finance": "/modules/billing",
  "documents-knowledge": "/modules/documents",
  team: "/modules/team",
};

export function getBusinessModuleBySlug(
  slug: string,
): BusinessModuleShellItem | undefined {
  const canonicalSlug = MODULE_SLUG_ALIASES[slug] ?? slug;
  return BUSINESS_MODULE_SHELL.find((module) => module.slug === canonicalSlug);
}

export function getBusinessModulePath(module: BusinessModuleShellItem): string {
  return MODULE_PUBLIC_PATHS[module.slug] ?? `/modules/${module.slug}`;
}
