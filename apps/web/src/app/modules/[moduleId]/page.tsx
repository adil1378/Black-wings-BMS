import { notFound } from "next/navigation";

import {
  BUSINESS_MODULE_SHELL,
  getBusinessModuleBySlug,
} from "@/lib/dashboard/business-modules";

import { ModuleDetailClient } from "./module-detail-client";

export function generateStaticParams() {
  return [
    ...BUSINESS_MODULE_SHELL.map((module) => ({
      moduleId: module.slug,
    })),
    { moduleId: "ai-brain" },
    { moduleId: "billing" },
    { moduleId: "documents" },
  ];
}

export default function ModuleDetailPage({
  params,
}: {
  params: { moduleId: string };
}) {
  const targetModule = getBusinessModuleBySlug(params.moduleId);

  if (!targetModule) {
    notFound();
  }

  return <ModuleDetailClient module={targetModule} />;
}
