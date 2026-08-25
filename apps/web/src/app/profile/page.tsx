import { WorkspaceProductPage } from "@/components/workspace-product-page";

export default function ProfilePage() {
  return (
    <WorkspaceProductPage
      eyebrow="Profile"
      title="Your Black Wings access profile."
      subtitle="View profile readiness and workspace status without exposing internal identifiers."
      cards={[
        {
          title: "Profile summary",
          body: "Your active profile is resolved through the authenticated backend context.",
        },
        {
          title: "Workspace access",
          body: "Workspace membership is checked server-side before module data is available.",
        },
        {
          title: "Profile editing",
          body: "Editable profile details are planned for a future approved write surface.",
        },
      ]}
    />
  );
}
