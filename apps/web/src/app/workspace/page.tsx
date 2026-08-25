import { WorkspaceProductPage } from "@/components/workspace-product-page";

export default function WorkspacePage() {
  return (
    <WorkspaceProductPage
      eyebrow="Workspace"
      showBusinessProfile
      title="Your verified business command space."
      subtitle="Workspace status, module readiness, and operating surfaces stay aligned with backend-verified membership."
      cards={[
        {
          title: "Workspace scope",
          body: "Every module is designed to operate under the current backend-resolved workspace.",
        },
        {
          title: "Module readiness",
          body: "CRM and Catalog are connected; Finance, Documents, Automation, Analytics, and AI remain planned surfaces.",
        },
        {
          title: "Selection",
          body: "Workspace selection remains a hint. The backend verifies membership before accepting it.",
        },
      ]}
    />
  );
}
