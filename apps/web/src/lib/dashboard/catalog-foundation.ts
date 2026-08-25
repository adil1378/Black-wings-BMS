export type CatalogFoundationArea = {
  title: string;
  status: string;
  description: string;
};

export const CATALOG_FOUNDATION_AREAS: CatalogFoundationArea[] = [
  {
    title: "Products",
    status: "empty shell",
    description:
      "Product summaries load for the verified workspace, with management kept inside Product & Inventory.",
  },
  {
    title: "Categories",
    status: "planned",
    description:
      "Read-only category summaries can load for the verified workspace; taxonomy management remains planned.",
  },
  {
    title: "Pricing",
    status: "planned",
    description:
      "Prices, currencies, discounts, and offer rules will appear when pricing tools are connected.",
  },
  {
    title: "Inventory",
    status: "planned",
    description:
      "Stock levels, availability, and fulfillment status will appear when inventory tools are connected.",
  },
  {
    title: "Data readiness",
    status: "approval needed",
    description:
      "Product records remain workspace-scoped and available through the connected Product & Inventory tools.",
  },
];
