export type CrmFoundationArea = {
  title: string;
  status: string;
  description: string;
};

export const CRM_FOUNDATION_AREAS: CrmFoundationArea[] = [
  {
    title: "Contacts",
    status: "empty shell",
    description:
      "People and account relationships will appear here as Client Hub records are added.",
  },
  {
    title: "Leads",
    status: "empty shell",
    description:
      "Prospect intake, qualification, and follow-up states are reserved for Client Hub.",
  },
  {
    title: "Activity",
    status: "planned",
    description:
      "Calls, notes, tasks, and timeline events will appear as Client Hub activity grows.",
  },
  {
    title: "Data readiness",
    status: "approval needed",
    description:
      "Persistent Client Hub records will stay workspace-scoped when record management is connected.",
  },
];
