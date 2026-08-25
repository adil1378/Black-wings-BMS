"use client";

import Link from "next/link";
import { FormEvent, useEffect, useMemo, useState } from "react";

import { StatusBadge } from "@/components/black-wings-design";
import {
  confirmAiBrainAction,
  getBusinessDocuments,
  getCatalogProducts,
  getMoneySummary,
  getSettingsPreferences,
  listClientHubClients,
  listMoneyTransactions,
  sendAiBrainChat,
} from "@/lib/api/context";
import type {
  AiBrainActionPreview,
  AiBrainChatResponse,
  BusinessDocumentSummary,
  CatalogProductSummary,
  ClientHubClient,
  MoneySummaryResponse,
  MoneyTransactionSummary,
  StaffPermissionMap,
  WorkspaceSetupSummary,
} from "@/lib/api/types";
import { canManage, canView, hasStaffPermission } from "@/lib/permissions";

type ResourceStatus = "idle" | "loading" | "loaded" | "error" | "denied";

type ResourceState<T> = {
  status: ResourceStatus;
  data: T;
};

type DashboardAiSource = {
  document_id: string;
  title: string;
  file_name: string;
  chunk_index: number;
};

type DashboardChatMessage = {
  id: string;
  sender: "user" | "ai";
  text: string;
  actionPreview?: AiBrainActionPreview | null;
  sources?: DashboardAiSource[];
};

const emptySummary: MoneySummaryResponse = {
  workspace: { id: "" },
  today_collection: "0",
  today_expenses: "0",
  pending_from_customers: "0",
  supplier_dues: "0",
  month_collection: "0",
};

function initialResourceState<T>(data: T): ResourceState<T> {
  return { status: "idle", data };
}

function numberFromApi(value: string | null | undefined): number {
  const parsed = Number(value ?? "0");
  return Number.isFinite(parsed) ? parsed : 0;
}

function formatMoney(value: string | number, currency: string): string {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(numberFromApi(String(value)));
}

function formatApiDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function isLowStock(product: CatalogProductSummary): boolean {
  return (
    numberFromApi(product.stock_quantity) <=
    numberFromApi(product.low_stock_threshold)
  );
}

function stockStatus(product: CatalogProductSummary): "Out of Stock" | "Low Stock" {
  return numberFromApi(product.stock_quantity) <= 0
    ? "Out of Stock"
    : "Low Stock";
}

function buildChartPath(values: number[], maximum: number): string {
  if (!values.length) {
    return "";
  }
  const width = 560;
  const step = values.length > 1 ? width / (values.length - 1) : width;
  return values
    .map((value, index) => {
      const x = 20 + index * step;
      const y = 180 - (value / maximum) * 140;
      return `${index === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`;
    })
    .join(" ");
}

