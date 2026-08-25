import { WorkspaceProductPage } from "@/components/workspace-product-page";

export default function TeamPage() {
  return (
    <WorkspaceProductPage
      eyebrow="Team"
      title="Coordinate people inside one workspace."
      subtitle="Team membership, invitations, and role views are planned as safe workspace-scoped surfaces."
      cards={[
        {
          title: "Members",
          body: "Team member views are planned and will respect backend workspace membership.",
        },
        {
          title: "Invitations",
          body: "Invite flows are intentionally unavailable until write permissions are designed.",
        },
        {
          title: "Roles",
          body: "Permission internals remain hidden from the frontend product surface.",
        },
      ]}
    />
  );
}