export function MainDashboard({
  accessToken,
  businessSetup,
  permissions,
  workspaceId,
  workspaceReady,
}: {
  accessToken: string;
  businessSetup?: WorkspaceSetupSummary | null;
  permissions?: StaffPermissionMap | null;
  workspaceId: string;
  workspaceReady: boolean;
}) {
  const businessName = businessSetup?.name?.trim() || "Your workspace";
  const canViewPayments = canView(permissions, "payments_bills");
  const canViewProducts = canView(permissions, "products_stock");
  const canViewCustomers = canView(permissions, "customers");
  const canViewDocuments = canView(permissions, "documents");
  const canUseAskAi = canView(permissions, "ask_ai");
  const canOpenAiStudio = canView(permissions, "ai_studio");

  const [moneySummary, setMoneySummary] = useState<ResourceState<MoneySummaryResponse>>(
    initialResourceState(emptySummary),
  );
  const [transactions, setTransactions] = useState<
    ResourceState<MoneyTransactionSummary[]>
  >(initialResourceState([]));
  const [products, setProducts] = useState<ResourceState<CatalogProductSummary[]>>(
    initialResourceState([]),
  );
  const [customers, setCustomers] = useState<ResourceState<ClientHubClient[]>>(
    initialResourceState([]),
  );
  const [documents, setDocuments] = useState<
    ResourceState<BusinessDocumentSummary[]>
  >(initialResourceState([]));
  const [currency, setCurrency] = useState("INR");

  const [aiQuery, setAiQuery] = useState("");
  const [aiChatLog, setAiChatLog] = useState<DashboardChatMessage[]>([]);
  const [aiLoading, setAiLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [confirmingPlanId, setConfirmingPlanId] = useState<string | null>(null);
  const [resolvedPlans, setResolvedPlans] = useState<Record<string, string>>({});

  const suggestedPrompts = [
    "What is today's net delta?",
    "Show low stock products",
    "List pending supplier bills",
  ];

  useEffect(() => {
    let mounted = true;

    if (!workspaceReady || !accessToken || !workspaceId) {
      setMoneySummary({ status: "error", data: emptySummary });
      setTransactions({ status: "error", data: [] });
      setProducts({ status: "error", data: [] });
      setCustomers({ status: "error", data: [] });
      setDocuments({ status: "error", data: [] });
      return () => {
        mounted = false;
      };
    }

    if (canViewPayments) {
      setMoneySummary({ status: "loading", data: emptySummary });
      setTransactions({ status: "loading", data: [] });
      const today = new Date();
      const start = new Date(today);
      start.setDate(today.getDate() - 6);

      void getMoneySummary({ token: accessToken, workspaceId }).then((result) => {
        if (!mounted) return;
        setMoneySummary(
          result.ok
            ? { status: "loaded", data: result.data }
            : { status: "error", data: emptySummary },
        );
      });
      void listMoneyTransactions({
        token: accessToken,
        workspaceId,
        dateFrom: formatApiDate(start),
        dateTo: formatApiDate(today),
      }).then((result) => {
        if (!mounted) return;
        setTransactions(
          result.ok
            ? { status: "loaded", data: result.data.transactions }
            : { status: "error", data: [] },
        );
      });
    } else {
      setMoneySummary({ status: "denied", data: emptySummary });
      setTransactions({ status: "denied", data: [] });
    }

    if (canViewProducts) {
      setProducts({ status: "loading", data: [] });
      void getCatalogProducts({ token: accessToken, workspaceId }).then((result) => {
        if (!mounted) return;
        setProducts(
          result.ok
            ? { status: "loaded", data: result.data.products }
            : { status: "error", data: [] },
        );
      });
    } else {
      setProducts({ status: "denied", data: [] });
    }

    if (canViewCustomers) {
      setCustomers({ status: "loading", data: [] });
      void listClientHubClients({ token: accessToken, workspaceId }).then((result) => {
        if (!mounted) return;
        setCustomers(
          result.ok
            ? { status: "loaded", data: result.data.clients }
            : { status: "error", data: [] },
        );
      });
    } else {
      setCustomers({ status: "denied", data: [] });
    }

    if (canViewDocuments) {
      setDocuments({ status: "loading", data: [] });
      void getBusinessDocuments({ token: accessToken, workspaceId }).then((result) => {
        if (!mounted) return;
        setDocuments(
          result.ok
            ? { status: "loaded", data: result.data.documents }
            : { status: "error", data: [] },
        );
      });
    } else {
      setDocuments({ status: "denied", data: [] });
    }

    void getSettingsPreferences({ token: accessToken, workspaceId }).then((result) => {
      if (mounted && result.ok && result.data.workspace.currency) {
        setCurrency(result.data.workspace.currency.toUpperCase());
      }
    });

    return () => {
      mounted = false;
    };
  }, [
    accessToken,
    canViewCustomers,
    canViewDocuments,
    canViewPayments,
    canViewProducts,
    workspaceId,
    workspaceReady,
  ]);

  const lowStockProducts = useMemo(
    () => products.data.filter(isLowStock),
    [products.data],
  );

  const mixedCurrencies = useMemo(() => {
    const transactionCurrencies = new Set(
      transactions.data.map((transaction) => transaction.currency.toUpperCase()),
    );
    return transactionCurrencies.size > 1;
  }, [transactions.data]);

  const chart = useMemo(() => {
    const today = new Date();
    const dates = Array.from({ length: 7 }, (_, index) => {
      const date = new Date(today);
      date.setDate(today.getDate() - (6 - index));
      return formatApiDate(date);
    });
    const paid = dates.map((date) =>
      transactions.data
        .filter(
          (transaction) =>
            transaction.transaction_date === date &&
            transaction.type === "income" &&
            transaction.status === "paid" &&
            transaction.currency.toUpperCase() === currency,
        )
        .reduce((total, transaction) => total + numberFromApi(transaction.amount), 0),
    );
    const pending = dates.map((date) =>
      transactions.data
        .filter(
          (transaction) =>
            transaction.transaction_date === date &&
            transaction.type === "receivable" &&
            transaction.status === "pending" &&
            transaction.currency.toUpperCase() === currency,
        )
        .reduce((total, transaction) => total + numberFromApi(transaction.amount), 0),
    );
    const maximum = Math.max(...paid, ...pending, 1);
    return {
      hasData: paid.some(Boolean) || pending.some(Boolean),
      hasPending: pending.some(Boolean),
      paidPath: buildChartPath(paid, maximum),
      pendingPath: buildChartPath(pending, maximum),
    };
  }, [currency, transactions.data]);

  const hasLoading = [
    moneySummary.status,
    transactions.status,
    products.status,
    customers.status,
    documents.status,
  ].includes("loading");
  const hasError = [
    moneySummary.status,
    transactions.status,
    products.status,
    customers.status,
    documents.status,
  ].includes("error");

  const moneyDetail = mixedCurrencies
    ? "Mixed currencies are not converted"
    : "No currency conversion applied";
  const kpis = [
    {
      key: "today_payment",
      label: "Today's Payment",
      value: formatMoney(moneySummary.data.today_collection, currency),
      detail: moneyDetail,
      status: moneySummary.status,
      tone: "good" as const,
    },
    {
      key: "today_expense",
      label: "Today's Expense",
      value: formatMoney(moneySummary.data.today_expenses, currency),
      detail: moneyDetail,
      status: moneySummary.status,
      tone: "neutral" as const,
    },
    {
      key: "customer_due",
      label: "Customer Due",
      value: formatMoney(moneySummary.data.pending_from_customers, currency),
      detail: "Pending receivables",
      status: moneySummary.status,
      tone: "warn" as const,
    },
    {
      key: "supplier_bill",
      label: "Supplier Bill",
      value: formatMoney(moneySummary.data.supplier_dues, currency),
      detail: "Pending payables",
      status: moneySummary.status,
      tone: "neutral" as const,
    },
    {
      key: "low_stock",
      label: "Low Stock Alert",
      value: `${lowStockProducts.length} Items`,
      detail: lowStockProducts.length ? "Requires attention" : "All stock stable",
      status: products.status,
      tone: lowStockProducts.length ? ("warn" as const) : ("good" as const),
    },
    {
      key: "month_payment",
      label: "This Month Payment",
      value: formatMoney(moneySummary.data.month_collection, currency),
      detail: moneyDetail,
      status: moneySummary.status,
      tone: "good" as const,
    },
  ];

  async function handleAiQuery(query: string) {
    const cleanedQuery = query.trim();
    if (!cleanedQuery || aiLoading || !canUseAskAi) return;

    setAiChatLog((current) => [
      ...current,
      { id: `user-${Date.now()}`, sender: "user", text: cleanedQuery },
    ]);
    setAiQuery("");
    setAiLoading(true);
    try {
      const result = await sendAiBrainChat({
        token: accessToken,
        workspaceId,
        payload: {
          message: cleanedQuery,
          conversation_id: conversationId,
        },
      });
      if (!result.ok) {
        setAiChatLog((current) => [
          ...current,
          {
            id: `ai-error-${Date.now()}`,
            sender: "ai",
            text: "Ask AI could not answer right now. Please try again.",
          },
        ]);
        return;
      }
      const response = result.data as AiBrainChatResponse & {
        sources?: DashboardAiSource[];
      };
      setConversationId(response.conversation_id);
      setAiChatLog((current) => [
        ...current,
        {
          id: `ai-${Date.now()}`,
          sender: "ai",
          text: response.message,
          actionPreview: response.action_preview,
          sources: response.sources,
        },
      ]);
    } catch {
      setAiChatLog((current) => [
        ...current,
        {
          id: `ai-error-${Date.now()}`,
          sender: "ai",
          text: "Ask AI could not answer right now. Please try again.",
        },
      ]);
    } finally {
      setAiLoading(false);
    }
  }

  async function handleConfirmAction(preview: AiBrainActionPreview) {
    if (
      confirmingPlanId ||
      resolvedPlans[preview.id] ||
      preview.status !== "pending" ||
      preview.missing_details.length > 0 ||
      !hasStaffPermission(permissions, preview.permission_key, preview.permission_action)
    ) {
      return;
    }

    setConfirmingPlanId(preview.id);
    try {
      const result = await confirmAiBrainAction({
        token: accessToken,
        workspaceId,
        actionPlanId: preview.id,
      });
      const message = result.ok
        ? result.data.message
        : "Could not confirm this action. Please try again.";
      setAiChatLog((current) => [
        ...current,
        { id: `ai-confirm-${Date.now()}`, sender: "ai", text: message },
      ]);
      if (result.ok) {
        setResolvedPlans((current) => ({
          ...current,
          [preview.id]: result.data.status,
        }));
      }
    } catch {
      setAiChatLog((current) => [
        ...current,
        {
          id: `ai-confirm-error-${Date.now()}`,
          sender: "ai",
          text: "Could not confirm this action. Please try again.",
        },
      ]);
    } finally {
      setConfirmingPlanId(null);
    }
  }

  const sectionMessage = (status: ResourceStatus, emptyMessage: string) => {
    if (status === "denied") {
      return "You do not have access to this area. Ask the business owner to update your access.";
    }
    if (status === "error") {
      return "This information could not be loaded. Please try again.";
    }
    return emptyMessage;
  };

  const quickActions = [
    {
      label: "Add Product",
      href: "/modules/catalog",
      allowed: canManage(permissions, "products_stock"),
      blockedLabel: "View only",
    },
    {
      label: "Add Customer",
      href: "/modules/crm",
      allowed: canManage(permissions, "customers"),
      blockedLabel: "View only",
    },
    {
      label: "Record Payment",
      href: "/modules/billing",
      allowed: canManage(permissions, "payments_bills"),
      blockedLabel: "View only",
    },
    {
      label: "Upload Document",
      href: "/modules/documents",
      allowed: canManage(permissions, "documents"),
      blockedLabel: "View only",
    },
    {
      label: "Ask AI",
      href: "/modules/ai-brain",
      allowed: canUseAskAi,
      blockedLabel: "No access",
    },
    {
      label: "Open AI Studio",
      href: "/modules/ai-studio",
      allowed: canOpenAiStudio,
      blockedLabel: "No access",
    },
  ];

  return (
    <div className="relative min-h-screen pb-16">
      <style jsx>{`
        .dashboard-glass-card {
          background: rgba(13, 17, 24, 0.45);
          backdrop-filter: blur(16px);
          -webkit-backdrop-filter: blur(16px);
          border: 1px solid rgba(255, 255, 255, 0.08);
          border-radius: 24px;
          box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4), 0 0 40px rgba(59, 130, 246, 0.04);
          transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
        }
        .dashboard-glass-card:hover {
          border-color: rgba(59, 130, 246, 0.2);
          box-shadow: 0 24px 48px rgba(0, 0, 0, 0.5), 0 0 50px rgba(59, 130, 246, 0.08);
        }
        .text-metallic-gradient {
          background: linear-gradient(135deg, #ffffff 30%, #93c5fd 70%, #3b82f6 100%);
          -webkit-background-clip: text;
          -webkit-text-fill-color: transparent;
        }
        .radar-svg {
          animation: radar-rotate 24s linear infinite;
        }
        @keyframes radar-rotate {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @media (prefers-reduced-motion: reduce) {
          .radar-svg { animation: none; }
        }
      `}</style>

      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8 space-y-8">
        {hasError && (
          <div className="rounded-3xl border border-amber-500/25 bg-amber-500/5 px-5 py-4 text-sm text-amber-100">
            Some dashboard information could not be loaded. Other available sections are still shown below.
          </div>
        )}

        <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div>
            <h1 className="text-4xl font-extrabold tracking-tight text-metallic-gradient sm:text-5xl">
              {businessName}
            </h1>
            <p className="mt-2 text-sm text-zinc-400 max-w-xl">
              {hasLoading
                ? "Loading your latest business information..."
                : "Your workspace systems are active. Monitor business activity, Ask AI, and open daily tools from one place."}
            </p>
          </div>

          <div className="flex flex-wrap gap-2 text-xs">
            <Link
              href="/?public=true"
              className="rounded-xl border border-white/10 bg-white/[0.04] px-4 py-2.5 font-semibold text-zinc-300 transition hover:-translate-y-0.5 hover:border-blue-500/60 hover:bg-white/[0.08] flex items-center"
            >
              Back to Home Page
            </Link>
            <div className="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-2.5 text-zinc-400">
              <span className="font-semibold text-zinc-200">Date:</span>{" "}
              {new Date().toLocaleDateString("en-US", {
                weekday: "short",
                month: "short",
                day: "numeric",
              })}
            </div>
            <div className="rounded-xl border border-white/5 bg-white/[0.02] px-4 py-2.5 text-zinc-400">
              <span className="font-semibold text-zinc-200">Status:</span>{" "}
              {hasLoading ? "Syncing..." : workspaceReady ? "Online" : "Unavailable"}
            </div>
          </div>
        </div>

        <div className="grid gap-6 lg:grid-cols-12">
          <div className="lg:col-span-7 grid gap-4 sm:grid-cols-2 md:grid-cols-3">
            {kpis.map((kpi) => (
              <div
                key={kpi.key}
                className="dashboard-glass-card p-5 relative overflow-hidden flex flex-col justify-between min-h-[140px]"
              >
                {kpi.status === "loading" || kpi.status === "idle" ? (
                  <div className="space-y-3 w-full animate-pulse">
                    <div className="h-3 w-24 bg-white/5 rounded" />
                    <div className="h-8 w-28 bg-white/10 rounded" />
                    <div className="h-3.5 w-32 bg-white/5 rounded" />
                  </div>
                ) : (
                  <>
                    <div>
                      <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500 block">
                        {kpi.label}
                      </span>
                      <h3 className="text-2xl font-extrabold text-white mt-2 tracking-tight">
                        {kpi.status === "loaded" ? kpi.value : "—"}
                      </h3>
                    </div>
                    <div className="mt-3">
                      <StatusBadge
                        tone={kpi.status === "loaded" ? kpi.tone : "neutral"}
                      >
                        {kpi.status === "denied"
                          ? "Access restricted"
                          : kpi.status === "error"
                            ? "Could not load"
                            : kpi.detail}
                      </StatusBadge>
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>

          <div className="lg:col-span-5 dashboard-glass-card p-6 flex flex-col justify-between min-h-[380px]">
            <div>
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <div className="flex items-center gap-2.5">
                  <svg className="w-5 h-5 text-blue-400 radar-svg" viewBox="-120 -120 240 240">
                    <defs>
                      <g id="ai-left-wing">
                        <path d="M -14,18 C -26,16 -34,10 -46,20 C -39,22 -31,24 -24,26 C -17,27 -15,24 -14,18 Z" />
                        <path d="M -20,4 C -34,2 -46,-4 -60,0 C -53,4 -46,8 -38,12 C -29,15 -23,12 -20,4 Z" />
                        <path d="M -24,-10 C -42,-14 -58,-22 -72,-20 C -66,-15 -58,-10 -50,-6 C -39,-2 -30,-4 -24,-10 Z" />
                        <path d="M -26,-22 C -46,-28 -66,-38 -82,-40 C -76,-33 -66,-26 -56,-20 C -44,-14 -32,-16 -26,-22 Z" />
                        <path d="M -26,-32 C -48,-40 -70,-52 -90,-60 C -85,-52 -74,-42 -63,-35 C -50,-28 -34,-28 -26,-32 Z" />
                        <path d="M -25,-42 C -50,-52 -75,-68 -95,-80 C -90,-72 -80,-60 -68,-52 C -54,-44 -36,-39 -25,-42 Z" />
                        <path d="M -20,-50 C -45,-62 -70,-80 -95,-100 C -93,-90 -83,-75 -70,-65 C -55,-55 -35,-48 -20,-50 Z" />
                      </g>
                    </defs>
                    <g fill="currentColor">
                      <use href="#ai-left-wing" />
                      <use href="#ai-left-wing" transform="scale(-1, 1)" />
                    </g>
                  </svg>
                  <h3 className="text-sm font-bold uppercase tracking-wider text-white">
                    Ask AI Command Panel
                  </h3>
                </div>
                <span className="rounded-full bg-blue-500/10 border border-blue-500/20 px-2 py-0.5 text-[9px] font-bold tracking-wide text-blue-400 uppercase">
                  Workspace AI
                </span>
              </div>

              <div className="mt-4 space-y-3 max-h-[220px] overflow-y-auto pr-1 text-xs">
                {!canUseAskAi ? (
                  <p className="text-zinc-500 text-center py-6 leading-relaxed">
                    You do not have access to Ask AI. Ask the business owner to update your access.
                  </p>
                ) : aiChatLog.length === 0 ? (
                  <p className="text-zinc-500 text-center py-6 leading-relaxed">
                    Ask questions about payments, stock, documents, or your business records.
                  </p>
                ) : (
                  aiChatLog.map((chat) => (
                    <div
                      key={chat.id}
                      className={`flex ${chat.sender === "user" ? "justify-end" : "justify-start"}`}
                    >
                      <div
                        className={`rounded-xl px-3 py-2 max-w-[90%] leading-relaxed ${
                          chat.sender === "user"
                            ? "bg-blue-600 text-white"
                            : "bg-white/[0.04] border border-white/5 text-zinc-300"
                        }`}
                      >
                        <p className="whitespace-pre-wrap">{chat.text}</p>
                        {chat.sources && chat.sources.length > 0 && (
                          <p className="mt-2 border-t border-white/5 pt-2 text-[10px] text-zinc-500">
                            Sources: {chat.sources.map((source) => source.title).join(", ")}
                          </p>
                        )}
                        {chat.actionPreview && (
                          <div className="mt-3 rounded-lg border border-blue-500/20 bg-blue-500/[0.06] p-3">
                            <p className="text-[9px] font-bold uppercase tracking-wider text-blue-400">
                              AI Action Preview
                            </p>
                            <p className="mt-2 text-xs text-white">
                              {chat.actionPreview.summary}
                            </p>
                            {chat.actionPreview.confirmation_level === "strong" && (
                              <p className="mt-2 text-[10px] text-amber-300">
                                Please review carefully before confirming.
                              </p>
                            )}
                            {resolvedPlans[chat.actionPreview.id] ? (
                              <p className="mt-3 text-[10px] font-semibold text-blue-300">
                                Status: {resolvedPlans[chat.actionPreview.id].replaceAll("_", " ")}
                              </p>
                            ) : chat.actionPreview.status === "pending" &&
                              chat.actionPreview.missing_details.length === 0 &&
                              hasStaffPermission(
                                permissions,
                                chat.actionPreview.permission_key,
                                chat.actionPreview.permission_action,
                              ) ? (
                              <button
                                type="button"
                                onClick={() => void handleConfirmAction(chat.actionPreview!)}
                                disabled={confirmingPlanId === chat.actionPreview.id}
                                className="mt-3 rounded-lg bg-blue-600 px-3 py-1.5 text-[10px] font-bold text-white transition hover:bg-blue-700 disabled:opacity-50"
                              >
                                {confirmingPlanId === chat.actionPreview.id
                                  ? "Confirming..."
                                  : "Confirm"}
                              </button>
                            ) : null}
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                )}

                {aiLoading && (
                  <div className="flex justify-start">
                    <div className="rounded-xl px-3 py-2 bg-white/[0.04] border border-white/5 text-zinc-400 flex items-center gap-2">
                      {[0, 150, 300].map((delay) => (
                        <span
                          key={delay}
                          className="h-1.5 w-1.5 rounded-full bg-blue-400 animate-bounce"
                          style={{ animationDelay: `${delay}ms` }}
                        />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            <div className="mt-4 pt-4 border-t border-white/5 space-y-3">
              <div className="flex flex-wrap gap-1.5">
                {suggestedPrompts.map((prompt) => (
                  <button
                    key={prompt}
                    type="button"
                    onClick={() => void handleAiQuery(prompt)}
                    disabled={!canUseAskAi || aiLoading}
                    className="rounded-lg bg-white/[0.03] border border-white/5 px-2 py-1 text-[10px] text-zinc-400 hover:bg-white/[0.08] hover:text-white transition disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {prompt}
                  </button>
                ))}
              </div>

              <form
                onSubmit={(event: FormEvent) => {
                  event.preventDefault();
                  void handleAiQuery(aiQuery);
                }}
                className="flex items-center gap-2"
              >
                <input
                  type="text"
                  placeholder={canUseAskAi ? "Type a business question..." : "Ask AI access is restricted"}
                  value={aiQuery}
                  onChange={(event) => setAiQuery(event.target.value)}
                  disabled={!canUseAskAi || aiLoading}
                  className="flex-1 rounded-xl bg-black/60 border border-white/10 px-4 py-2.5 text-xs text-white placeholder-zinc-500 focus:outline-none focus:border-blue-500 transition disabled:opacity-60 disabled:cursor-not-allowed"
                />
                <button
                  type="submit"
                  aria-label="Send Ask AI message"
                  disabled={!canUseAskAi || aiLoading || !aiQuery.trim()}
                  className="rounded-xl bg-white text-black p-2.5 hover:bg-zinc-200 transition disabled:opacity-40 disabled:cursor-not-allowed"
                >
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth="2.5">
                    <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
                  </svg>
                </button>
              </form>
            </div>
          </div>
        </div>

        <div className="dashboard-glass-card p-6">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between border-b border-white/5 pb-4">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-wider text-zinc-500 block">
                Payment Analytics
              </span>
              <h3 className="text-lg font-bold text-white mt-1">Payment Overview & Trends</h3>
            </div>
            {transactions.status === "loaded" && chart.hasData && (
              <div className="flex items-center gap-4 text-xs">
                <span className="flex items-center gap-1.5 text-zinc-400">
                  <span className="h-2 w-2 rounded-full bg-blue-500" /> Paid Revenue ({currency})
                </span>
                {chart.hasPending && (
                  <span className="flex items-center gap-1.5 text-zinc-400">
                    <span className="h-2 w-2 rounded-full bg-zinc-500" /> Pending Receivables ({currency})
                  </span>
                )}
              </div>
            )}
          </div>

          <div className="mt-6 h-[200px] relative w-full flex items-center justify-center">
            {transactions.status === "loading" || transactions.status === "idle" ? (
              <div className="w-full h-full flex items-center justify-center animate-pulse">
                <div className="w-11/12 h-5/6 bg-white/[0.02] border border-white/5 rounded-xl" />
              </div>
            ) : transactions.status !== "loaded" ? (
              <p className="max-w-md text-center text-xs text-zinc-500">
                {sectionMessage(transactions.status, "No payment records found.")}
              </p>
            ) : !chart.hasData ? (
              <div className="text-center space-y-2 animate-fade-in">
                <span className="text-zinc-600 text-xs block font-medium">No payment activity in the last 7 days</span>
                <span className="text-[11px] text-zinc-500 block">The chart will appear when matching records are added.</span>
              </div>
            ) : (
              <svg className="w-full h-full" viewBox="0 0 600 200" preserveAspectRatio="none">
                <defs>
                  <linearGradient id="chartGlow" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.25" />
                    <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.0" />
                  </linearGradient>
                </defs>
                {[40, 90, 140, 180].map((y) => (
                  <line key={y} x1="20" y1={y} x2="580" y2={y} stroke="rgba(255,255,255,0.05)" strokeWidth="1" />
                ))}
                <path d={`${chart.paidPath} L 580 180 L 20 180 Z`} fill="url(#chartGlow)" />
                <path d={chart.paidPath} fill="none" stroke="#3b82f6" strokeWidth="3.5" strokeLinecap="round" strokeLinejoin="round" />
                {chart.hasPending && (
                  <path d={chart.pendingPath} fill="none" stroke="#71717a" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
                )}
              </svg>
            )}
          </div>
        </div>

        <div className="grid gap-6 md:grid-cols-2">
          <div className="dashboard-glass-card p-6 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <h4 className="text-sm font-bold uppercase tracking-wider text-white">Low Stock Monitor</h4>
                <StatusBadge tone={lowStockProducts.length ? "warn" : "good"}>
                  {lowStockProducts.length ? "Requires Order" : "All Stable"}
                </StatusBadge>
              </div>
              <div className="mt-4 divide-y divide-white/5">
                {products.status === "loading" || products.status === "idle" ? (
                  [0, 1].map((item) => (
                    <div key={item} className="py-3 flex items-center justify-between animate-pulse">
                      <div className="h-4 w-36 bg-white/5 rounded" />
                      <div className="h-3 w-16 bg-white/5 rounded" />
                    </div>
                  ))
                ) : products.status !== "loaded" || lowStockProducts.length === 0 ? (
                  <p className="text-xs text-zinc-500 py-6 text-center">
                    {sectionMessage(products.status, "No inventory alerts. All product stocks are stable.")}
                  </p>
                ) : (
                  lowStockProducts.slice(0, 4).map((product) => {
                    const status = stockStatus(product);
                    return (
                      <div key={product.id} className="py-3 flex items-center justify-between text-xs gap-3">
                        <div>
                          <span className="font-semibold text-white block">{product.name}</span>
                          <span className="text-[10px] text-zinc-500">
                            Current stock: {product.stock_quantity ?? "0"} {product.unit} · Alert at {product.low_stock_threshold ?? "0"}
                          </span>
                        </div>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${status === "Out of Stock" ? "bg-red-500/10 text-red-400 border border-red-500/20" : "bg-amber-500/10 text-amber-400 border border-amber-500/20"}`}>
                          {status}
                        </span>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
            {canViewProducts && (
              <div className="mt-6 pt-4 border-t border-white/5">
                <Link href="/modules/catalog" className="text-xs font-bold text-blue-400 hover:text-blue-300 transition flex items-center gap-1">
                  View Catalog Inventory &rarr;
                </Link>
              </div>
            )}
          </div>

          <div className="dashboard-glass-card p-6 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <h4 className="text-sm font-bold uppercase tracking-wider text-white">Recent Customers</h4>
                <StatusBadge tone="neutral">Customer Records</StatusBadge>
              </div>
              <div className="mt-4 divide-y divide-white/5">
                {customers.status === "loading" || customers.status === "idle" ? (
                  [0, 1].map((item) => (
                    <div key={item} className="py-3 flex items-center justify-between animate-pulse">
                      <div className="h-4 w-40 bg-white/5 rounded" />
                      <div className="h-4 w-12 bg-white/5 rounded" />
                    </div>
                  ))
                ) : customers.status !== "loaded" || customers.data.length === 0 ? (
                  <p className="text-xs text-zinc-500 py-6 text-center">
                    {sectionMessage(customers.status, "No customer records found in this workspace.")}
                  </p>
                ) : (
                  customers.data.slice(0, 4).map((customer) => (
                    <div key={customer.id} className="py-3 flex items-center justify-between text-xs gap-3">
                      <div>
                        <span className="font-semibold text-white block">{customer.name}</span>
                        <span className="text-[10px] text-zinc-500">
                          {customer.email || customer.phone || customer.company || "No contact details"}
                        </span>
                      </div>
                      <span className="text-zinc-300 text-right">
                        <span className="font-semibold capitalize block">{customer.status}</span>
                        <span className="text-[9px] text-zinc-500 capitalize">{customer.follow_up_status.replaceAll("_", " ")}</span>
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
            {canViewCustomers && (
              <div className="mt-6 pt-4 border-t border-white/5">
                <Link href="/modules/crm" className="text-xs font-bold text-blue-400 hover:text-blue-300 transition flex items-center gap-1">
                  Open CRM Customer Directory &rarr;
                </Link>
              </div>
            )}
          </div>

          <div className="dashboard-glass-card p-6 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <h4 className="text-sm font-bold uppercase tracking-wider text-white">Recent Documents</h4>
                <StatusBadge tone="neutral">Document Storage</StatusBadge>
              </div>
              <div className="mt-4 divide-y divide-white/5">
                {documents.status === "loading" || documents.status === "idle" ? (
                  [0, 1].map((item) => (
                    <div key={item} className="py-3 flex items-center justify-between animate-pulse">
                      <div className="h-4 w-36 bg-white/5 rounded" />
                      <div className="h-3.5 w-16 bg-white/5 rounded" />
                    </div>
                  ))
                ) : documents.status !== "loaded" || documents.data.length === 0 ? (
                  <p className="text-xs text-zinc-500 py-6 text-center">
                    {sectionMessage(documents.status, "No documents have been uploaded yet.")}
                  </p>
                ) : (
                  documents.data.slice(0, 4).map((document) => {
                    const statusText = document.status.toLowerCase();
                    const failed = statusText.includes("fail") || statusText.includes("error");
                    const ready = statusText === "uploaded" || statusText.includes("process");
                    return (
                      <div key={document.id} className="py-3 flex items-center justify-between text-xs gap-3">
                        <div>
                          <span className="font-semibold text-white block">{document.title || document.file_name}</span>
                          <span className="text-[10px] text-zinc-500">
                            {document.category} · {new Date(document.created_at).toLocaleDateString()}
                          </span>
                        </div>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${failed ? "bg-red-500/10 text-red-400 border border-red-500/20" : ready ? "bg-blue-500/10 text-blue-400 border border-blue-500/20" : "bg-amber-500/10 text-amber-400 border border-amber-500/20"}`}>
                          {document.status}
                        </span>
                      </div>
                    );
                  })
                )}
              </div>
            </div>
            {canViewDocuments && (
              <div className="mt-6 pt-4 border-t border-white/5">
                <Link href="/modules/documents" className="text-xs font-bold text-blue-400 hover:text-blue-300 transition flex items-center gap-1">
                  Open Document Library &rarr;
                </Link>
              </div>
            )}
          </div>

          <div className="dashboard-glass-card p-6 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between border-b border-white/5 pb-4">
                <h4 className="text-sm font-bold uppercase tracking-wider text-white">AI Activity Log</h4>
                <StatusBadge tone="neutral">Activity Feed</StatusBadge>
              </div>
              <div className="mt-4">
                <p className="text-xs text-zinc-500 py-6 text-center leading-relaxed">
                  A structured AI activity feed is not available here yet. Real action previews and confirmations appear in the Ask AI conversation above.
                </p>
              </div>
            </div>
            <div className="mt-6 pt-4 border-t border-white/5">
              <span className="text-[11px] text-zinc-500 block leading-relaxed">
                No AI action history is fabricated on this dashboard.
              </span>
            </div>
          </div>
        </div>

        <div className="dashboard-glass-card p-6">
          <h4 className="text-sm font-bold uppercase tracking-wider text-white border-b border-white/5 pb-4">
            Command Center Actions
          </h4>
          <div className="mt-6 grid gap-3 grid-cols-2 sm:grid-cols-3 lg:grid-cols-6">
            {quickActions.map((action) =>
              action.allowed ? (
                <Link
                  key={action.label}
                  href={action.href}
                  className="rounded-xl border p-4 text-center text-xs font-semibold transition bg-white/[0.03] border-white/10 text-white hover:-translate-y-0.5 hover:border-blue-500/50 hover:bg-white/[0.08]"
                >
                  {action.label}
                </Link>
              ) : (
                <div
                  key={action.label}
                  className="rounded-xl border p-4 text-center text-xs font-semibold bg-white/[0.01] border-white/5 text-zinc-600 cursor-not-allowed"
                >
                  {action.label}
                  <span className="block text-[8px] text-zinc-500 uppercase mt-1">
                    {action.blockedLabel}
                  </span>
                </div>
              ),
            )}
          </div>
        </div>

        <section className="dashboard-glass-card p-6">
          <div className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr] lg:items-start">
            <div>
              <p className="text-xs font-bold uppercase tracking-widest text-blue-400">Roadmap Modules</p>
              <h2 className="mt-3 text-2xl font-bold tracking-tight text-white sm:text-3xl">
                Planned operations stay quiet until they are ready.
              </h2>
              <p className="mt-4 text-xs leading-relaxed text-zinc-400">
                Future tools remain clearly marked and cannot perform business actions before their real workflows exist.
              </p>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <article className="rounded-2xl border border-white/5 bg-white/[0.01] p-5 flex flex-col justify-between min-h-[140px] opacity-60">
                <span className="inline-flex rounded-full border border-white/10 bg-white/[0.02] px-2.5 py-0.5 text-[9px] font-bold text-zinc-500 uppercase max-w-max">
                  Not Active Yet
                </span>
                <div>
                  <h3 className="mt-4 text-sm font-bold text-white tracking-tight">Reminders & Alerts</h3>
                  <p className="mt-2 text-xs leading-relaxed text-zinc-500">Set reminders and business alerts.</p>
                </div>
              </article>
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
