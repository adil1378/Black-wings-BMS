"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";

import { AppShell, StatusBadge } from "@/components/black-wings-design";
import {
  getAppAccessState,
  isBusinessProfileComplete,
} from "@/components/workflow/workflow-state";
import {
  archiveStaffMember,
  cancelStaffInvite,
  confirmAiBrainAction,
  createCatalogCategory,
  createCatalogProduct,
  archiveAiAsset,
  createAiAsset,
  createClientHubClient,
  createStaffInvite,
  createStaffMember,
  deleteAiAsset,
  createMoneyTransaction,
  deleteBusinessDocument,
  deleteCatalogCategory,
  deleteCatalogProduct,
  deleteClientHubClient,
  deleteMoneyTransaction,
  duplicateAiAsset,
  getBusinessDocuments,
  getCatalogCategories,
  getCatalogFoundation,
  getCatalogProducts,
  generateAiStudioContent as requestAiStudioContent,
  getCurrentStaffPermissions,
  getMoneySummary,
  listAiAssets,
  listClientHubClients,
  listMoneyTransactions,
  listStaffInvites,
  listStaffMembers,
  getCrmFoundation,
  getCurrentUserContext,
  getCurrentWorkspaceContext,
  getWorkspaceList,
  markMoneyTransactionPaid,
  restoreAiAsset,
  restoreStaffMember,
  resendStaffInvite,
  sendAiBrainChat,
  updateAiAsset,
  updateCatalogCategory,
  updateCatalogProduct,
  updateClientHubClient,
  updateMoneyTransaction,
  updateStaffMember,
} from "@/lib/api/context";
import type {
  AiBrainActionPreview,
  AiBrainChatResponse,
  AiAssetListResponse,
  AiAssetStatus,
  AiAssetSummary,
  AiAssetType,
  AiAssetWritePayload,
  AiStudioGenerateResponse,
  ApiResult,
  BusinessDocumentCategory,
  BusinessDocumentListResponse,
  BusinessDocumentSummary,
  CatalogCategoryListResponse,
  CatalogCategorySummary,
  CatalogCategoryWritePayload,
  CatalogFoundationResponse,
  CatalogProductListResponse,
  CatalogProductSummary,
  CatalogProductWritePayload,
  ClientHubClient,
  ClientHubClientListResponse,
  ClientHubClientStatus,
  ClientHubClientType,
  ClientHubClientWritePayload,
  ClientHubFollowUpStatus,
  CrmFoundationResponse,
  CurrentStaffPermissionsResponse,
  CurrentWorkspaceResponse,
  MeResponse,
  MoneyCounterpartyType,
  MoneyPaymentMethod,
  MoneySummaryResponse,
  MoneyTransactionListResponse,
  MoneyTransactionStatus,
  MoneyTransactionSummary,
  MoneyTransactionType,
  MoneyTransactionWritePayload,
  StaffMemberListResponse,
  StaffMemberRole,
  StaffMemberStatus,
  StaffMemberSummary,
  StaffMemberWritePayload,
  StaffInviteCreateResponse,
  StaffInviteListResponse,
  StaffInviteSummary,
  StaffPermissionKey,
  StaffPermissionMap,
  WorkspaceSetupSummary,
  WorkspaceListResponse,
} from "@/lib/api/types";
import {
  getCurrentAccessToken,
  subscribeToAuthSessionChanges,
} from "@/lib/auth/auth-client";
import type { BusinessModuleShellItem } from "@/lib/dashboard/business-modules";
import { CATALOG_FOUNDATION_AREAS } from "@/lib/dashboard/catalog-foundation";
import {
  mapMeResultToDashboardState,
  mapWorkspaceResultToDashboardState,
  type DashboardContextState,
} from "@/lib/dashboard/context-state";
import { CRM_FOUNDATION_AREAS } from "@/lib/dashboard/crm-foundation";
import {
  clearWorkspacePreference,
  readWorkspacePreference,
} from "@/lib/dashboard/workspace-preference";
import {
  STAFF_PERMISSION_AREAS,
  canManage,
  canView,
  createEmptyPermissionMap,
  createFullPermissionMap,
  hasStaffPermission,
} from "@/lib/permissions";

const initialState: DashboardContextState = { status: "loading" };

const unauthenticatedResult: ApiResult<MeResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const missingWorkspaceResult: ApiResult<CurrentWorkspaceResponse> = {
  ok: false,
  status: 400,
  code: "workspace_missing",
  message: "X-Workspace-Id header is required.",
};

const unauthenticatedCrmResult: ApiResult<CrmFoundationResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedCatalogResult: ApiResult<CatalogFoundationResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedCatalogProductsResult: ApiResult<CatalogProductListResponse> =
  {
    ok: false,
    status: 401,
    code: "unauthenticated",
    message: "Authentication required.",
  };

const unauthenticatedCatalogCategoriesResult: ApiResult<CatalogCategoryListResponse> =
  {
    ok: false,
    status: 401,
    code: "unauthenticated",
    message: "Authentication required.",
  };

const unauthenticatedWorkspaceListResult: ApiResult<WorkspaceListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedClientHubClientsResult: ApiResult<ClientHubClientListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedDocumentsResult: ApiResult<BusinessDocumentListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedMoneyTransactionsResult: ApiResult<MoneyTransactionListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedMoneySummaryResult: ApiResult<MoneySummaryResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedStaffListResult: ApiResult<StaffMemberListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedStaffInviteListResult: ApiResult<StaffInviteListResponse> = {
  ok: false,
  status: 401,
  code: "unauthenticated",
  message: "Authentication required.",
};

const unauthenticatedStaffPermissionsResult: ApiResult<CurrentStaffPermissionsResponse> =
  {
    ok: false,
    status: 401,
    code: "unauthenticated",
    message: "Authentication required.",
  };

const documentCategories: Array<BusinessDocumentCategory | "All"> = [
  "All",
  "Business Documents",
  "Product Lists",
  "Customer Files",
  "Invoices and Bills",
  "Policies and SOPs",
  "FAQs and Support Knowledge",
  "Sales and Marketing Material",
  "Other",
];

type ClientHubFormState = {
  name: string;
  type: ClientHubClientType;
  phone: string;
  email: string;
  company: string;
  status: ClientHubClientStatus;
  follow_up_status: ClientHubFollowUpStatus;
  notes: string;
};

type ProductFormState = {
  name: string;
  slug: string;
  sku: string;
  description: string;
  type: string;
  status: string;
  unit: string;
  price: string;
  currency: string;
  stock_quantity: string;
  low_stock_threshold: string;
  category_ids: string[];
};

type CategoryFormState = {
  name: string;
  slug: string;
  description: string;
  status: string;
};

type BusinessSetupState = WorkspaceSetupSummary | null;
type SetupResolutionState = "loading" | "complete" | "incomplete" | "error";

type MutationState =
  | { status: "idle" }
  | { status: "loading"; message: string }
  | { status: "success"; message: string }
  | { status: "error"; message: string };

type AiBrainMessage = {
  role: "user" | "assistant";
  content: string;
  actionPreview?: AiBrainActionPreview | null;
  actionPreviewState?: "pending" | "confirming" | "confirmed" | "cancelled" | "error";
  actionResultMessage?: string;
};

const emptyClientHubForm: ClientHubFormState = {
  name: "",
  type: "lead",
  phone: "",
  email: "",
  company: "",
  status: "active",
  follow_up_status: "none",
  notes: "",
};

const clientHubTypes: ClientHubClientType[] = [
  "lead",
  "customer",
  "partner",
  "vendor",
  "other",
];

const clientHubStatuses: ClientHubClientStatus[] = [
  "active",
  "new",
  "contacted",
  "qualified",
  "inactive",
];

const clientHubFollowUpStatuses: ClientHubFollowUpStatus[] = [
  "none",
  "needed",
  "scheduled",
  "completed",
  "blocked",
];

function clientToForm(client: ClientHubClient): ClientHubFormState {
  return {
    name: client.name,
    type: client.type,
    phone: client.phone ?? "",
    email: client.email ?? "",
    company: client.company ?? "",
    status: client.status,
    follow_up_status: client.follow_up_status,
    notes: client.notes ?? "",
  };
}

function clientFormToPayload(
  form: ClientHubFormState,
): ClientHubClientWritePayload {
  return {
    name: form.name.trim(),
    type: form.type,
    phone: form.phone.trim() ? form.phone.trim() : null,
    email: form.email.trim() ? form.email.trim() : null,
    company: form.company.trim() ? form.company.trim() : null,
    status: form.status,
    follow_up_status: form.follow_up_status,
    notes: form.notes.trim() ? form.notes.trim() : null,
  };
}

const emptyProductForm: ProductFormState = {
  name: "",
  slug: "",
  sku: "",
  description: "",
  type: "product",
  status: "draft",
  unit: "piece",
  price: "",
  currency: "USD",
  stock_quantity: "",
  low_stock_threshold: "",
  category_ids: [],
};

const productUnitOptions = [
  { label: "Piece", value: "piece" },
  { label: "Kg", value: "kg" },
  { label: "Gram", value: "gram" },
  { label: "Litre", value: "litre" },
  { label: "ML", value: "ml" },
  { label: "Packet", value: "packet" },
  { label: "Box", value: "box" },
  { label: "Dozen", value: "dozen" },
];

const emptyCategoryForm: CategoryFormState = {
  name: "",
  slug: "",
  description: "",
  status: "active",
};

function slugifyProductName(name: string): string {
  return name
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

function normalizeProductUnit(unit: string | null | undefined): string {
  const normalized = (unit ?? "").trim().toLowerCase();
  if (["", "unit", "pc", "pcs", "piece", "pieces", "count"].includes(normalized)) {
    return "piece";
  }
  if (["kg", "kgs", "kilogram", "kilograms"].includes(normalized)) {
    return "kg";
  }
  if (["g", "gm", "gram", "grams"].includes(normalized)) {
    return "gram";
  }
  if (["l", "ltr", "liter", "litre", "liters", "litres"].includes(normalized)) {
    return "litre";
  }
  if (["ml", "milliliter", "millilitre", "milliliters", "millilitres"].includes(normalized)) {
    return "ml";
  }
  if (["pack", "packet", "packets"].includes(normalized)) {
    return "packet";
  }
  if (["box", "boxes"].includes(normalized)) {
    return "box";
  }
  if (["dozen", "dozens"].includes(normalized)) {
    return "dozen";
  }
  return normalized;
}

function productUnitLabel(unit: string | null | undefined): string {
  const normalized = normalizeProductUnit(unit);
  return productUnitOptions.find((option) => option.value === normalized)?.label ?? unit ?? "Piece";
}

function productStatusLabel(status: string): string {
  if (status === "draft") {
    return "Not active";
  }
  return status.charAt(0).toUpperCase() + status.slice(1);
}

function productToForm(product: CatalogProductSummary): ProductFormState {
  return {
    name: product.name,
    slug: product.slug,
    sku: product.sku ?? "",
    description: product.description ?? "",
    type: product.type,
    status: product.status,
    unit: normalizeProductUnit(product.unit),
    price: product.price ?? "",
    currency: product.currency ?? "USD",
    stock_quantity: product.stock_quantity ?? "",
    low_stock_threshold: product.low_stock_threshold ?? "",
    category_ids: product.category_ids,
  };
}

function formToPayload(form: ProductFormState): CatalogProductWritePayload {
  return {
    name: form.name.trim(),
    slug: form.slug.trim(),
    sku: form.sku.trim() ? form.sku.trim() : null,
    description: form.description.trim() ? form.description.trim() : null,
    type: form.type,
    status: form.status,
    unit: normalizeProductUnit(form.unit),
    price: form.price.trim() ? form.price.trim() : null,
    currency: form.currency.trim() || "USD",
    stock_quantity: form.stock_quantity.trim() ? form.stock_quantity.trim() : null,
    low_stock_threshold: form.low_stock_threshold.trim()
      ? form.low_stock_threshold.trim()
      : null,
    category_ids: form.category_ids,
  };
}

function categoryToForm(category: CatalogCategorySummary): CategoryFormState {
  return {
    name: category.name,
    slug: category.slug,
    description: category.description ?? "",
    status: category.status,
  };
}

function categoryFormToPayload(
  form: CategoryFormState,
): CatalogCategoryWritePayload {
  return {
    name: form.name.trim(),
    slug: form.slug.trim(),
    description: form.description.trim() ? form.description.trim() : null,
    status: form.status,
  };
}

function stockBadge(product: CatalogProductSummary): { label: string; tone: "good" | "warn" | "neutral" } {
  const quantity = Number(product.stock_quantity ?? "0");
  const threshold = Number(product.low_stock_threshold ?? "0");
  if (quantity <= 0) {
    return { label: "Out of stock", tone: "warn" };
  }
  if (threshold > 0 && quantity <= threshold) {
    return { label: "Low stock", tone: "warn" };
  }
  return { label: "In stock", tone: "good" };
}

type MoneyFormState = {
  type: MoneyTransactionType;
  status: MoneyTransactionStatus;
  amount: string;
  currency: string;
  payment_method: MoneyPaymentMethod;
  counterparty_name: string;
  counterparty_type: MoneyCounterpartyType | "";
  category: string;
  note: string;
  transaction_date: string;
  due_date: string;
};

type StaffFormState = {
  name: string;
  email: string;
  phone: string;
  role: StaffMemberRole;
  status: StaffMemberStatus;
  permissions: StaffPermissionMap;
};

type StaffInviteLinkState = {
  inviteId: string;
  inviteLink: string;
};

type MoneyLanguage = "en" | "hinglish";
type ReportTab =
  | "summary"
  | "payments"
  | "stock"
  | "customers"
  | "documents"
  | "insights";
type StudioCategory =
  | "auto"
  | "marketing"
  | "sales"
  | "product"
  | "customer"
  | "scripts"
  | "business"
  | "creative"
  | "improve";
type StudioLanguage = "Hinglish" | "English" | "Hindi" | "Urdu";
type StudioGenerationType = "auto" | "text" | "image" | "voice" | "video";
type StudioImageAction =
  | "generate_image"
  | "image_to_image"
  | "edit_image"
  | "remove_background"
  | "replace_background"
  | "upscale_image"
  | "create_variations"
  | "logo_concept"
  | "poster_design"
  | "packaging_design"
  | "product_photoshoot"
  | "ai_photoshoot"
  | "social_media_creative"
  | "food_ad"
  | "product_ad"
  | "banner_design"
  | "whatsapp_status_image"
  | "instagram_post"
  | "instagram_story"
  | "youtube_thumbnail"
  | "website_hero_image";
type StudioVoiceAction =
  | "text_to_speech"
  | "voiceover_script"
  | "ad_voice"
  | "whatsapp_audio"
  | "product_promo_voice"
  | "shop_announcement"
  | "food_ad_voice"
  | "business_intro_voice"
  | "reel_voiceover"
  | "youtube_short_voiceover"
  | "customer_message_voice"
  | "offer_announcement"
  | "premium_voice"
  | "local_friendly_voice"
  | "professional_voice";
type StudioVideoAction =
  | "text_to_video"
  | "product_ad_video"
  | "instagram_reel"
  | "youtube_short"
  | "facebook_video"
  | "whatsapp_status_video"
  | "food_promo_video"
  | "business_intro_video"
  | "festival_offer_video"
  | "product_showcase_video"
  | "explainer_video"
  | "cinematic_ad"
  | "storyboard"
  | "scene_plan"
  | "shot_list"
  | "video_script"
  | "voiceover_video"
  | "cta_video";
type StudioAspectRatio = "Auto" | "1:1" | "4:5" | "9:16" | "16:9" | "3:2";
type StudioImageStyle =
  | "Auto"
  | "Photorealistic"
  | "Premium"
  | "Modern"
  | "Minimal"
  | "Cinematic"
  | "Product Photography"
  | "Food Photography"
  | "3D"
  | "Illustration";
type StudioPlatform =
  | "Instagram"
  | "WhatsApp"
  | "Facebook"
  | "Website"
  | "Poster"
  | "Email"
  | "General";
type StudioTone =
  | "Professional"
  | "Friendly"
  | "Premium"
  | "Simple"
  | "Persuasive"
  | "Festival"
  | "Urgent";

type StudioContentType = {
  category: StudioCategory;
  description: string;
  id: string;
  label: string;
};

type StudioFormState = {
  aspectRatio: StudioAspectRatio;
  audience: string;
  background: string;
  cameraLook: string;
  extraInstructions: string;
  imageAction: StudioImageAction;
  imageStyle: StudioImageStyle;
  lighting: string;
  negativeInstructions: string;
  offerDetails: string;
  outputLanguage: StudioLanguage;
  platform: StudioPlatform;
  productOrService: string;
  promoteGoal: string;
  replacementBackground: string;
  sourceImageName: string;
  sourceImageProvided: boolean;
  textToInclude: string;
  tone: StudioTone;
  voiceAction: StudioVoiceAction;
  voiceDuration: string;
  voiceScriptText: string;
  voiceSpeed: string;
  voiceStyle: string;
  videoAction: StudioVideoAction;
  videoBackgroundMusic: string;
  videoCta: string;
  videoDuration: string;
  videoOnScreenText: string;
  videoVisualStyle: string;
  videoVoiceoverNeeded: boolean;
};

type StudioBrandVoiceState = {
  brandStyle: string;
  businessTone: string;
  wordsToAvoid: string;
  wordsToUse: string;
};

type StudioOutput = {
  content: string;
  contentType: string;
  createdAt: string;
  downloadUrl?: string | null;
  estimatedWaitMessage?: string | null;
  generationTime?: number | null;
  generationType: "text" | "image" | "voice" | "video";
  id: string;
  mediaPrompt?: string | null;
  negativePrompt?: string | null;
  imageAction?: string | null;
  imageStyle?: string | null;
  aspectRatio?: string | null;
  textToInclude?: string | null;
  layoutNotes?: string | null;
  mediaStatus?: string | null;
  mediaType?: string | null;
  mediaUrl?: string | null;
  missingDetails?: string[];
  outputFileUrl?: string | null;
  outputPreviewUrl?: string | null;
  previewUrl?: string | null;
  providerMessage?: string | null;
  providerName?: string | null;
  safetyNote?: string | null;
  status: "completed" | "failed" | "needs_input" | "provider_unavailable";
  suggestions?: string[];
};
type StudioChatMessage = {
  content: string;
  downloadUrl?: string | null;
  estimatedWaitMessage?: string | null;
  generationTime?: number | null;
  generationType?: "text" | "image" | "voice" | "video";
  id: string;
  mediaPrompt?: string | null;
  negativePrompt?: string | null;
  imageAction?: string | null;
  imageStyle?: string | null;
  aspectRatio?: string | null;
  textToInclude?: string | null;
  layoutNotes?: string | null;
  mediaStatus?: string | null;
  mediaType?: string | null;
  mediaUrl?: string | null;
  missingDetails?: string[];
  outputFileUrl?: string | null;
  outputPreviewUrl?: string | null;
  previewUrl?: string | null;
  providerMessage?: string | null;
  providerName?: string | null;
  role: "assistant" | "user";
  safetyNote?: string | null;
  status?: "completed" | "failed" | "needs_input" | "provider_unavailable";
  suggestions?: string[];
};

type StudioSavedOutput = StudioOutput & {
  title: string;
};

type AiAssetViewMode = "grid" | "list";
type AiAssetFilter = AiAssetType | "all" | "favorites" | "recent" | "today" | "week";
type AiAssetSort = "newest" | "oldest" | "az" | "type" | "size";

const moneyLanguage: MoneyLanguage = "en";

const moneyLabels: Record<
  MoneyLanguage,
  {
    addCustomerDue: string;
    addExpense: string;
    addPayment: string;
    addPaymentBill: string;
    addSupplierBill: string;
    allMethods: string;
    allRecords: string;
    allStatus: string;
    allTypes: string;
    amount: string;
    cancelled: string;
    category: string;
    customerDue: string;
    customerDueHint: string;
    customerSupplier: string;
    dueEmpty: string;
    expense: string;
    expenseEmpty: string;
    failed: string;
    formHelp: string;
    generalEmpty: string;
    methodBank: string;
    methodCash: string;
    methodCredit: string;
    methodOther: string;
    methodUpi: string;
    note: string;
    paid: string;
    paymentReceived: string;
    pending: string;
    primaryAction: string;
    reportTab: string;
    searchPlaceholder: string;
    status: string;
    subtitle: string;
    supplierBill: string;
    supplierBillHint: string;
    tabs: Record<MoneyTab, string>;
    thisMonthPayment: string;
    title: string;
    todayExpense: string;
    todayPayment: string;
    type: string;
  }
> = {
  en: {
    addCustomerDue: "Add Customer Due",
    addExpense: "Add Expense",
    addPayment: "Add Payment",
    addPaymentBill: "Add Payment / Bill",
    addSupplierBill: "Add Supplier Bill",
    allMethods: "All Methods",
    allRecords: "All Records",
    allStatus: "All Status",
    allTypes: "All Types",
    amount: "Amount",
    cancelled: "Cancelled",
    category: "Category",
    customerDue: "Customer Due",
    customerDueHint: "Money you need to collect.",
    customerSupplier: "Customer / Supplier",
    dueEmpty: "No dues yet.",
    expense: "Expense",
    expenseEmpty: "No expenses yet. Add your first expense.",
    failed: "Failed",
    formHelp: "Add payment, expense, due, or supplier bill here.",
    generalEmpty: "No payment records yet. Add your first payment.",
    methodBank: "Bank",
    methodCash: "Cash",
    methodCredit: "Credit",
    methodOther: "Other",
    methodUpi: "UPI",
    note: "Note",
    paid: "Paid",
    paymentReceived: "Payment Received",
    pending: "Pending",
    primaryAction: "Add Payment",
    reportTab: "Report",
    searchPlaceholder: "Search customer, supplier, note",
    status: "Status",
    subtitle: "Track payments, expenses, dues, and bills.",
    supplierBill: "Supplier Bill",
    supplierBillHint: "Money you need to pay.",
    tabs: {
      overview: "Summary",
      transactions: "Records",
      pending: "Dues",
      expenses: "Expenses",
      reports: "Report",
    },
    thisMonthPayment: "This Month Payment",
    title: "Payments & Bills",
    todayExpense: "Today’s Expense",
    todayPayment: "Today’s Payment",
    type: "Type",
  },
  hinglish: {
    addCustomerDue: "Customer Udhar",
    addExpense: "Kharcha Add Karo",
    addPayment: "Payment Add Karo",
    addPaymentBill: "Payment / Bill Add Karo",
    addSupplierBill: "Supplier Bill",
    allMethods: "Sab Methods",
    allRecords: "Sab Records",
    allStatus: "Sab Status",
    allTypes: "Sab Type",
    amount: "Amount",
    cancelled: "Cancelled",
    category: "Category",
    customerDue: "Customer Se Lena",
    customerDueHint: "Jitna paisa customer se lena hai.",
    customerSupplier: "Customer / Supplier",
    dueEmpty: "Abhi koi udhar pending nahi hai.",
    expense: "Kharcha",
    expenseEmpty: "Abhi koi kharcha nahi hai. Pehla kharcha add karo.",
    failed: "Failed",
    formHelp: "Payment, kharcha, udhar ya bill yahan add karo.",
    generalEmpty: "Abhi koi payment record nahi hai. Pehla payment add karo.",
    methodBank: "Bank",
    methodCash: "Cash",
    methodCredit: "Credit",
    methodOther: "Other",
    methodUpi: "UPI",
    note: "Note",
    paid: "Paid",
    paymentReceived: "Payment Aaya",
    pending: "Pending",
    primaryAction: "Payment Add Karo",
    reportTab: "Report",
    searchPlaceholder: "Search customer, supplier, note",
    status: "Status",
    subtitle: "Aaj ka payment, kharcha, udhar aur bills track karo.",
    supplierBill: "Supplier Ko Dena",
    supplierBillHint: "Jitna paisa supplier ko dena hai.",
    tabs: {
      overview: "Summary",
      transactions: "Records",
      pending: "Udhar",
      expenses: "Kharcha",
      reports: "Report",
    },
    thisMonthPayment: "Is Month Payment",
    title: "Payments & Bills",
    todayExpense: "Aaj Ka Kharcha",
    todayPayment: "Aaj Ka Payment",
    type: "Type",
  },
};

function moneyCopy() {
  return moneyLabels[moneyLanguage];
}

const reportLabels: Record<
  MoneyLanguage,
  {
    businessHealth: string;
    customerDue: string;
    documentsUploaded: string;
    lowStock: string;
    netAmount: string;
    pageSubtitle: string;
    pageTitle: string;
    supplierBill: string;
    tabs: Record<ReportTab, string>;
    thisMonthPayment: string;
    todayExpense: string;
    todayPayment: string;
  }
> = {
  en: {
    businessHealth: "Business Health",
    customerDue: "Customer Due",
    documentsUploaded: "Documents Uploaded",
    lowStock: "Low Stock",
    netAmount: "Net Amount",
    pageSubtitle: "Understand your business with simple reports and useful suggestions.",
    pageTitle: "Reports & Analysis",
    supplierBill: "Supplier Bill",
    tabs: {
      summary: "Summary",
      payments: "Payments",
      stock: "Stock",
      customers: "Customers",
      documents: "Documents",
      insights: "Insights",
    },
    thisMonthPayment: "This Month Payment",
    todayExpense: "Today’s Expense",
    todayPayment: "Today’s Payment",
  },
  hinglish: {
    businessHealth: "Business Health",
    customerDue: "Customer Se Lena",
    documentsUploaded: "Documents Uploaded",
    lowStock: "Low Stock",
    netAmount: "Bacha Hua Amount",
    pageSubtitle: "Apne business ka simple report aur useful suggestions yahan dekho.",
    pageTitle: "Reports & Analysis",
    supplierBill: "Supplier Ko Dena",
    tabs: {
      summary: "Summary",
      payments: "Payments",
      stock: "Stock",
      customers: "Customers",
      documents: "Documents",
      insights: "Insights",
    },
    thisMonthPayment: "Is Month Payment",
    todayExpense: "Aaj Ka Kharcha",
    todayPayment: "Aaj Ka Payment",
  },
};

function reportCopy() {
  return reportLabels[moneyLanguage];
}

const studioLabels: Record<
  MoneyLanguage,
  {
    emptyState: string;
    generate: string;
    loading: string;
    recentTitle: string;
    subtitle: string;
    title: string;
  }
> = {
  en: {
    emptyState: "Choose what you want to create, fill details, and generate content.",
    generate: "Generate Content",
    loading: "Creating your content...",
    recentTitle: "Recent in this session",
    subtitle: "Create ads, posts, messages, scripts, and business content with AI.",
    title: "AI Studio",
  },
  hinglish: {
    emptyState: "Jo content banana hai choose karo, details fill karo, aur AI se generate karo.",
    generate: "Content Generate Karo",
    loading: "Content ban raha hai...",
    recentTitle: "Is session ke recent outputs",
    subtitle: "Ads, posts, messages, scripts aur business content AI se banao.",
    title: "AI Studio",
  },
};

function studioCopy() {
  return studioLabels[moneyLanguage];
}

const studioCategories: Array<{ id: StudioCategory; label: string }> = [
  { id: "auto", label: "Auto Detect" },
  { id: "marketing", label: "Marketing" },
  { id: "sales", label: "Sales" },
  { id: "product", label: "Product" },
  { id: "customer", label: "Customer Reply" },
  { id: "scripts", label: "Scripts" },
  { id: "business", label: "Business Writing" },
  { id: "creative", label: "Creative Prompts" },
  { id: "improve", label: "Improve / Convert" },
];

const studioContentTypes: StudioContentType[] = [
  { id: "auto-detect", label: "Auto Detect", category: "auto", description: "Let AI choose the best content type from your command." },
  { id: "social-ad", label: "Social Media Ad", category: "marketing", description: "Local ad copy for offers and promotions." },
  { id: "instagram-caption", label: "Instagram Caption", category: "marketing", description: "Short caption with clear call to action." },
  { id: "facebook-post", label: "Facebook Post", category: "marketing", description: "Post text for Facebook pages and groups." },
  { id: "whatsapp-message", label: "WhatsApp Message", category: "marketing", description: "Simple message customers can read quickly." },
  { id: "offer-message", label: "Offer Message", category: "sales", description: "Offer text without fake discounts or claims." },
  { id: "festival-message", label: "Festival Message", category: "marketing", description: "Festival offer or greeting text." },
  { id: "product-launch", label: "Product Launch Message", category: "marketing", description: "Launch text for a new product or service." },
  { id: "sale-announcement", label: "Sale Announcement", category: "marketing", description: "Clear announcement for a real sale." },
  { id: "poster-text", label: "Poster Text", category: "marketing", description: "Clean text for poster or banner design." },
  { id: "banner-text", label: "Banner Text", category: "marketing", description: "Short headline and supporting banner text." },
  { id: "flyer-text", label: "Flyer Text", category: "marketing", description: "Text for a local business flyer." },
  { id: "shop-board-text", label: "Shop Board Text", category: "marketing", description: "Simple shop board or sign text." },
  { id: "tagline", label: "Tagline", category: "marketing", description: "Short line for your business or offer." },
  { id: "slogan", label: "Slogan", category: "marketing", description: "Memorable slogan ideas." },
  { id: "hashtags", label: "Hashtags", category: "marketing", description: "Useful hashtags for social posts." },
  { id: "cta-text", label: "Call-to-Action Text", category: "marketing", description: "Clear text that asks customers to act." },
  { id: "product-description", label: "Product Description", category: "product", description: "Clear product text for listings or posters." },
  { id: "product-title", label: "Product Title", category: "product", description: "Simple product title options." },
  { id: "product-benefits", label: "Product Benefits", category: "product", description: "Benefits customers can understand quickly." },
  { id: "product-comparison", label: "Product Comparison Text", category: "product", description: "Compare products or services clearly." },
  { id: "price-list", label: "Price List Text", category: "product", description: "Neat price list wording." },
  { id: "menu-text", label: "Menu Text", category: "product", description: "Menu or item list text." },
  { id: "service-description", label: "Service Description", category: "product", description: "Explain a service simply." },
  { id: "business-bio", label: "Business Bio", category: "business", description: "About text for profile, page, or website." },
  { id: "about-business", label: "About Business Text", category: "business", description: "About section for your business." },
  { id: "website-hero", label: "Website Hero Text", category: "business", description: "Headline and short website hero copy." },
  { id: "landing-page-copy", label: "Landing Page Copy", category: "business", description: "Simple page copy for a product or service." },
  { id: "store-listing", label: "App / Store Listing Description", category: "business", description: "Description for a listing or profile." },
  { id: "customer-reply", label: "Customer Reply", category: "customer", description: "Polite replies for questions and follow-ups." },
  { id: "price-inquiry-reply", label: "Price Inquiry Reply", category: "customer", description: "Reply when a customer asks price." },
  { id: "order-confirmation", label: "Order Confirmation Message", category: "customer", description: "Confirm order details clearly." },
  { id: "payment-reminder", label: "Payment Reminder", category: "customer", description: "Polite payment reminder message." },
  { id: "follow-up-message", label: "Follow-up Message", category: "customer", description: "Follow up with customers or leads." },
  { id: "thank-you-message", label: "Thank You Message", category: "customer", description: "Thank customers after order or visit." },
  { id: "apology-message", label: "Apology Message", category: "customer", description: "Polite apology and recovery message." },
  { id: "complaint-reply", label: "Complaint Reply", category: "customer", description: "Handle complaints calmly." },
  { id: "review-request", label: "Review Request", category: "customer", description: "Ask customers for a review." },
  { id: "support-response", label: "Customer Support Response", category: "customer", description: "Helpful support response." },
  { id: "whatsapp-broadcast", label: "WhatsApp Broadcast Message", category: "customer", description: "Message for customer broadcast." },
  { id: "sales-message", label: "Sales Message", category: "sales", description: "Persuasive but honest sales message." },
  { id: "sales-pitch", label: "Sales Pitch", category: "sales", description: "Short pitch for a product or service." },
  { id: "b2b-client-message", label: "B2B Client Message", category: "sales", description: "Message for another business client." },
  { id: "hotel-supply-message", label: "Hotel / Restaurant Supply Message", category: "sales", description: "Supply message for hotels or restaurants." },
  { id: "cold-message", label: "Cold Message", category: "sales", description: "First message to a possible customer." },
  { id: "proposal-message", label: "Proposal Message", category: "sales", description: "Short offer or proposal message." },
  { id: "offer-pitch", label: "Offer Pitch", category: "sales", description: "Pitch for a real offer." },
  { id: "bulk-order-message", label: "Bulk Order Message", category: "sales", description: "Message for bulk orders." },
  { id: "dealer-message", label: "Dealer / Distributor Message", category: "sales", description: "Message for dealers or distributors." },
  { id: "email-draft", label: "Email Draft", category: "business", description: "Email or application style draft." },
  { id: "application-draft", label: "Application Draft", category: "business", description: "Simple application draft." },
  { id: "business-proposal", label: "Business Proposal Draft", category: "business", description: "Simple business proposal text." },
  { id: "quotation-text", label: "Quotation Text", category: "business", description: "Quotation wording for customers." },
  { id: "invoice-note", label: "Invoice Note Text", category: "business", description: "Short note for invoices." },
  { id: "terms-text", label: "Terms and Conditions Simple Text", category: "business", description: "Simple terms wording." },
  { id: "policy-text", label: "Policy Text", category: "business", description: "Clear policy text." },
  { id: "staff-notice", label: "Staff Notice", category: "business", description: "Notice for staff." },
  { id: "announcement", label: "Announcement", category: "business", description: "Business announcement text." },
  { id: "reminder-text", label: "Reminder Text", category: "business", description: "Reminder wording." },
  { id: "video-script", label: "Video Script", category: "scripts", description: "Short script for reels or business videos." },
  { id: "short-video-script", label: "Short Video Script", category: "scripts", description: "Script for a short business video." },
  { id: "30-sec-ad-script", label: "30 Second Ad Script", category: "scripts", description: "30 second ad script with CTA." },
  { id: "reel-script", label: "Reel Script", category: "scripts", description: "Instagram Reel script." },
  { id: "youtube-short-script", label: "YouTube Short Script", category: "scripts", description: "Short video script for YouTube." },
  { id: "voiceover-script", label: "Voiceover Script", category: "scripts", description: "Spoken script for a short video." },
  { id: "product-demo-script", label: "Product Demo Script", category: "scripts", description: "Script to show a product." },
  { id: "shop-intro-script", label: "Shop Intro Script", category: "scripts", description: "Intro script for your shop or business." },
  { id: "founder-story-script", label: "Founder / Business Story Script", category: "scripts", description: "Story script about the business." },
  { id: "image-prompt", label: "Image Prompt", category: "creative", description: "Ready prompt for image generation tools." },
  { id: "poster-design-prompt", label: "Poster Design Prompt", category: "creative", description: "Design prompt for a poster." },
  { id: "logo-idea", label: "Logo Idea", category: "creative", description: "Logo idea and direction." },
  { id: "banner-design-prompt", label: "Banner Design Prompt", category: "creative", description: "Design prompt for a banner." },
  { id: "photoshoot-prompt", label: "Product Photoshoot Prompt", category: "creative", description: "Prompt for product photography." },
  { id: "ad-creative-concept", label: "Ad Creative Concept", category: "creative", description: "Creative concept for an ad." },
  { id: "video-prompt", label: "Video Prompt", category: "creative", description: "Prompt for video generation tools." },
  { id: "voiceover-direction", label: "Voiceover Direction", category: "creative", description: "Voice style and direction." },
  { id: "brand-style", label: "Brand Color / Style Suggestion", category: "creative", description: "Simple visual style direction." },
  { id: "campaign-idea", label: "Campaign Idea", category: "creative", description: "Campaign idea for a business goal." },
  { id: "improve-content", label: "Improve Content", category: "improve", description: "Make existing content clearer." },
  { id: "make-shorter", label: "Make Shorter", category: "improve", description: "Shorten content." },
  { id: "make-longer", label: "Make Longer", category: "improve", description: "Expand content." },
  { id: "make-premium", label: "Make Premium", category: "improve", description: "Make content more premium." },
  { id: "make-simple", label: "Make Simple", category: "improve", description: "Make content easier to understand." },
  { id: "make-local", label: "Make Local-Business Friendly", category: "improve", description: "Make content suitable for local customers." },
  { id: "make-professional", label: "Make Professional", category: "improve", description: "Make content more professional." },
  { id: "make-persuasive", label: "Make Persuasive", category: "improve", description: "Make content more convincing." },
  { id: "translate", label: "Translate", category: "improve", description: "Translate content to another language." },
  { id: "convert-whatsapp", label: "Convert to WhatsApp", category: "improve", description: "Convert content into WhatsApp format." },
  { id: "convert-instagram", label: "Convert to Instagram Caption", category: "improve", description: "Convert content into an Instagram caption." },
  { id: "convert-facebook", label: "Convert to Facebook Post", category: "improve", description: "Convert content into a Facebook post." },
  { id: "convert-poster", label: "Convert to Poster Text", category: "improve", description: "Convert content into poster text." },
  { id: "convert-video-script", label: "Convert to Video Script", category: "improve", description: "Convert content into a video script." },
  { id: "convert-email", label: "Convert to Email", category: "improve", description: "Convert content into an email." },
  { id: "three-variations", label: "Create 3 Variations", category: "improve", description: "Create three content options." },
  { id: "five-headlines", label: "Create 5 Headline Options", category: "improve", description: "Create five headline choices." },
  { id: "better-cta", label: "Create Better CTA Options", category: "improve", description: "Create stronger call-to-action options." },
];

const studioLanguages: StudioLanguage[] = ["Hinglish", "English", "Hindi", "Urdu"];
const studioPlatforms: StudioPlatform[] = [
  "Instagram",
  "WhatsApp",
  "Facebook",
  "Website",
  "Poster",
  "Email",
  "General",
];
const studioTones: StudioTone[] = [
  "Professional",
  "Friendly",
  "Premium",
  "Simple",
  "Persuasive",
  "Festival",
  "Urgent",
];

const studioTemplates = [
  "WhatsApp Ad",
  "Instagram Caption",
  "Product Description",
  "Offer Message",
  "Customer Reply",
  "Payment Reminder",
  "Review Request",
  "Sales Pitch",
  "Email Draft",
  "Poster Text",
  "30 Second Video Script",
  "Voiceover Script",
  "Image Prompt",
  "Campaign Idea",
];

const studioAudienceOptions = [
  "Local customers",
  "Hotels / Restaurants",
  "Retail customers",
  "Wholesale buyers",
  "Existing customers",
  "New customers",
  "Online audience",
  "Custom",
];

const studioBrandStyles = [
  "Simple",
  "Friendly",
  "Premium",
  "Professional",
  "Local",
  "Bold",
  "Trust-focused",
];

const studioImageActions: Array<{ label: string; value: StudioImageAction; needsImage?: boolean }> = [
  { label: "Text to Image", value: "generate_image" },
  { label: "Image to Image", value: "image_to_image", needsImage: true },
  { label: "Edit Image", value: "edit_image", needsImage: true },
  { label: "Remove Background", value: "remove_background", needsImage: true },
  { label: "Replace Background", value: "replace_background", needsImage: true },
  { label: "Upscale Image", value: "upscale_image", needsImage: true },
  { label: "Create Variations", value: "create_variations" },
  { label: "Logo Concept", value: "logo_concept" },
  { label: "Poster Design", value: "poster_design" },
  { label: "Packaging Design", value: "packaging_design" },
  { label: "Product Photoshoot", value: "product_photoshoot" },
  { label: "AI Photoshoot", value: "ai_photoshoot" },
  { label: "Social Media Creative", value: "social_media_creative" },
  { label: "Food Ad", value: "food_ad" },
  { label: "Product Ad", value: "product_ad" },
  { label: "Banner Design", value: "banner_design" },
  { label: "WhatsApp Status Image", value: "whatsapp_status_image" },
  { label: "Instagram Post", value: "instagram_post" },
  { label: "Instagram Story", value: "instagram_story" },
  { label: "YouTube Thumbnail", value: "youtube_thumbnail" },
  { label: "Website Hero Image", value: "website_hero_image" },
];

const studioAspectRatios: StudioAspectRatio[] = ["Auto", "1:1", "4:5", "9:16", "16:9", "3:2"];
const studioImageStyles: StudioImageStyle[] = [
  "Auto",
  "Photorealistic",
  "Premium",
  "Modern",
  "Minimal",
  "Cinematic",
  "Product Photography",
  "Food Photography",
  "3D",
  "Illustration",
];

const studioVoiceActions: { label: string; value: StudioVoiceAction }[] = [
  { label: "Text to Speech", value: "text_to_speech" },
  { label: "Voiceover Script", value: "voiceover_script" },
  { label: "Advertisement Voice", value: "ad_voice" },
  { label: "WhatsApp Audio Message", value: "whatsapp_audio" },
  { label: "Product Promo Voice", value: "product_promo_voice" },
  { label: "Shop Announcement", value: "shop_announcement" },
  { label: "Restaurant / Food Ad Voice", value: "food_ad_voice" },
  { label: "Business Intro Voice", value: "business_intro_voice" },
  { label: "Reel Voiceover", value: "reel_voiceover" },
  { label: "YouTube Short Voiceover", value: "youtube_short_voiceover" },
  { label: "Customer Message Voice", value: "customer_message_voice" },
  { label: "Offer Announcement", value: "offer_announcement" },
  { label: "Premium Brand Voice", value: "premium_voice" },
  { label: "Local Friendly Voice", value: "local_friendly_voice" },
  { label: "Professional Voice", value: "professional_voice" },
];

const studioVoiceStyles = [
  "Natural",
  "Friendly",
  "Premium",
  "Professional",
  "Local",
  "Energetic",
  "Calm",
];

const studioVoiceSpeeds = ["Normal", "Slow", "Fast", "Conversational"];

const studioVideoActions: { label: string; value: StudioVideoAction }[] = [
  { label: "Text to Video", value: "text_to_video" },
  { label: "Product Ad Video", value: "product_ad_video" },
  { label: "Instagram Reel", value: "instagram_reel" },
  { label: "YouTube Short", value: "youtube_short" },
  { label: "Facebook Video", value: "facebook_video" },
  { label: "WhatsApp Status Video", value: "whatsapp_status_video" },
  { label: "Restaurant / Food Promo", value: "food_promo_video" },
  { label: "Business Intro Video", value: "business_intro_video" },
  { label: "Festival Offer Video", value: "festival_offer_video" },
  { label: "Product Showcase", value: "product_showcase_video" },
  { label: "Explainer Video", value: "explainer_video" },
  { label: "Cinematic Ad", value: "cinematic_ad" },
  { label: "Storyboard Builder", value: "storyboard" },
  { label: "Scene Planner", value: "scene_plan" },
  { label: "Shot List", value: "shot_list" },
  { label: "Video Script", value: "video_script" },
  { label: "Voiceover + On-screen Text", value: "voiceover_video" },
  { label: "CTA Ending", value: "cta_video" },
];

const studioVideoStyles = [
  "Auto",
  "Premium",
  "Cinematic",
  "Simple",
  "Modern",
  "Food Promo",
  "Product Showcase",
  "Local Business",
];

const emptyStudioBrandVoice: StudioBrandVoiceState = {
  brandStyle: "Simple",
  businessTone: "",
  wordsToAvoid: "",
  wordsToUse: "",
};

function emptyStudioForm(): StudioFormState {
  return {
    aspectRatio: "Auto",
    audience: "",
    background: "",
    cameraLook: "",
    extraInstructions: "",
    imageAction: "generate_image",
    imageStyle: "Auto",
    lighting: "",
    negativeInstructions: "",
    offerDetails: "",
    outputLanguage: "English",
    platform: "WhatsApp",
    productOrService: "",
    promoteGoal: "",
    replacementBackground: "",
    sourceImageName: "",
    sourceImageProvided: false,
    textToInclude: "",
    tone: "Friendly",
    voiceAction: "voiceover_script",
    voiceDuration: "",
    voiceScriptText: "",
    voiceSpeed: "Normal",
    voiceStyle: "Natural",
    videoAction: "text_to_video",
    videoBackgroundMusic: "",
    videoCta: "",
    videoDuration: "",
    videoOnScreenText: "",
    videoVisualStyle: "Auto",
    videoVoiceoverNeeded: true,
  };
}

const moneyTransactionTypes: MoneyTransactionType[] = [
  "income",
  "expense",
  "receivable",
  "payable",
];

const moneyTransactionStatuses: MoneyTransactionStatus[] = [
  "paid",
  "pending",
  "failed",
  "cancelled",
];

const moneyPaymentMethods: MoneyPaymentMethod[] = [
  "cash",
  "upi",
  "bank",
  "credit",
  "other",
];

const staffRoles: StaffMemberRole[] = ["owner", "manager", "staff", "cashier"];
const staffStatuses: StaffMemberStatus[] = ["active", "invited", "archived"];

function roleLabel(role: StaffMemberRole): string {
  return role
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function inviteStatusLabel(status: StaffInviteSummary["status"]): string {
  if (status === "pending") {
    return "Invite pending";
  }
  if (status === "accepted") {
    return "Invite accepted";
  }
  if (status === "cancelled") {
    return "Invite cancelled";
  }
  return "Invite expired";
}

function inviteStatusTone(
  status: StaffInviteSummary["status"],
): "good" | "warn" | "neutral" {
  if (status === "accepted") {
    return "good";
  }
  if (status === "cancelled" || status === "expired") {
    return "warn";
  }
  return "neutral";
}

function defaultStaffPermissions(role: StaffMemberRole): StaffPermissionMap {
  if (role === "owner" || role === "manager") {
    return createFullPermissionMap();
  }

  const permissions = createEmptyPermissionMap();
  if (role === "cashier") {
    permissions.payments_bills = { view: true, manage: true };
    permissions.reports = { view: true, manage: false };
    return permissions;
  }

  permissions.customers = { view: true, manage: false };
  permissions.products_stock = { view: true, manage: false };
  return permissions;
}

function emptyStaffForm(
  overrides: Partial<StaffFormState> = {},
): StaffFormState {
  const role = overrides.role ?? "staff";
  return {
    name: "",
    email: "",
    phone: "",
    role,
    status: "active",
    permissions: defaultStaffPermissions(role),
    ...overrides,
  };
}

function staffMemberToForm(member: StaffMemberSummary): StaffFormState {
  return {
    name: member.name,
    email: member.email ?? "",
    phone: member.phone ?? "",
    role: member.role,
    status: member.status,
    permissions:
      member.role === "owner" ? createFullPermissionMap() : member.permissions,
  };
}

function staffFormToPayload(form: StaffFormState): StaffMemberWritePayload {
  return {
    name: form.name.trim(),
    email: form.email.trim() ? form.email.trim() : null,
    phone: form.phone.trim() ? form.phone.trim() : null,
    role: form.role,
    status: form.status,
    permissions:
      form.role === "owner" ? createFullPermissionMap() : form.permissions,
  };
}

function todayInputDate(): string {
  return new Date().toISOString().slice(0, 10);
}

function emptyMoneyForm(
  overrides: Partial<MoneyFormState> = {},
): MoneyFormState {
  return {
    type: "income",
    status: "paid",
    amount: "",
    currency: "INR",
    payment_method: "cash",
    counterparty_name: "",
    counterparty_type: "",
    category: "",
    note: "",
    transaction_date: todayInputDate(),
    due_date: "",
    ...overrides,
  };
}

function moneyTransactionToForm(
  transaction: MoneyTransactionSummary,
): MoneyFormState {
  return {
    type: transaction.type,
    status: transaction.status,
    amount: String(transaction.amount),
    currency: transaction.currency,
    payment_method: transaction.payment_method,
    counterparty_name: transaction.counterparty_name ?? "",
    counterparty_type: transaction.counterparty_type ?? "",
    category: transaction.category ?? "",
    note: transaction.note ?? "",
    transaction_date: transaction.transaction_date,
    due_date: transaction.due_date ?? "",
  };
}

function moneyFormToPayload(form: MoneyFormState): MoneyTransactionWritePayload {
  return {
    type: form.type,
    status: form.status,
    amount: form.amount.trim(),
    currency: form.currency.trim() || "INR",
    payment_method: form.payment_method,
    counterparty_name: form.counterparty_name.trim()
      ? form.counterparty_name.trim()
      : null,
    counterparty_type: form.counterparty_type || null,
    category: form.category.trim() ? form.category.trim() : null,
    note: form.note.trim() ? form.note.trim() : null,
    transaction_date: form.transaction_date,
    due_date: form.due_date || null,
  };
}

function titleCase(value: string): string {
  return value
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function moneyTypeLabel(type: MoneyTransactionType): string {
  const labels = moneyCopy();
  if (type === "income") {
    return labels.paymentReceived;
  }
  if (type === "expense") {
    return labels.expense;
  }
  if (type === "receivable") {
    return labels.customerDue;
  }
  return labels.supplierBill;
}

function moneyTypeHint(type: MoneyTransactionType): string {
  const labels = moneyCopy();
  if (type === "income") {
    return labels.formHelp;
  }
  if (type === "expense") {
    return labels.formHelp;
  }
  if (type === "receivable") {
    return labels.customerDueHint;
  }
  return labels.supplierBillHint;
}

function moneyTabLabel(tab: MoneyTab): string {
  return moneyCopy().tabs[tab];
}

function moneyMethodLabel(method: MoneyPaymentMethod): string {
  const labels = moneyCopy();
  if (method === "cash") {
    return labels.methodCash;
  }
  if (method === "upi") {
    return labels.methodUpi;
  }
  if (method === "bank") {
    return labels.methodBank;
  }
  if (method === "credit") {
    return labels.methodCredit;
  }
  return labels.methodOther;
}

function moneyEmptyTitle(tab: MoneyTab): string {
  const labels = moneyCopy();
  if (tab === "expenses") {
    return labels.expenseEmpty;
  }
  if (tab === "pending") {
    return labels.dueEmpty;
  }
  return labels.generalEmpty;
}

function moneyStatusTone(status: MoneyTransactionStatus): "good" | "warn" | "neutral" {
  if (status === "paid") {
    return "good";
  }
  if (status === "pending") {
    return "warn";
  }
  return "neutral";
}

function formatMoneyAmount(amount: string | number, currency = "INR"): string {
  const numericAmount = Number(amount ?? 0);
  const formatted = Number.isFinite(numericAmount)
    ? numericAmount.toLocaleString("en-IN", {
        maximumFractionDigits: 2,
        minimumFractionDigits: numericAmount % 1 === 0 ? 0 : 2,
      })
    : "0";
  return currency === "INR" ? `Rs. ${formatted}` : `${currency} ${formatted}`;
}

function shouldClearWorkspacePreference<T>(result: ApiResult<T>): boolean {
  return (
    !result.ok &&
    (result.code === "forbidden" ||
      result.code === "workspace_invalid" ||
      result.code === "workspace_missing")
  );
}

function statusLabel(status: DashboardContextState["status"]): string {
  return status.replaceAll("_", " ");
}

function compactWorkspaceLabel(status: DashboardContextState["status"]): string {
  if (status === "workspace_verified") {
    return "Workspace verified";
  }
  if (status === "workspace_selection_required") {
    return "Select workspace";
  }
  if (status === "loading") {
    return "Checking workspace";
  }
  return statusLabel(status);
}

function areaStatusLabel(status: string): string {
  if (status.includes("empty")) {
    return "Ready";
  }
  if (status.includes("approval")) {
    return "Planned";
  }
  if (status.includes("deferred")) {
    return "Next";
  }
  return "Available";
}

function setupValue(value: string | null | undefined): string {
  return value?.trim() ? value : "Not added yet";
}

function formatFileSize(sizeBytes: number | null) {
  if (!sizeBytes) {
    return "Unknown size";
  }

  if (sizeBytes < 1024 * 1024) {
    return `${Math.max(1, Math.round(sizeBytes / 1024))} KB`;
  }

  return `${(sizeBytes / (1024 * 1024)).toFixed(1)} MB`;
}

function compactServiceMessage(message: string): string {
  if (message.toLowerCase().includes("network")) {
    return "The workspace service is unavailable right now.";
  }
  return message;
}

function formatAiActionLabel(value: string): string {
  return value
    .split("_")
    .filter(Boolean)
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function formatAiConfirmationLevel(value: string): string {
  if (value === "strong") {
    return "Strong confirmation";
  }
  if (value === "none") {
    return "No confirmation needed";
  }
  return "Confirmation needed";
}

function formatAiPreviewValue(value: unknown): string {
  if (value === null || typeof value === "undefined") {
    return "";
  }
  if (Array.isArray(value)) {
    return value.map(formatAiPreviewValue).filter(Boolean).join(", ");
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

function aiPreviewPayloadEntries(
  payload: Record<string, unknown>,
): Array<[string, string]> {
  return Object.entries(payload)
    .map(([key, value]) => [
      formatAiActionLabel(key),
      formatAiPreviewValue(value),
    ] as [string, string])
    .filter(([, value]) => value.trim().length > 0);
}

function formatAiPreviewExpiry(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return "Expires soon";
  }
  return `Expires ${date.toLocaleString()}`;
}

function isDocumentsModuleItem(module: BusinessModuleShellItem): boolean {
  const slug = module.slug.toLowerCase();
  const name = module.name.toLowerCase();

  return (
    slug === "documents" ||
    slug.includes("documents") ||
    slug.includes("knowledge") ||
    name.includes("documents") ||
    name.includes("knowledge")
  );
}

const MODULE_PERMISSION_KEYS: Partial<Record<string, StaffPermissionKey>> = {
  "ai-assistant": "ask_ai",
  "ai-studio": "ai_studio",
  analytics: "reports",
  "billing-finance": "payments_bills",
  catalog: "products_stock",
  crm: "customers",
  team: "staff_management",
};

function modulePermissionKey(
  module: BusinessModuleShellItem,
): StaffPermissionKey | null {
  if (isDocumentsModuleItem(module)) {
    return "documents";
  }
  return MODULE_PERMISSION_KEYS[module.slug] ?? null;
}

function moduleFoundationDetails(module: BusinessModuleShellItem): {
  body: string;
  title: string;
  capabilities: string[];
} {
  if (module.slug === "ai-assistant") {
    return {
      title: "AI Business Brain",
      body: "The business brain is ready for future memory, retrieval, tasks, and guided next actions.",
      capabilities: [
        "Ask business questions",
        "Search Client Hub and Products / Stock",
        "Analyze documents and business memory",
        "Voice and multilingual support later",
      ],
    };
  }

  if (module.slug === "ai-studio") {
    return {
      title: "AI Studio workspace",
      body: "Creative tools are prepared for ads, descriptions, campaigns, and media prompts.",
      capabilities: [
        "Ad copy",
        "Product descriptions",
        "Campaign ideas",
        "Image, video, and voice prompts",
      ],
    };
  }

  if (module.slug === "analytics") {
    return {
      title: "Analytics workspace",
      body: "Analytics will use real workspace data when each business area is connected.",
      capabilities: [
        "Sales",
        "Customers",
        "Products",
        "Follow-ups",
        "Inventory",
      ],
    };
  }

  return {
    title: "Module workspace",
    body: "This workspace is prepared for the next connected business surface.",
    capabilities: [module.description],
  };
}


function toneForStatus(
  status: DashboardContextState["status"],
): "good" | "warn" | "neutral" | "error" {
  if (
    status === "authenticated_with_profile" ||
    status === "workspace_verified"
  ) {
    return "good";
  }
  if (status === "error") {
    return "error";
  }
  if (status === "loading") {
    return "neutral";
  }
  return "warn";
}

function Pill({
  children,
  tone = "neutral",
}: {
  children: React.ReactNode;
  tone?: "good" | "warn" | "neutral" | "error";
}) {
  const tones = {
    good: "border-[#d7b56d]/30 bg-[#d7b56d]/10 text-[#f4e5bd]",
    warn: "border-[#ead7a8]/24 bg-[#ead7a8]/8 text-[#ead7a8]",
    neutral: "border-white/[0.08] bg-white/[0.035] text-zinc-400",
    error: "border-rose-300/25 bg-rose-400/10 text-rose-100",
  };

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-1 text-[11px] font-medium capitalize leading-none ${tones[tone]}`}
    >
      {children}
    </span>
  );
}


function Card({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-[1.15rem] border border-white/[0.075] bg-white/[0.026] p-5 shadow-[0_18px_70px_rgba(0,0,0,0.22)] backdrop-blur-xl ${className}`}
    >
      {children}
    </section>
  );
}

function ModuleHero({
  module,
  subtitle,
}: {
  module: BusinessModuleShellItem;
  subtitle: string;
}) {
  return (
    <Card className="relative overflow-hidden bg-black p-6 sm:p-8">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_76%_36%,rgba(143,92,255,0.16),transparent_28%),radial-gradient(circle_at_18%_10%,rgba(215,181,109,0.11),transparent_24%)]" />
      <div className="absolute inset-x-10 top-0 h-px bg-gradient-to-r from-transparent via-[#d7b56d]/50 to-transparent" />
      <div className="relative z-10 grid gap-6 lg:grid-cols-[1fr_260px] lg:items-center">
        <div>
          <div className="flex items-center gap-3">
            <span className="module-logo-shell flex h-10 w-10 items-center justify-center overflow-hidden rounded-xl border border-[#8f5cff]/24 bg-black">
              <img
                alt=""
                className="relative z-10 h-full w-full object-contain p-0.5"
                src="/brand/black-wings-logo.png"
              />
            </span>
            <p className="text-[11px] font-medium uppercase tracking-[0.28em] text-[#d7b56d]">
              {module.area}
            </p>
          </div>
          <h1 className="mt-5 text-4xl font-semibold tracking-[-0.04em] text-[#fff8ec] sm:text-5xl">
            {module.name}
          </h1>
          <p className="mt-4 max-w-2xl text-sm leading-6 text-zinc-400">
            {subtitle}
          </p>
        </div>
        <div className="relative hidden h-40 overflow-hidden rounded-2xl border border-white/[0.08] bg-[#050505] lg:block">
          <div className="absolute inset-0 opacity-[0.18] [background-image:linear-gradient(rgba(255,255,255,0.16)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.16)_1px,transparent_1px)] [background-size:34px_34px] [transform:perspective(420px)_rotateX(58deg)_scale(1.3)] [transform-origin:center_70%]" />
          <div className="absolute left-1/2 top-1/2 flex h-16 w-16 -translate-x-1/2 -translate-y-1/2 items-center justify-center overflow-hidden rounded-2xl border border-[#8f5cff]/24 bg-black shadow-[0_0_60px_rgba(143,92,255,0.18)]">
            <img
              alt=""
              className="h-full w-full object-contain p-0.5"
              src="/brand/black-wings-logo.png"
            />
          </div>
        </div>
      </div>
    </Card>
  );
}

function SafeMessage({
  message,
  title,
  tone,
}: {
  message: string;
  title: string;
  tone: "good" | "warn" | "neutral" | "error";
}) {
  return (
    <div className="rounded-2xl border border-white/[0.07] bg-[#0a0908]/72 p-4">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-[#fff5dc]">{title}</p>
          <p className="mt-2 text-xs leading-5 text-zinc-500">
            {compactServiceMessage(message)}
          </p>
        </div>
        <Pill tone={tone}>status</Pill>
      </div>
    </div>
  );
}

function SignInAction() {
  return (
    <Link
      className="inline-flex rounded-full border border-[#d7b56d]/25 bg-[#d7b56d]/10 px-4 py-2 text-xs font-medium text-[#f6e9c7] transition hover:-translate-y-0.5 hover:bg-[#d7b56d]/14"
      href="/login"
    >
      Sign in to continue
    </Link>
  );
}

function ModuleAccessLoading() {
  return (
    <div className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-white/[0.035] p-6 shadow-[0_32px_120px_rgba(0,0,0,0.32)] sm:p-8">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_78%_18%,rgba(143,92,255,0.18),transparent_30%)]" />
      <div className="relative animate-pulse">
        <div className="h-3 w-36 rounded-full bg-[#8f5cff]/35" />
        <div className="mt-6 h-10 w-full max-w-xl rounded-2xl bg-white/[0.08]" />
        <div className="mt-3 h-10 w-3/4 max-w-md rounded-2xl bg-white/[0.06]" />
        <div className="mt-7 grid gap-3 sm:grid-cols-3">
          {[0, 1, 2].map((item) => (
            <div
              className="h-28 rounded-3xl border border-white/[0.07] bg-black/35"
              key={item}
            />
          ))}
        </div>
      </div>
      <p className="relative mt-6 text-sm text-zinc-500">
        Preparing your workspace...
      </p>
    </div>
  );
}

function ClientHubSetupRequired({
  businessSetupComplete,
  documentsSetupComplete,
  isUnauthenticated,
}: {
  businessSetupComplete: boolean;
  documentsSetupComplete: boolean;
  isUnauthenticated: boolean;
}) {
  const href = isUnauthenticated
    ? "/login"
    : businessSetupComplete
      ? "/business-documents"
      : "/business-profile";
  const label = isUnauthenticated
    ? "Sign in"
    : businessSetupComplete
      ? "Continue Documents Setup"
      : "Complete Business Profile";
  const title = isUnauthenticated
    ? "Sign in to open Client Hub."
    : businessSetupComplete
      ? "Finish knowledge setup to unlock Client Hub."
      : "Complete your business profile to unlock Client Hub.";
  const body = isUnauthenticated
    ? "Client records stay inside your verified workspace."
    : businessSetupComplete
      ? "Client Hub opens after your business documents step is complete."
      : "Black Wings needs your business basics before client records can be safely organized.";

  return (
    <Card className="relative overflow-hidden bg-black p-6 sm:p-8">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_84%_18%,rgba(143,92,255,0.18),transparent_28%),linear-gradient(180deg,#050505_0%,#000_100%)]" />
      <div className="relative z-10 grid gap-8 lg:grid-cols-[0.8fr_1.2fr] lg:items-center">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.28em] text-[#d7b56d]">
            Client Hub Access
          </p>
          <h2 className="mt-4 text-3xl font-semibold tracking-[-0.045em] text-white sm:text-4xl">
            {title}
          </h2>
          <p className="mt-4 max-w-xl text-sm leading-6 text-zinc-400">
            {body}
          </p>
          <Link
            className="mt-7 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
            href={href}
          >
            {label}
          </Link>
        </div>
        <div className="grid gap-3 sm:grid-cols-3">
          <div className="rounded-3xl border border-white/10 bg-white/[0.045] p-5">
            <Pill tone={isUnauthenticated ? "warn" : "good"}>
              {isUnauthenticated ? "Needed" : "Ready"}
            </Pill>
            <p className="mt-5 text-sm font-semibold text-white">Account</p>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/[0.045] p-5">
            <Pill tone={businessSetupComplete ? "good" : "warn"}>
              {businessSetupComplete ? "Ready" : "Needed"}
            </Pill>
            <p className="mt-5 text-sm font-semibold text-white">
              Business Profile
            </p>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/[0.045] p-5">
            <Pill tone={documentsSetupComplete ? "good" : "warn"}>
              {documentsSetupComplete ? "Ready" : "Needed"}
            </Pill>
            <p className="mt-5 text-sm font-semibold text-white">
              Documents Setup
            </p>
          </div>
        </div>
      </div>
    </Card>
  );
}

function ClientHubDashboard({
  clientForm,
  clientFormMode,
  clientListState,
  clientMutationState,
  clientSearch,
  clientStatusFilter,
  clientTypeFilter,
  editingClient,
  isWorkspaceVerified,
  canManageClients,
  onArchiveClient,
  onCancelClientForm,
  onClientFormChange,
  onClientSearchChange,
  onClientStatusFilterChange,
  onClientTypeFilterChange,
  onEditClient,
  onStartCreateClient,
  onSubmitClientForm,
}: {
  clientForm: ClientHubFormState;
  clientFormMode: "closed" | "create" | "edit";
  clientListState:
    | ApiResult<ClientHubClientListResponse>
    | { status: "loading" };
  clientMutationState: MutationState;
  clientSearch: string;
  clientStatusFilter: ClientHubClientStatus | "all";
  clientTypeFilter: ClientHubClientType | "all";
  editingClient: ClientHubClient | null;
  isWorkspaceVerified: boolean;
  canManageClients: boolean;
  onArchiveClient: (client: ClientHubClient) => void;
  onCancelClientForm: () => void;
  onClientFormChange: (nextForm: ClientHubFormState) => void;
  onClientSearchChange: (search: string) => void;
  onClientStatusFilterChange: (status: ClientHubClientStatus | "all") => void;
  onClientTypeFilterChange: (type: ClientHubClientType | "all") => void;
  onEditClient: (client: ClientHubClient) => void;
  onStartCreateClient: () => void;
  onSubmitClientForm: () => void;
}) {
  const isLoading = clientListState.status === "loading";
  const isReady = !isLoading && clientListState.ok;
  const clients = isReady ? clientListState.data.clients : [];
  const isError = !isLoading && !clientListState.ok;
  const canWriteClients = isWorkspaceVerified && isReady && canManageClients;
  const followUpsNeeded = clients.filter(
    (client) => client.follow_up_status === "needed",
  ).length;
  const activeClients = clients.filter((client) => client.status === "active").length;
  const message = isLoading
    ? "Loading Client Hub."
    : isReady
      ? clients.length > 0
        ? "Your workspace relationships are ready."
        : "Add your first client, lead, or customer."
      : clientListState.code === "unauthenticated"
        ? "Sign in before opening Client Hub."
        : clientListState.code === "workspace_selection_required"
          ? "Choose a workspace on the dashboard."
          : compactServiceMessage(clientListState.message);

  return (
    <div className="space-y-6">
      <section className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-black p-6 shadow-[0_28px_90px_rgba(0,0,0,0.45)] sm:p-8">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_78%_16%,rgba(143,92,255,0.26),transparent_30%),radial-gradient(circle_at_12%_0%,rgba(255,245,220,0.08),transparent_26%),linear-gradient(180deg,#070707_0%,#000_100%)]" />
        <div className="absolute inset-x-12 top-0 h-px bg-gradient-to-r from-transparent via-[#8f5cff]/70 to-transparent" />
        <div className="relative z-10 grid gap-8 lg:grid-cols-[1.1fr_0.9fr] lg:items-end">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#d7b56d]">
              Client Hub
            </p>
            <h2 className="mt-4 max-w-3xl text-4xl font-semibold tracking-[-0.055em] text-white sm:text-5xl lg:text-6xl">
              Relationships, follow-ups, and notes in one calm view.
            </h2>
            <p className="mt-5 max-w-2xl text-sm leading-6 text-zinc-400">
              Keep clients, leads, partners, and vendors organized inside your verified workspace.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <button
                className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
                disabled={!canWriteClients}
                onClick={onStartCreateClient}
                type="button"
              >
                Add client
              </button>
              <Pill tone={isReady ? "good" : isError ? "warn" : "neutral"}>
                {isLoading ? "Loading" : isReady ? `${clients.length} records` : "Needs attention"}
              </Pill>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-1">
            {[
              ["Records", isReady ? String(clients.length) : "--"],
              ["Follow-ups", isReady ? String(followUpsNeeded) : "--"],
              ["Active", isReady ? String(activeClients) : "--"],
            ].map(([label, value]) => (
              <div
                className="rounded-3xl border border-white/10 bg-white/[0.045] p-4 backdrop-blur"
                key={label}
              >
                <p className="text-[10px] uppercase tracking-[0.22em] text-zinc-500">
                  {label}
                </p>
                <p className="mt-3 text-2xl font-semibold text-[#fff5dc]">
                  {value}
                </p>
              </div>
            ))}
          </div>
        </div>
        <p className="relative z-10 mt-6 text-xs leading-5 text-zinc-500">
          {message}
        </p>
        {!isWorkspaceVerified && (
          <p className="relative z-10 mt-3 text-xs text-zinc-500">
            Workspace required.
          </p>
        )}
        {!isLoading && !clientListState.ok &&
          clientListState.code === "unauthenticated" && (
            <div className="relative z-10 mt-4">
              <SignInAction />
            </div>
          )}
      </section>

      <section className="rounded-[2rem] border border-white/10 bg-white/[0.04] p-4 shadow-[0_20px_70px_rgba(0,0,0,0.32)] backdrop-blur sm:p-5">
        <div className="grid gap-3 lg:grid-cols-[1fr_180px_180px]">
          <label className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-500">
            Search
            <input
              className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition placeholder:text-zinc-600 focus:border-[#8b5cf6]/70"
              onChange={(event) => onClientSearchChange(event.target.value)}
              placeholder="Name, email, phone, company..."
              value={clientSearch}
            />
          </label>
          <label className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-500">
            Type
            <select
              className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/70"
              onChange={(event) =>
                onClientTypeFilterChange(
                  event.target.value as ClientHubClientType | "all",
                )
              }
              value={clientTypeFilter}
            >
              <option value="all">All types</option>
              {clientHubTypes.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </label>
          <label className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-500">
            Status
            <select
              className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/70"
              onChange={(event) =>
                onClientStatusFilterChange(
                  event.target.value as ClientHubClientStatus | "all",
                )
              }
              value={clientStatusFilter}
            >
              <option value="all">All statuses</option>
              {clientHubStatuses.map((status) => (
                <option key={status} value={status}>
                  {status}
                </option>
              ))}
            </select>
          </label>
        </div>
      </section>

      {clientFormMode !== "closed" && (
        <Card className="relative overflow-hidden bg-white/[0.035] p-6 shadow-[0_24px_80px_rgba(0,0,0,0.28)] sm:p-7">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_88%_0%,rgba(143,92,255,0.12),transparent_28%)]" />
          <div className="relative z-10">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                {clientFormMode === "edit" ? "Edit client" : "New client"}
              </p>
              <h3 className="mt-2 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
                {editingClient?.name ?? "Relationship details"}
              </h3>
            </div>
            <button
              className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-300 transition hover:-translate-y-0.5 hover:border-white/25 hover:text-white"
              onClick={onCancelClientForm}
              type="button"
            >
              Cancel
            </button>
          </div>

          <div className="mt-5 grid gap-4 lg:grid-cols-2">
            <label className="text-xs text-zinc-500">
              Name
              <input
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({ ...clientForm, name: event.target.value })
                }
                placeholder="Client or lead name"
                value={clientForm.name}
              />
            </label>
            <label className="text-xs text-zinc-500">
              Company
              <input
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({ ...clientForm, company: event.target.value })
                }
                placeholder="Optional company"
                value={clientForm.company}
              />
            </label>
            <label className="text-xs text-zinc-500">
              Email
              <input
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({ ...clientForm, email: event.target.value })
                }
                placeholder="Optional email"
                type="email"
                value={clientForm.email}
              />
            </label>
            <label className="text-xs text-zinc-500">
              Phone
              <input
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({ ...clientForm, phone: event.target.value })
                }
                placeholder="Optional phone"
                value={clientForm.phone}
              />
            </label>
            <label className="text-xs text-zinc-500">
              Type
              <select
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({
                    ...clientForm,
                    type: event.target.value as ClientHubClientType,
                  })
                }
                value={clientForm.type}
              >
                {clientHubTypes.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-zinc-500">
              Status
              <select
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({
                    ...clientForm,
                    status: event.target.value as ClientHubClientStatus,
                  })
                }
                value={clientForm.status}
              >
                {clientHubStatuses.map((status) => (
                  <option key={status} value={status}>
                    {status}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-zinc-500">
              Follow-up
              <select
                className="mt-2 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({
                    ...clientForm,
                    follow_up_status: event.target
                      .value as ClientHubFollowUpStatus,
                  })
                }
                value={clientForm.follow_up_status}
              >
                {clientHubFollowUpStatuses.map((status) => (
                  <option key={status} value={status}>
                    {status}
                  </option>
                ))}
              </select>
            </label>
            <label className="text-xs text-zinc-500 lg:col-span-2">
              Notes
              <textarea
                className="mt-2 min-h-28 w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-[#fff5dc] outline-none transition focus:border-[#8b5cf6]/60"
                onChange={(event) =>
                  onClientFormChange({ ...clientForm, notes: event.target.value })
                }
                placeholder="Relationship notes, needs, next steps..."
                value={clientForm.notes}
              />
            </label>
          </div>

          <button
            className="mt-5 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
            disabled={
              clientMutationState.status === "loading" || !clientForm.name.trim()
            }
            onClick={onSubmitClientForm}
            type="button"
          >
            {clientMutationState.status === "loading"
              ? clientMutationState.message
              : clientFormMode === "edit"
                ? "Save client"
                : "Add client"}
          </button>
          </div>
        </Card>
      )}

      {clientMutationState.status !== "idle" && (
        <SafeMessage
          message={clientMutationState.message}
          title={
            clientMutationState.status === "error"
              ? "Client Hub needs attention"
              : "Client Hub update"
          }
          tone={clientMutationState.status === "error" ? "warn" : "good"}
        />
      )}

      <div className="grid gap-4 xl:grid-cols-2">
        {isLoading ? (
          <Card className="border-white/10 bg-white/[0.035]">
            <SafeMessage
              message="Loading workspace clients."
              title="Loading Client Hub"
              tone="neutral"
            />
          </Card>
        ) : isReady && clients.length === 0 ? (
          <Card className="border-white/10 bg-white/[0.035] p-8">
            <p className="text-[10px] font-semibold uppercase tracking-[0.28em] text-[#d7b56d]">
              Empty view
            </p>
            <h3 className="mt-3 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
              Add your first relationship.
            </h3>
            <p className="mt-3 max-w-xl text-sm leading-6 text-zinc-500">
              Create a client, lead, partner, or vendor record to start building your Client Hub.
            </p>
            <button
              className="mt-6 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
              disabled={!canWriteClients}
              onClick={onStartCreateClient}
              type="button"
            >
              Add client
            </button>
          </Card>
        ) : isReady ? (
          clients.map((client) => (
            <Card
              className="group relative overflow-hidden border-white/10 bg-white/[0.035] p-5 transition hover:-translate-y-1 hover:border-[#8f5cff]/40 hover:bg-white/[0.055]"
              key={client.id}
            >
              <div className="pointer-events-none absolute inset-x-6 top-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent opacity-0 transition group-hover:opacity-100" />
              <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-xl font-semibold tracking-[-0.035em] text-[#fff5dc]">
                    {client.name}
                  </p>
                  <p className="mt-1 text-xs text-zinc-500">
                    {[client.company, client.email, client.phone]
                      .filter(Boolean)
                      .join(" · ") || "No contact details yet"}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Pill tone="neutral">{client.type}</Pill>
                  <Pill tone={client.follow_up_status === "needed" ? "warn" : "good"}>
                    {client.follow_up_status}
                  </Pill>
                </div>
              </div>
              {client.notes && (
                <p className="mt-5 rounded-2xl border border-white/10 bg-black/35 p-4 text-xs leading-5 text-zinc-400">
                  {client.notes}
                </p>
              )}
              {canManageClients && (
                <div className="mt-5 flex flex-wrap gap-2 border-t border-white/10 pt-4">
                  <button
                    className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-300 transition hover:-translate-y-0.5 hover:border-white/25 hover:text-white"
                    onClick={() => onEditClient(client)}
                    type="button"
                  >
                    Edit
                  </button>
                  <button
                    className="rounded-full border border-red-400/20 px-4 py-2 text-xs font-semibold text-red-100 transition hover:-translate-y-0.5 hover:border-red-300/40"
                    onClick={() => onArchiveClient(client)}
                    type="button"
                  >
                    Archive
                  </button>
                </div>
              )}
            </Card>
          ))
        ) : (
          <Card className="border-white/10 bg-white/[0.035]">
            <SafeMessage
              message={compactServiceMessage(clientListState.message)}
              title="Client Hub unavailable"
              tone="warn"
            />
          </Card>
        )}
      </div>
    </div>
  );
}
function CatalogDashboard({
  catalogState,
  categoryForm,
  categoryFormMode,
  categoryListState,
  categoryMutationState,
  editingCategory,
  editingProduct,
  isWorkspaceVerified,
  canManageCatalog,
  mutationState,
  onCancelCategoryForm,
  onCancelProductForm,
  onCategoryFormChange,
  onDeleteCategory,
  onDeleteProduct,
  onEditCategory,
  onEditProduct,
  onProductCategoryFilterChange,
  onProductFormChange,
  onProductSearchChange,
  onProductStatusFilterChange,
  onStartCreateCategory,
  onStartCreateProduct,
  onSubmitCategoryForm,
  onSubmitProductForm,
  productCategoryFilter,
  productListState,
  productForm,
  productFormMode,
  productSearch,
  productStatusFilter,
}: {
  catalogState: ApiResult<CatalogFoundationResponse> | { status: "loading" };
  categoryForm: CategoryFormState;
  categoryFormMode: "closed" | "create" | "edit";
  categoryListState:
    | ApiResult<CatalogCategoryListResponse>
    | { status: "loading" };
  categoryMutationState: MutationState;
  editingCategory: CatalogCategorySummary | null;
  editingProduct: CatalogProductSummary | null;
  isWorkspaceVerified: boolean;
  canManageCatalog: boolean;
  mutationState: MutationState;
  onCancelCategoryForm: () => void;
  onCancelProductForm: () => void;
  onCategoryFormChange: (nextForm: CategoryFormState) => void;
  onDeleteCategory: (category: CatalogCategorySummary) => void;
  onDeleteProduct: (product: CatalogProductSummary) => void;
  onEditCategory: (category: CatalogCategorySummary) => void;
  onEditProduct: (product: CatalogProductSummary) => void;
  onProductCategoryFilterChange: (categoryId: string) => void;
  onProductFormChange: (nextForm: ProductFormState) => void;
  onProductSearchChange: (search: string) => void;
  onProductStatusFilterChange: (status: string) => void;
  onStartCreateCategory: () => void;
  onStartCreateProduct: () => void;
  onSubmitCategoryForm: () => void;
  onSubmitProductForm: () => void;
  productCategoryFilter: string;
  productListState:
    | ApiResult<CatalogProductListResponse>
    | { status: "loading" };
  productForm: ProductFormState;
  productFormMode: "closed" | "create" | "edit";
  productSearch: string;
  productStatusFilter: string;
}) {
  const isLoading = catalogState.status === "loading";
  const isReady = !isLoading && catalogState.ok;
  const productsReady =
    productListState.status !== "loading" && productListState.ok;
  const categoriesReady =
    categoryListState.status !== "loading" && categoryListState.ok;
  const products = productsReady ? productListState.data.products : [];
  const categories = categoriesReady ? categoryListState.data.categories : [];
  const canWrite = isWorkspaceVerified && isReady && canManageCatalog;
  const lowStockCount = products.filter(
    (product) => stockBadge(product).label === "Low stock",
  ).length;
  const outOfStockCount = products.filter(
    (product) => stockBadge(product).label === "Out of stock",
  ).length;
  const activeProductCount = products.filter(
    (product) => product.status === "active",
  ).length;
  const message = isLoading
    ? "Loading Products / Stock."
    : isReady
      ? "Products, categories, pricing, and stock are ready."
      : catalogState.code === "unauthenticated"
        ? "Sign in before opening Products / Stock."
        : catalogState.code === "workspace_selection_required"
          ? "Choose a workspace on the dashboard."
          : compactServiceMessage(catalogState.message);

  return (
    <div className="space-y-6">
      <section className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-black p-6 shadow-[0_28px_90px_rgba(0,0,0,0.45)] sm:p-8">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_78%_18%,rgba(143,92,255,0.24),transparent_30%),radial-gradient(circle_at_14%_0%,rgba(215,181,109,0.09),transparent_26%),linear-gradient(180deg,#070707_0%,#000_100%)]" />
        <div className="absolute inset-x-12 top-0 h-px bg-gradient-to-r from-transparent via-[#8f5cff]/70 to-transparent" />
        <div className="relative z-10 grid gap-8 lg:grid-cols-[1.05fr_0.95fr] lg:items-end">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.32em] text-[#d7b56d]">
              Products / Stock
            </p>
            <h2 className="mt-4 max-w-3xl text-4xl font-semibold tracking-[-0.055em] text-white sm:text-5xl lg:text-6xl">
              Manage your products, prices, and stock in one place.
            </h2>
            <p className="mt-5 max-w-2xl text-sm leading-6 text-zinc-400">
              Add products, set prices, and track stock easily.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              <button
                className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
                disabled={!canWrite || mutationState.status === "loading"}
                onClick={onStartCreateProduct}
                type="button"
              >
                Add Product
              </button>
              <Pill tone={isReady ? "good" : isLoading ? "neutral" : "warn"}>
                {isLoading ? "Loading" : isReady ? `${products.length} products` : "Low stock"}
              </Pill>
            </div>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <InventoryMetric label="Total products" value={products.length} note="Total products" />
            <InventoryMetric label="Active products" value={activeProductCount} note="Active products" />
            <InventoryMetric label="Low stock" value={lowStockCount} note="Low stock" />
            <InventoryMetric label="Out of stock" value={outOfStockCount} note="Out of stock" />
          </div>
        </div>
        <p className="relative z-10 mt-6 text-xs leading-5 text-zinc-500">{message}</p>
        {!isLoading && !catalogState.ok && catalogState.code === "unauthenticated" && (
          <div className="relative z-10 mt-4">
            <SignInAction />
          </div>
        )}
      </section>

      <Card className="border-white/10 bg-white/[0.035] p-5 shadow-[0_20px_70px_rgba(0,0,0,0.32)]">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
              Products
            </p>
            <h3 className="mt-2 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
              Product List
            </h3>
            <p className="mt-2 text-xs leading-5 text-zinc-500">
              Search and manage your products.
            </p>
          </div>
          <div className="grid gap-3 lg:grid-cols-[220px_180px_160px_auto] lg:items-center">
            <input
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
              onChange={(event) => onProductSearchChange(event.target.value)}
              placeholder="Search products"
              value={productSearch}
            />
            <select
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
              onChange={(event) => onProductCategoryFilterChange(event.target.value)}
              value={productCategoryFilter}
            >
              <option value="all">All categories</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
            <select
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
              onChange={(event) => onProductStatusFilterChange(event.target.value)}
              value={productStatusFilter}
            >
              <option value="all">All status</option>
              <option value="active">Active</option>
              <option value="draft">Not active</option>
              <option value="archived">Archived</option>
            </select>
            <button
              className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
              disabled={!canWrite || mutationState.status === "loading"}
              onClick={onStartCreateProduct}
              type="button"
            >
              Add Product
            </button>
          </div>
        </div>

        <MutationNotice state={mutationState} />

        {productFormMode !== "closed" && (
          <ProductInventoryForm
            categories={categories}
            editingProduct={editingProduct}
            form={productForm}
            formMode={productFormMode}
            mutationState={mutationState}
            onCancel={onCancelProductForm}
            onChange={onProductFormChange}
            onSubmit={onSubmitProductForm}
          />
        )}

        <div className="mt-5">
          {productListState.status === "loading" ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message="Loading workspace inventory."
                title="Loading products"
                tone="neutral"
              />
            </Card>
          ) : !productListState.ok ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message={compactServiceMessage(productListState.message)}
                title="Product list unavailable"
                tone="warn"
              />
            </Card>
          ) : products.length === 0 ? (
            <Card className="border-white/10 bg-black/35 p-8">
              <p className="text-[10px] font-semibold uppercase tracking-[0.28em] text-[#d7b56d]">
                No products yet
              </p>
              <h3 className="mt-3 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
                Add your first product.
              </h3>
              <p className="mt-3 max-w-xl text-sm leading-6 text-zinc-500">
                Create a product or service with pricing and stock details to start using Products / Stock.
              </p>
              <button
                className="mt-6 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
                disabled={!canWrite || mutationState.status === "loading"}
                onClick={onStartCreateProduct}
                type="button"
              >
                Add Product
              </button>
            </Card>
          ) : (
            <div className="grid gap-4 xl:grid-cols-2">
              {products.map((product) => (
                <ProductInventoryRow
                  canManage={canManageCatalog}
                  key={product.id}
                  onDelete={onDeleteProduct}
                  onEdit={onEditProduct}
                  product={product}
                />
              ))}
            </div>
          )}
        </div>
      </Card>

      <Card className="border-white/10 bg-white/[0.035] p-5 shadow-[0_20px_70px_rgba(0,0,0,0.32)]">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
              Categories
            </p>
            <h3 className="mt-2 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
              Category management
            </h3>
            <p className="mt-2 text-xs leading-5 text-zinc-500">
              Group products for cleaner inventory views and filtering.
            </p>
          </div>
          <button
            className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
            disabled={!canWrite || categoryMutationState.status === "loading"}
            onClick={onStartCreateCategory}
            type="button"
          >
            Add category
          </button>
        </div>

        <MutationNotice state={categoryMutationState} />

        {categoryFormMode !== "closed" && (
          <CategoryInventoryForm
            editingCategory={editingCategory}
            form={categoryForm}
            formMode={categoryFormMode}
            mutationState={categoryMutationState}
            onCancel={onCancelCategoryForm}
            onChange={onCategoryFormChange}
            onSubmit={onSubmitCategoryForm}
          />
        )}

        <div className="mt-5 grid gap-3 md:grid-cols-2">
          {categoryListState.status === "loading" ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message="Loading category groups."
                title="Loading categories"
                tone="neutral"
              />
            </Card>
          ) : !categoryListState.ok ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message={compactServiceMessage(categoryListState.message)}
                title="Categories unavailable"
                tone="warn"
              />
            </Card>
          ) : categories.length === 0 ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message="Create a category to group products for search and filtering."
                title="No categories yet"
                tone="neutral"
              />
            </Card>
          ) : (
            categories.map((category) => (
              <div
                className="rounded-3xl border border-white/[0.08] bg-black/35 p-5 transition hover:-translate-y-1 hover:border-[#8f5cff]/40 hover:bg-white/[0.045]"
                key={category.id}
              >
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-sm font-medium text-[#fff5dc]">
                      {category.name}
                    </p>
                    <p className="mt-1 text-xs text-zinc-500">
                      {category.slug} / {category.status}
                    </p>
                    {category.description && (
                      <p className="mt-2 text-xs leading-5 text-zinc-500">
                        {category.description}
                      </p>
                    )}
                  </div>
                  {canManageCatalog && (
                  <div className="flex gap-2">
                    <button
                      className="rounded-full border border-white/10 px-3 py-1.5 text-xs text-zinc-300 transition hover:border-[#8f5cff]/50 hover:text-white"
                      onClick={() => onEditCategory(category)}
                      type="button"
                    >
                      Edit
                    </button>
                    <button
                      className="rounded-full border border-rose-300/20 px-3 py-1.5 text-xs text-rose-100 transition hover:bg-rose-400/10"
                      onClick={() => onDeleteCategory(category)}
                      type="button"
                    >
                      Delete
                    </button>
                  </div>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      </Card>
    </div>
  );
}

function InventoryMetric({
  label,
  note,
  value,
}: {
  label: string;
  note: string;
  value: number;
}) {
  return (
    <div className="rounded-3xl border border-white/10 bg-white/[0.045] p-4 backdrop-blur">
      <p className="text-[10px] uppercase tracking-[0.22em] text-zinc-500">
        {label}
      </p>
      <p className="mt-3 text-2xl font-semibold text-[#fff5dc]">{value}</p>
      <p className="mt-2 text-xs text-zinc-500">{note}</p>
    </div>
  );
}

function MutationNotice({ state }: { state: MutationState }) {
  if (state.status === "idle") {
    return null;
  }

  return (
    <p
      className={`mt-4 rounded-2xl border px-4 py-3 text-xs ${
        state.status === "error"
          ? "border-rose-300/25 bg-rose-400/10 text-rose-100"
          : state.status === "success"
            ? "border-[#d7b56d]/30 bg-[#d7b56d]/10 text-[#f4e5bd]"
            : "border-white/[0.08] bg-white/[0.035] text-zinc-400"
      }`}
    >
      {state.message}
    </p>
  );
}

function ProductInventoryForm({
  categories,
  editingProduct,
  form,
  formMode,
  mutationState,
  onCancel,
  onChange,
  onSubmit,
}: {
  categories: CatalogCategorySummary[];
  editingProduct: CatalogProductSummary | null;
  form: ProductFormState;
  formMode: "create" | "edit";
  mutationState: MutationState;
  onCancel: () => void;
  onChange: (nextForm: ProductFormState) => void;
  onSubmit: () => void;
}) {
  return (
    <div className="mt-5 rounded-[1.75rem] border border-white/[0.08] bg-black/45 p-5 shadow-[0_20px_70px_rgba(0,0,0,0.26)]">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
            {formMode === "create" ? "Add Product" : "Edit Product"}
          </p>
          <h3 className="mt-2 text-xl font-semibold tracking-[-0.035em] text-[#fff5dc]">
            {formMode === "create"
              ? "Add product"
              : `Edit ${editingProduct?.name ?? "product"}`}
          </h3>
          <p className="mt-1 text-xs text-zinc-500">
            Enter product details, price, and stock.
          </p>
        </div>
        <button
          className="text-xs text-zinc-500 transition hover:text-white"
          onClick={onCancel}
          type="button"
        >
          Cancel
        </button>
      </div>

      <div className="mt-4 grid gap-3 md:grid-cols-2">
        <CatalogTextInput
          label="Name"
          onChange={(value) =>
            onChange({
              ...form,
              name: value,
              slug: form.slug ? form.slug : slugifyProductName(value),
            })
          }
          value={form.name}
        />
        <CatalogTextInput
          label="Short name optional"
          onChange={(value) => onChange({ ...form, slug: value })}
          value={form.slug}
        />
        <CatalogTextInput
          label="Product code optional"
          onChange={(value) => onChange({ ...form, sku: value })}
          value={form.sku}
        />
        <label className="space-y-2 text-xs text-zinc-400">
          <span>Unit</span>
          <select
            className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
            onChange={(event) => onChange({ ...form, unit: event.target.value })}
            value={normalizeProductUnit(form.unit)}
          >
            {productUnitOptions.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </label>
        <div className="grid gap-3 sm:grid-cols-2">
          <CatalogSelect
            label="Product type"
            onChange={(value) => onChange({ ...form, type: value })}
            options={["product", "service", "bundle", "digital"]}
            value={form.type}
          />
          <CatalogSelect
            label="Status"
            onChange={(value) => onChange({ ...form, status: value })}
            options={["draft", "active", "archived"]}
            value={form.status}
          />
        </div>
        <label className="space-y-2 text-xs text-zinc-400">
          <span>Category</span>
          <select
            className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
            onChange={(event) =>
              onChange({
                ...form,
                category_ids: event.target.value ? [event.target.value] : [],
              })
            }
            value={form.category_ids[0] ?? ""}
          >
            <option value="">No category selected</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </label>
        <div className="grid gap-3 sm:grid-cols-2">
          <label className="space-y-2 text-xs text-zinc-400">
            <span>Price</span>
            <input
              className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
              inputMode="decimal"
              onChange={(event) => onChange({ ...form, price: event.target.value })}
              value={form.price}
            />
            <span className="block text-[11px] text-zinc-500">
              Price per selected unit
            </span>
          </label>
          <CatalogTextInput
            label="Currency"
            onChange={(value) =>
              onChange({ ...form, currency: value.toUpperCase() })
            }
            value={form.currency}
          />
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <CatalogTextInput
            inputMode="decimal"
            label="Stock quantity"
            onChange={(value) => onChange({ ...form, stock_quantity: value })}
            value={form.stock_quantity}
          />
          <CatalogTextInput
            inputMode="decimal"
            label="Low-stock threshold"
            onChange={(value) =>
              onChange({ ...form, low_stock_threshold: value })
            }
            value={form.low_stock_threshold}
          />
        </div>
        <CatalogTextarea
          label="Description optional"
          onChange={(value) => onChange({ ...form, description: value })}
          value={form.description}
        />
      </div>
      <button
        className="mt-4 rounded-full bg-[#8f5cff] px-5 py-3 text-xs font-semibold text-white transition hover:-translate-y-0.5 hover:bg-[#9d73ff] disabled:cursor-not-allowed disabled:opacity-50"
        disabled={
          mutationState.status === "loading" ||
          !form.name.trim() ||
          !form.slug.trim()
        }
        onClick={onSubmit}
        type="button"
      >
        {mutationState.status === "loading"
          ? "Saving..."
          : formMode === "create"
            ? "Add Product"
            : "Save Product"}
      </button>
    </div>
  );
}

function ProductInventoryRow({
  canManage,
  onDelete,
  onEdit,
  product,
}: {
  canManage: boolean;
  onDelete: (product: CatalogProductSummary) => void;
  onEdit: (product: CatalogProductSummary) => void;
  product: CatalogProductSummary;
}) {
  const badge = stockBadge(product);

  return (
    <Card className="group relative overflow-hidden border-white/10 bg-black/35 p-5 transition hover:-translate-y-1 hover:border-[#8f5cff]/40 hover:bg-white/[0.045]">
      <div className="pointer-events-none absolute inset-x-6 top-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent opacity-0 transition group-hover:opacity-100" />
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xl font-semibold tracking-[-0.035em] text-[#fff5dc]">
            {product.name}
          </p>
          <p className="mt-1 text-xs text-zinc-500">
            {product.type} / {productStatusLabel(product.status)}
            {product.sku ? ` / ${product.sku}` : ""}
          </p>
        </div>
        <Pill tone={badge.tone}>{badge.label}</Pill>
      </div>
      {product.description && (
        <p className="mt-5 rounded-2xl border border-white/10 bg-black/35 p-4 text-xs leading-5 text-zinc-400">
          {product.description}
        </p>
      )}
      <div className="mt-5 grid gap-3 sm:grid-cols-3">
        <div className="rounded-2xl border border-white/[0.08] bg-white/[0.035] p-3">
          <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
            Category
          </p>
          <p className="mt-2 text-xs font-semibold text-zinc-300">
          {product.category_names.length
            ? product.category_names.join(", ")
              : "No category selected"}
          </p>
        </div>
        <div className="rounded-2xl border border-white/[0.08] bg-white/[0.035] p-3">
          <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
            Price
          </p>
          <p className="mt-2 text-xs font-semibold text-zinc-300">
            {product.price
              ? `${product.currency ?? "USD"} ${product.price} per ${productUnitLabel(product.unit)}`
              : "No price"}
          </p>
        </div>
        <div className="rounded-2xl border border-white/[0.08] bg-white/[0.035] p-3">
          <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
            Stock
          </p>
          <p className="mt-2 text-xs font-semibold text-zinc-300">
            {product.stock_quantity ?? "0"} {productUnitLabel(product.unit)}
          </p>
        </div>
      </div>
      {canManage && (
      <div className="mt-5 flex gap-2 border-t border-white/10 pt-4">
        <button
          className="rounded-full border border-white/10 px-3 py-1.5 text-xs text-zinc-300 transition hover:border-[#8f5cff]/50 hover:text-white"
          onClick={() => onEdit(product)}
          type="button"
        >
          Edit
        </button>
        <button
          className="rounded-full border border-rose-300/20 px-3 py-1.5 text-xs text-rose-100 transition hover:bg-rose-400/10"
          onClick={() => onDelete(product)}
          type="button"
        >
          Delete
        </button>
      </div>
      )}
    </Card>
  );
}

function CategoryInventoryForm({
  editingCategory,
  form,
  formMode,
  mutationState,
  onCancel,
  onChange,
  onSubmit,
}: {
  editingCategory: CatalogCategorySummary | null;
  form: CategoryFormState;
  formMode: "create" | "edit";
  mutationState: MutationState;
  onCancel: () => void;
  onChange: (nextForm: CategoryFormState) => void;
  onSubmit: () => void;
}) {
  return (
    <div className="mt-5 rounded-[1.75rem] border border-white/[0.08] bg-black/45 p-5 shadow-[0_20px_70px_rgba(0,0,0,0.26)]">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
            {formMode === "create" ? "New category" : "Edit category"}
          </p>
          <h3 className="mt-2 text-xl font-semibold tracking-[-0.035em] text-[#fff5dc]">
            {formMode === "create"
              ? "Add category"
              : `Edit ${editingCategory?.name ?? "category"}`}
          </h3>
        </div>
        <button
          className="text-xs text-zinc-500 transition hover:text-white"
          onClick={onCancel}
          type="button"
        >
          Cancel
        </button>
      </div>
      <div className="mt-4 grid gap-3 md:grid-cols-2">
        <CatalogTextInput
          label="Name"
          onChange={(value) =>
            onChange({
              ...form,
              name: value,
              slug: form.slug ? form.slug : slugifyProductName(value),
            })
          }
          value={form.name}
        />
        <CatalogTextInput
          label="Short name optional"
          onChange={(value) => onChange({ ...form, slug: value })}
          value={form.slug}
        />
        <CatalogSelect
          label="Status"
          onChange={(value) => onChange({ ...form, status: value })}
          options={["active", "draft", "archived"]}
          value={form.status}
        />
        <CatalogTextarea
          label="Description optional"
          onChange={(value) => onChange({ ...form, description: value })}
          value={form.description}
        />
      </div>
      <button
        className="mt-4 rounded-full bg-[#8f5cff] px-5 py-3 text-xs font-semibold text-white transition hover:-translate-y-0.5 hover:bg-[#9d73ff] disabled:cursor-not-allowed disabled:opacity-50"
        disabled={
          mutationState.status === "loading" ||
          !form.name.trim() ||
          !form.slug.trim()
        }
        onClick={onSubmit}
        type="button"
      >
        {mutationState.status === "loading"
          ? "Saving..."
          : formMode === "create"
            ? "Create category"
            : "Save category"}
      </button>
    </div>
  );
}

function CatalogTextInput({
  inputMode,
  label,
  onChange,
  value,
}: {
  inputMode?: "decimal";
  label: string;
  onChange: (value: string) => void;
  value: string;
}) {
  return (
    <label className="space-y-2 text-xs text-zinc-400">
      <span>{label}</span>
      <input
        className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
        inputMode={inputMode}
        onChange={(event) => onChange(event.target.value)}
        value={value}
      />
    </label>
  );
}

function CatalogSelect({
  label,
  onChange,
  options,
  value,
}: {
  label: string;
  onChange: (value: string) => void;
  options: string[];
  value: string;
}) {
  return (
    <label className="space-y-2 text-xs text-zinc-400">
      <span>{label}</span>
      <select
        className="w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm capitalize text-white outline-none transition focus:border-[#8f5cff]/70"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      >
        {options.map((option) => (
          <option key={option} value={option}>
            {option === "draft" ? "Not active" : option}
          </option>
        ))}
      </select>
    </label>
  );
}

function CatalogTextarea({
  label,
  onChange,
  value,
}: {
  label: string;
  onChange: (value: string) => void;
  value: string;
}) {
  return (
    <label className="space-y-2 text-xs text-zinc-400 md:col-span-2">
      <span>{label}</span>
      <textarea
        className="min-h-20 w-full rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      />
    </label>
  );
}


function AiBrainActionPreviewCard({
  messageIndex,
  onCancel,
  onConfirm,
  preview,
  resultMessage,
  state,
}: {
  messageIndex: number;
  onCancel: (messageIndex: number) => void;
  onConfirm: (messageIndex: number, actionPlanId: string) => void;
  preview: AiBrainActionPreview;
  resultMessage?: string;
  state?: AiBrainMessage["actionPreviewState"];
}) {
  const details = aiPreviewPayloadEntries(preview.payload);
  const canConfirm =
    preview.status === "pending" &&
    preview.missing_details.length === 0 &&
    state !== "cancelled" &&
    state !== "confirmed";

  return (
    <div className="mt-4 rounded-2xl border border-[#8f5cff]/25 bg-[#8f5cff]/10 p-4 shadow-[0_14px_45px_rgba(0,0,0,0.22)]">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-sm font-semibold text-white">AI Action Preview</p>
          <p className="mt-1 text-xs leading-5 text-zinc-400">
            Review this before confirming. No business record will be changed in this phase.
          </p>
        </div>
        <Pill tone={preview.confirmation_level === "strong" ? "warn" : "neutral"}>
          {formatAiConfirmationLevel(preview.confirmation_level)}
        </Pill>
      </div>

      <div className="mt-4 space-y-3">
        <div className="rounded-2xl border border-white/10 bg-black/30 p-3">
          <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
            Summary
          </p>
          <p className="mt-2 text-sm font-medium text-[#fff5dc]">
            {preview.summary}
          </p>
        </div>
        <div className="grid gap-3 sm:grid-cols-2">
          <div className="rounded-2xl border border-white/10 bg-black/25 p-3">
            <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
              Action
            </p>
            <p className="mt-2 text-xs font-semibold text-zinc-300">
              {formatAiActionLabel(preview.action_type)}
            </p>
          </div>
          <div className="rounded-2xl border border-white/10 bg-black/25 p-3">
            <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
              Expiry
            </p>
            <p className="mt-2 text-xs font-semibold text-zinc-300">
              {formatAiPreviewExpiry(preview.expires_at)}
            </p>
          </div>
        </div>
        {details.length > 0 && (
          <div className="rounded-2xl border border-white/10 bg-black/25 p-3">
            <p className="text-[10px] uppercase tracking-[0.2em] text-zinc-600">
              Details
            </p>
            <div className="mt-3 grid gap-2 sm:grid-cols-2">
              {details.map(([label, value]) => (
                <div key={label} className="rounded-xl bg-white/[0.04] px-3 py-2">
                  <p className="text-[10px] text-zinc-500">{label}</p>
                  <p className="mt-1 text-xs font-semibold text-zinc-200">
                    {value}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {preview.confirmation_level === "strong" && canConfirm && (
        <p className="mt-3 rounded-2xl border border-[#d7b56d]/25 bg-[#d7b56d]/10 px-3 py-2 text-xs text-[#f8df9a]">
          Please review carefully before confirming.
        </p>
      )}

      {resultMessage && (
        <p
          className={`mt-3 rounded-2xl border px-3 py-2 text-xs ${
            state === "error"
              ? "border-rose-300/30 bg-rose-500/10 text-rose-100"
              : "border-emerald-300/20 bg-emerald-400/10 text-emerald-100"
          }`}
        >
          {resultMessage}
        </p>
      )}

      {canConfirm && (
        <div className="mt-4 flex flex-wrap gap-2">
          <button
            className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
            disabled={state === "confirming"}
            onClick={() => onConfirm(messageIndex, preview.id)}
            type="button"
          >
            {state === "confirming" ? "Confirming..." : "Confirm"}
          </button>
          <button
            className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-300 transition hover:border-[#8f5cff]/50 hover:text-white"
            disabled={state === "confirming"}
            onClick={() => onCancel(messageIndex)}
            type="button"
          >
            Cancel
          </button>
        </div>
      )}
    </div>
  );
}


function AiBrainDashboard({
  businessSetup,
  chatInput,
  chatMessages,
  chatState,
  documentListState,
  isWorkspaceVerified,
  onCancelAction,
  onChatInputChange,
  onConfirmAction,
  onSubmitMessage,
}: {
  businessSetup: BusinessSetupState;
  chatInput: string;
  chatMessages: AiBrainMessage[];
  chatState: MutationState;
  documentListState: ApiResult<BusinessDocumentListResponse> | { status: "loading" };
  isWorkspaceVerified: boolean;
  onCancelAction: (messageIndex: number) => void;
  onChatInputChange: (value: string) => void;
  onConfirmAction: (messageIndex: number, actionPlanId: string) => void;
  onSubmitMessage: (event: FormEvent<HTMLFormElement>) => void;
}) {
  void businessSetup;
  void documentListState;
  void isWorkspaceVerified;

  const suggestions = [
    "Tell me about my business",
    "What is my latest product?",
    "Summarize my documents",
    "How can I improve sales?",
    "What should I focus on today?",
  ];
  const recentUserMessages = chatMessages
    .filter((message) => message.role === "user")
    .slice(-4)
    .reverse();

  return (
    <div className="mx-auto grid min-h-[calc(100vh-160px)] max-w-7xl gap-5 xl:grid-cols-[minmax(0,1fr)_300px]">
      <Card className="relative flex min-h-[calc(100vh-190px)] flex-col overflow-hidden p-5 sm:p-6">
          <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_50%_0%,rgba(143,92,255,0.12),transparent_30%)]" />
          <div className="relative flex min-h-0 flex-1 flex-col">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
              <div>
                <p className="text-2xl font-semibold tracking-[-0.035em] text-[#fff5dc]">
                  Ask AI
                </p>
                <p className="mt-2 text-xs leading-5 text-zinc-500">
                  Ask anything about your business.
                </p>
              </div>
              <Pill tone={chatState.status === "error" ? "error" : "neutral"}>
                {chatState.status === "loading" ? "Thinking" : "Ready"}
              </Pill>
            </div>

            <div className="mt-5 flex flex-wrap gap-2">
              {suggestions.map((suggestion) => (
                <button
                  className="rounded-full border border-white/10 bg-white/[0.035] px-3 py-2 text-xs font-medium text-zinc-300 transition hover:-translate-y-0.5 hover:border-[#8f5cff]/60 hover:text-white"
                  key={suggestion}
                  onClick={() => onChatInputChange(suggestion)}
                  type="button"
                >
                  {suggestion}
                </button>
              ))}
            </div>

            <div className="mt-6 min-h-[360px] flex-1 space-y-4 overflow-y-auto rounded-3xl border border-white/10 bg-black/55 p-4 shadow-[inset_0_1px_0_rgba(255,255,255,0.04)]">
              {chatMessages.length === 0 ? (
                <div className="flex min-h-[330px] flex-col justify-center rounded-2xl border border-dashed border-white/10 p-6 text-center">
                  <p className="text-sm font-semibold text-white">
                    Start by asking something about your business.
                  </p>
                </div>
              ) : (
                chatMessages.map((message, index) => (
                  <div
                    className={`rounded-2xl border p-4 text-sm leading-6 ${
                      message.role === "user"
                        ? "ml-auto max-w-[88%] border-[#8f5cff]/35 bg-[#8f5cff]/10 text-[#f4edff]"
                        : "mr-auto max-w-[92%] border-white/10 bg-white/[0.04] text-zinc-200"
                    }`}
                    key={`${message.role}-${index}`}
                  >
                    {message.content}
                    {message.role === "assistant" && message.actionPreview && (
                      <AiBrainActionPreviewCard
                        messageIndex={index}
                        onCancel={onCancelAction}
                        onConfirm={onConfirmAction}
                        preview={message.actionPreview}
                        resultMessage={message.actionResultMessage}
                        state={message.actionPreviewState}
                      />
                    )}
                  </div>
                ))
              )}
            </div>

            {chatState.status === "error" && (
              <p className="mt-4 rounded-2xl border border-rose-300/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
                {chatState.message}
              </p>
            )}

            <form className="mt-4 flex flex-col gap-3 sm:flex-row" onSubmit={onSubmitMessage}>
              <input
                className="min-h-12 flex-1 rounded-full border border-white/10 bg-black/60 px-5 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
                onChange={(event) => onChatInputChange(event.target.value)}
                placeholder="Ask about your business, products, customers, stock, or documents..."
                value={chatInput}
              />
              <button
                className="rounded-full bg-white px-6 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={chatState.status === "loading" || !chatInput.trim()}
                type="submit"
              >
                {chatState.status === "loading" ? "Sending" : "Send"}
              </button>
            </form>
          </div>
      </Card>

      <Card className="relative overflow-hidden p-5">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_50%_0%,rgba(215,181,109,0.08),transparent_28%)]" />
        <div className="relative">
          <div className="flex items-center justify-between gap-3">
            <div>
              <p className="text-sm font-semibold text-[#fff5dc]">Chat history</p>
              <p className="mt-1 text-xs text-zinc-500">This session only</p>
            </div>
            <Pill tone="neutral">Local</Pill>
          </div>

          <div className="mt-5 space-y-3">
            <button
              className="w-full rounded-2xl border border-[#8f5cff]/35 bg-[#8f5cff]/10 px-4 py-3 text-left text-sm font-medium text-white"
              type="button"
            >
              Current chat
            </button>
            {recentUserMessages.length > 0 ? (
              recentUserMessages.map((message, index) => (
                <button
                  className="w-full truncate rounded-2xl border border-white/10 bg-black/35 px-4 py-3 text-left text-sm text-zinc-300 transition hover:border-[#8f5cff]/40 hover:text-white"
                  key={`${message.content}-${index}`}
                  onClick={() => onChatInputChange(message.content)}
                  type="button"
                >
                  {message.content}
                </button>
              ))
            ) : (
              ["Business summary", "Product questions", "Sales ideas"].map((item) => (
                <div
                  className="rounded-2xl border border-white/10 bg-black/30 px-4 py-3 text-sm text-zinc-500"
                  key={item}
                >
                  {item}
                </div>
              ))
            )}
          </div>
        </div>
      </Card>
    </div>
  );
}

function StudioField({
  children,
  label,
}: {
  children: React.ReactNode;
  label: string;
}) {
  return (
    <label className="block space-y-2 text-xs font-semibold text-zinc-400">
      <span>{label}</span>
      {children}
    </label>
  );
}

function studioInputClass() {
  return "w-full rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70";
}

function studioOutputTitle(message: StudioChatMessage): string {
  if (message.generationType === "image") {
    return message.status === "provider_unavailable"
      ? "Image prompt ready"
      : "Image output";
  }
  if (message.generationType === "voice") {
    return message.status === "provider_unavailable"
      ? "Voiceover script ready"
      : "Voice output";
  }
  if (message.generationType === "video") {
    return message.status === "provider_unavailable"
      ? "Video plan ready"
      : "Video output";
  }
  return "Generated content";
}

function studioProviderNotice(message: StudioChatMessage): string | null {
  if (message.providerMessage) {
    return message.providerMessage;
  }
  if (message.status !== "provider_unavailable") {
    return null;
  }
  if (message.generationType === "image" || message.generationType === "voice" || message.generationType === "video") {
    return "Media generator is not connected yet. Use this prompt/script with an image, video, or voice tool.";
  }
  return null;
}

function studioMediaUrl(message: StudioChatMessage): string | null {
  return message.mediaUrl ?? message.outputFileUrl ?? null;
}

function studioPreviewUrl(message: StudioChatMessage): string | null {
  return message.previewUrl ?? message.outputPreviewUrl ?? studioMediaUrl(message);
}

function studioDownloadUrl(message: StudioChatMessage): string | null {
  return message.downloadUrl ?? studioMediaUrl(message);
}

function studioImageActionLabel(action?: string | null): string {
  const match = studioImageActions.find((item) => item.value === action);
  return match?.label ?? "Image Generator";
}

function hasCallToAction(content: string): boolean {
  const normalized = content.toLowerCase();
  return ["call", "order", "book", "visit", "contact", "message", "buy", "try", "shop", "send"].some((word) =>
    normalized.includes(word),
  );
}

function studioChecklist(message: StudioChatMessage) {
  return [
    { label: "Clear message", complete: message.content.trim().length > 20 },
    { label: "Call to action included", complete: hasCallToAction(message.content) },
    { label: "Platform ready", complete: true },
    { label: "No fake claims", complete: true },
    {
      label: "Missing details shown",
      complete: (message.missingDetails ?? []).length === 0,
    },
  ];
}

function downloadTextFile(content: string, filename: string) {
  if (typeof window === "undefined") {
    return;
  }
  const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
  const url = window.URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  window.URL.revokeObjectURL(url);
}

function studioActionSet(generationType?: StudioChatMessage["generationType"]) {
  if (generationType === "image") {
    return [
      ["Copy Prompt", "copy"],
      ["Regenerate", "Regenerate this image prompt."],
      ["Improve Prompt", "Improve this image prompt."],
      ["Change Style", "Change the visual style of this image prompt."],
      ["Change Size", "Suggest a different aspect ratio and size for this image prompt."],
    ];
  }
  if (generationType === "voice") {
    return [
      ["Copy Script", "copy"],
      ["Regenerate", "Regenerate this voiceover script."],
      ["Change Tone", "Change the tone of this voiceover script."],
      ["Shorter Script", "Make this voiceover script shorter."],
    ];
  }
  if (generationType === "video") {
    return [
      ["Copy Script", "copy"],
      ["Regenerate", "Regenerate this video plan."],
      ["Shorter Version", "Make this video plan shorter."],
      ["Better Hook", "Create a better hook for this video."],
      ["Better CTA", "Create a better call-to-action for this video."],
    ];
  }
  return [
    ["Copy", "copy"],
    ["Regenerate", "Regenerate with a fresh version."],
    ["Improve", "Improve this content and make it more effective."],
    ["Make Shorter", "Make this content shorter."],
    ["Make Simple", "make_more_simple"],
    ["Make Professional", "Make this content more professional."],
    ["Make Persuasive", "Make this content more persuasive without fake claims."],
    ["Make Local", "Make this content more local-business friendly."],
    ["3 Variations", "create_3_variations"],
    ["5 Headlines", "create_5_headlines"],
    ["Better CTA", "create_cta_options"],
    ["Translate", "translate"],
    ["Change Tone", "change_tone"],
  ];
}

function assetTypeLabel(type: AiAssetType): string {
  return {
    campaign: "Campaign",
    document: "Document",
    image: "Image",
    other: "Other",
    video: "Video",
    voice: "Voice",
  }[type];
}

function assetStatusLabel(status: AiAssetStatus): string {
  return status.charAt(0).toUpperCase() + status.slice(1);
}

function assetMediaUrl(asset: AiAssetSummary): string | null {
  return asset.media_url ?? asset.download_url ?? null;
}

function assetPreviewUrl(asset: AiAssetSummary): string | null {
  return asset.preview_url ?? asset.media_url ?? null;
}

function assetFromStudioMessage(message: StudioChatMessage): AiAssetWritePayload {
  const assetType: AiAssetType =
    message.generationType === "image" ||
    message.generationType === "voice" ||
    message.generationType === "video"
      ? message.generationType
      : message.content.toLowerCase().includes("campaign")
        ? "campaign"
        : "other";
  const name =
    message.generationType === "image"
      ? "AI image asset"
      : message.generationType === "voice"
        ? "AI voice asset"
        : message.generationType === "video"
          ? "AI video asset"
          : "AI Studio output";

  return {
    asset_type: assetType,
    name,
    prompt: message.mediaPrompt ?? message.content.slice(0, 8000),
    content_text: message.content,
    description: studioOutputTitle(message),
    folder: assetType === "campaign" ? "Campaigns" : "AI Studio",
    tags: [assetTypeLabel(assetType), "AI Studio"],
    status: "active",
    engine: message.generationType ?? "content",
    provider: message.providerName ?? null,
    platform: null,
    aspect_ratio: message.aspectRatio ?? null,
    media_url: studioMediaUrl(message),
    preview_url: studioPreviewUrl(message),
    download_url: studioDownloadUrl(message),
    generation_time_seconds: message.generationTime ?? null,
    metadata: {
      image_action: message.imageAction ?? null,
      image_style: message.imageStyle ?? null,
      layout_notes: message.layoutNotes ?? null,
      media_status: message.mediaStatus ?? null,
      provider_message: message.providerMessage ?? null,
      safety_note: message.safetyNote ?? null,
    },
  };
}

function AiAssetLibraryPanel({
  assetFilter,
  assetListState,
  assetMutationState,
  assetSearch,
  assetSort,
  assetViewMode,
  onArchive,
  onCopyPrompt,
  onCreateVariation,
  onDelete,
  onDuplicate,
  onOpenInStudio,
  onRegenerate,
  onRename,
  onRestore,
  onSearchChange,
  onSelectAsset,
  onSetFilter,
  onSetSort,
  onSetViewMode,
  onToggleFavorite,
  selectedAsset,
}: {
  assetFilter: AiAssetFilter;
  assetListState: ApiResult<AiAssetListResponse> | { status: "loading" };
  assetMutationState: MutationState;
  assetSearch: string;
  assetSort: AiAssetSort;
  assetViewMode: AiAssetViewMode;
  onArchive: (asset: AiAssetSummary) => void;
  onCopyPrompt: (asset: AiAssetSummary) => void;
  onCreateVariation: (asset: AiAssetSummary) => void;
  onDelete: (asset: AiAssetSummary) => void;
  onDuplicate: (asset: AiAssetSummary) => void;
  onOpenInStudio: (asset: AiAssetSummary) => void;
  onRegenerate: (asset: AiAssetSummary) => void;
  onRename: (asset: AiAssetSummary) => void;
  onRestore: (asset: AiAssetSummary) => void;
  onSearchChange: (value: string) => void;
  onSelectAsset: (asset: AiAssetSummary) => void;
  onSetFilter: (filter: AiAssetFilter) => void;
  onSetSort: (sort: AiAssetSort) => void;
  onSetViewMode: (mode: AiAssetViewMode) => void;
  onToggleFavorite: (asset: AiAssetSummary) => void;
  selectedAsset: AiAssetSummary | null;
}) {
  const assets = assetListState.status === "loading" || !assetListState.ok ? [] : assetListState.data.assets;
  const filters: Array<[AiAssetFilter, string]> = [
    ["all", "All"],
    ["image", "Images"],
    ["voice", "Voice"],
    ["video", "Video"],
    ["document", "Documents"],
    ["campaign", "Campaigns"],
    ["favorites", "Favorites"],
    ["recent", "Recent"],
    ["today", "Today"],
    ["week", "This Week"],
  ];
  const sorts: Array<[AiAssetSort, string]> = [
    ["newest", "Newest"],
    ["oldest", "Oldest"],
    ["az", "A-Z"],
    ["type", "Type"],
    ["size", "Size"],
  ];

  return (
    <div className="rounded-3xl border border-white/10 bg-white/[0.03] p-4 lg:col-span-2">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
        <div>
          <p className="text-sm font-semibold text-white">Asset Library</p>
          <p className="mt-1 max-w-2xl text-xs leading-5 text-zinc-500">
            Store, search, preview, and manage AI Studio assets for this workspace.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            className={`rounded-full px-3 py-1.5 text-[11px] font-semibold ${assetViewMode === "grid" ? "bg-white text-black" : "border border-white/10 text-zinc-300"}`}
            onClick={() => onSetViewMode("grid")}
            type="button"
          >
            Grid
          </button>
          <button
            className={`rounded-full px-3 py-1.5 text-[11px] font-semibold ${assetViewMode === "list" ? "bg-white text-black" : "border border-white/10 text-zinc-300"}`}
            onClick={() => onSetViewMode("list")}
            type="button"
          >
            List
          </button>
        </div>
      </div>

      <div className="mt-4 grid gap-3 lg:grid-cols-[1fr_auto]">
        <input
          className="rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-white outline-none placeholder:text-zinc-600 focus:border-[#8f5cff]/60"
          onChange={(event) => onSearchChange(event.target.value)}
          placeholder="Search by name, prompt, campaign, folder, or tags..."
          value={assetSearch}
        />
        <select
          className="rounded-2xl border border-white/10 bg-black/45 px-4 py-3 text-sm text-white outline-none"
          onChange={(event) => onSetSort(event.target.value as AiAssetSort)}
          value={assetSort}
        >
          {sorts.map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        {filters.map(([value, label]) => (
          <button
            className={`rounded-full px-3 py-1.5 text-[11px] font-semibold transition ${
              assetFilter === value
                ? "bg-white text-black"
                : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:border-[#8f5cff]/40"
            }`}
            key={value}
            onClick={() => onSetFilter(value)}
            type="button"
          >
            {label}
          </button>
        ))}
      </div>

      <MutationNotice state={assetMutationState} />

      <div className="mt-5 grid gap-4 xl:grid-cols-[1fr_360px]">
        <div>
          {assetListState.status === "loading" ? (
            <p className="rounded-3xl border border-white/10 bg-black/35 p-5 text-sm text-zinc-400">
              Loading asset library.
            </p>
          ) : !assetListState.ok ? (
            <p className="rounded-3xl border border-rose-300/25 bg-rose-400/10 p-5 text-sm text-rose-100">
              {compactServiceMessage(assetListState.message)}
            </p>
          ) : assets.length === 0 ? (
            <p className="rounded-3xl border border-dashed border-white/10 bg-black/25 p-5 text-sm text-zinc-500">
              No assets found. Save an AI Studio output to start building your library.
            </p>
          ) : (
            <div className={assetViewMode === "grid" ? "grid gap-3 md:grid-cols-2" : "space-y-3"}>
              {assets.map((asset) => (
                <button
                  className={`w-full rounded-3xl border p-4 text-left transition hover:-translate-y-0.5 hover:border-[#8f5cff]/45 ${
                    selectedAsset?.id === asset.id
                      ? "border-[#8f5cff]/55 bg-[#8f5cff]/10"
                      : "border-white/10 bg-black/35"
                  }`}
                  key={asset.id}
                  onClick={() => onSelectAsset(asset)}
                  type="button"
                >
                  {asset.asset_type === "image" && assetPreviewUrl(asset) && (
                    <img
                      alt={asset.name}
                      className="mb-3 h-36 w-full rounded-2xl object-cover"
                      src={assetPreviewUrl(asset) || ""}
                    />
                  )}
                  {asset.asset_type === "voice" && assetMediaUrl(asset) && (
                    <audio className="mb-3 w-full" controls src={assetMediaUrl(asset) || ""} />
                  )}
                  {asset.asset_type === "video" && assetMediaUrl(asset) && (
                    <video className="mb-3 max-h-40 w-full rounded-2xl" controls src={assetMediaUrl(asset) || ""} />
                  )}
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="text-sm font-semibold text-white">{asset.name}</p>
                      <p className="mt-1 text-xs text-zinc-500">
                        {assetTypeLabel(asset.asset_type)} / {asset.folder || "No folder"} / {assetStatusLabel(asset.status)}
                      </p>
                    </div>
                    <span className="text-lg text-[#d7b56d]">{asset.is_favorite ? "*" : ""}</span>
                  </div>
                  <p className="mt-3 line-clamp-2 text-xs leading-5 text-zinc-500">
                    {asset.prompt || asset.content_text || asset.description || "No prompt saved."}
                  </p>
                  {asset.tags.length > 0 && (
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {asset.tags.slice(0, 4).map((tag) => (
                        <span className="rounded-full border border-white/10 px-2 py-1 text-[10px] text-zinc-400" key={tag}>
                          {tag}
                        </span>
                      ))}
                    </div>
                  )}
                </button>
              ))}
            </div>
          )}
        </div>

        <aside className="rounded-3xl border border-white/10 bg-black/35 p-4">
          {!selectedAsset ? (
            <p className="text-sm text-zinc-500">Select an asset to preview details and actions.</p>
          ) : (
            <div>
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-sm font-semibold text-white">{selectedAsset.name}</p>
                  <p className="mt-1 text-xs text-zinc-500">{assetTypeLabel(selectedAsset.asset_type)}</p>
                </div>
                <button
                  className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-300"
                  onClick={() => onToggleFavorite(selectedAsset)}
                  type="button"
                >
                  {selectedAsset.is_favorite ? "Unfavorite" : "Favorite"}
                </button>
              </div>

              <div className="mt-4 space-y-3 text-xs">
                {[
                  ["Prompt", selectedAsset.prompt],
                  ["Engine Used", selectedAsset.engine],
                  ["Platform", selectedAsset.platform],
                  ["Aspect Ratio", selectedAsset.aspect_ratio],
                  ["Duration", selectedAsset.duration_seconds ? `${selectedAsset.duration_seconds}s` : null],
                  ["Size", selectedAsset.size_bytes ? formatFileSize(selectedAsset.size_bytes) : null],
                  ["Status", assetStatusLabel(selectedAsset.status)],
                  ["Creator", selectedAsset.created_by],
                  ["Workspace", selectedAsset.workspace_id],
                ].map(([label, value]) => (
                  <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3" key={label}>
                    <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-zinc-600">{label}</p>
                    <p className="mt-1 break-words text-zinc-300">{value || "Not set"}</p>
                  </div>
                ))}
              </div>

              <div className="mt-4 flex flex-wrap gap-2">
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onRename(selectedAsset)} type="button">Rename</button>
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onDuplicate(selectedAsset)} type="button">Duplicate</button>
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onCopyPrompt(selectedAsset)} type="button">Copy Prompt</button>
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onRegenerate(selectedAsset)} type="button">Regenerate</button>
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onCreateVariation(selectedAsset)} type="button">Create Variation</button>
                <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onOpenInStudio(selectedAsset)} type="button">Open In AI Studio</button>
                {selectedAsset.status === "archived" || selectedAsset.deleted_at ? (
                  <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onRestore(selectedAsset)} type="button">Restore</button>
                ) : (
                  <button className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" onClick={() => onArchive(selectedAsset)} type="button">Archive</button>
                )}
                <button className="rounded-full border border-rose-300/25 px-3 py-1.5 text-[11px] font-semibold text-rose-100" onClick={() => onDelete(selectedAsset)} type="button">Delete</button>
                <button className="cursor-not-allowed rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-600" disabled type="button">Share Link Later</button>
                {assetMediaUrl(selectedAsset) && (
                  <a className="rounded-full border border-white/10 px-3 py-1.5 text-[11px] font-semibold text-zinc-200" href={assetMediaUrl(selectedAsset) || ""} rel="noreferrer" target="_blank">Download</a>
                )}
              </div>
            </div>
          )}
        </aside>
      </div>
    </div>
  );
}

function AiStudioDashboard({
  activeCategory,
  assetFilter,
  assetListState,
  assetMutationState,
  assetSearch,
  assetSort,
  assetViewMode,
  businessSetup,
  brandVoice,
  campaignMode,
  canManageStudio,
  form,
  messages,
  mutationState,
  onAudienceSelect,
  onCommandChange,
  onCampaignModeChange,
  onCategoryChange,
  onCopyOutput,
  onDeleteSavedOutput,
  onDownloadOutput,
  onFormChange,
  onGenerateCommand,
  onSelectContentType,
  onProductSelect,
  onRenameSavedOutput,
  onSaveOutput,
  onSelectTemplate,
  onStudioAction,
  onToolsOpenChange,
  recentOutputs,
  savedOutputs,
  selectedContentType,
  selectedTemplate,
  command,
  generationType,
  advancedOpen,
  onAdvancedOpenChange,
  onArchiveAsset,
  onAssetSearchChange,
  onBrandVoiceChange,
  onCopyAssetPrompt,
  onCreateAssetVariation,
  onDeleteAsset,
  onDuplicateAsset,
  onGenerationTypeChange,
  onOpenAssetInStudio,
  onRegenerateAsset,
  onRenameAsset,
  onRestoreAsset,
  onSelectAsset,
  onSetAssetFilter,
  onSetAssetSort,
  onSetAssetViewMode,
  onToggleAssetFavorite,
  productListState,
  selectedAsset,
  toolsOpen,
}: {
  advancedOpen: boolean;
  activeCategory: StudioCategory;
  assetFilter: AiAssetFilter;
  assetListState: ApiResult<AiAssetListResponse> | { status: "loading" };
  assetMutationState: MutationState;
  assetSearch: string;
  assetSort: AiAssetSort;
  assetViewMode: AiAssetViewMode;
  brandVoice: StudioBrandVoiceState;
  businessSetup: WorkspaceSetupSummary | null;
  campaignMode: boolean;
  canManageStudio: boolean;
  command: string;
  form: StudioFormState;
  generationType: StudioGenerationType;
  messages: StudioChatMessage[];
  mutationState: MutationState;
  onAudienceSelect: (audience: string) => void;
  onBrandVoiceChange: (brandVoice: StudioBrandVoiceState) => void;
  onCampaignModeChange: (enabled: boolean) => void;
  onCategoryChange: (category: StudioCategory) => void;
  onCommandChange: (command: string) => void;
  onCopyOutput: () => void;
  onDeleteSavedOutput: (id: string) => void;
  onDownloadOutput: (content: string) => void;
  onAdvancedOpenChange: (open: boolean) => void;
  onArchiveAsset: (asset: AiAssetSummary) => void;
  onAssetSearchChange: (value: string) => void;
  onFormChange: (form: StudioFormState) => void;
  onCopyAssetPrompt: (asset: AiAssetSummary) => void;
  onCreateAssetVariation: (asset: AiAssetSummary) => void;
  onDeleteAsset: (asset: AiAssetSummary) => void;
  onDuplicateAsset: (asset: AiAssetSummary) => void;
  onGenerationTypeChange: (generationType: StudioGenerationType) => void;
  onGenerateCommand: (event: FormEvent<HTMLFormElement>) => void;
  onOpenAssetInStudio: (asset: AiAssetSummary) => void;
  onProductSelect: (product: CatalogProductSummary) => void;
  onRegenerateAsset: (asset: AiAssetSummary) => void;
  onRenameSavedOutput: (id: string) => void;
  onRenameAsset: (asset: AiAssetSummary) => void;
  onRestoreAsset: (asset: AiAssetSummary) => void;
  onSaveOutput: (message?: StudioChatMessage) => void;
  onSelectAsset: (asset: AiAssetSummary) => void;
  onSelectContentType: (contentType: StudioContentType) => void;
  onSelectTemplate: (template: string) => void;
  onSetAssetFilter: (filter: AiAssetFilter) => void;
  onSetAssetSort: (sort: AiAssetSort) => void;
  onSetAssetViewMode: (mode: AiAssetViewMode) => void;
  onStudioAction: (instruction: string) => void;
  onToolsOpenChange: (open: boolean) => void;
  onToggleAssetFavorite: (asset: AiAssetSummary) => void;
  productListState:
    | { status: "loading" }
    | ApiResult<CatalogProductListResponse>;
  recentOutputs: StudioOutput[];
  savedOutputs: StudioSavedOutput[];
  selectedAsset: AiAssetSummary | null;
  selectedContentType: StudioContentType;
  selectedTemplate: string | null;
  toolsOpen: boolean;
}) {
  const labels = studioCopy();
  const filteredContentTypes = studioContentTypes.filter(
    (contentType) => contentType.category === activeCategory,
  );
  const missingDetails = [
    !form.productOrService.trim() ? "Product/service name missing" : null,
    !form.audience.trim() ? "Target customer missing" : null,
    !form.offerDetails.trim() ? "Offer details missing" : null,
    !form.platform.trim() ? "Platform missing" : null,
  ].filter(Boolean);
  const isGenerating = mutationState.status === "loading";

  return (
    <section className="mx-auto max-w-6xl">
      <Card className="relative flex min-h-[calc(100vh-13rem)] flex-col overflow-hidden p-0">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_75%_0%,rgba(143,92,255,0.2),transparent_32%),radial-gradient(circle_at_10%_20%,rgba(215,181,109,0.08),transparent_28%)]" />
        <div className="relative border-b border-white/10 p-5 sm:p-6">
          <p className="text-[11px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
            AI Studio
          </p>
          <h1 className="mt-2 text-2xl font-semibold tracking-[-0.04em] text-[#fff8ec]">
            AI Studio
          </h1>
          <p className="mt-2 text-sm leading-6 text-zinc-400">
            Give a command and AI will create ads, posts, messages, scripts, poster text, or customer replies.
          </p>
        </div>

        <div className="relative flex min-h-[430px] flex-1 flex-col">
          <div className="flex-1 space-y-4 overflow-y-auto p-5 sm:p-6">
            <div className="max-w-[82%] rounded-[1.5rem] border border-white/10 bg-white/[0.045] p-4 text-sm leading-6 text-zinc-200">
              Hi, I am AI Studio. Tell me what to create — an ad, WhatsApp message, caption, poster text, video script, or customer reply.
            </div>

            {messages.map((message) => (
              <div
                className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
                key={message.id}
              >
                <div
                  className={`max-w-[88%] whitespace-pre-wrap rounded-[1.5rem] border p-4 text-sm leading-7 ${
                    message.role === "user"
                      ? "border-[#8f5cff]/40 bg-[#8f5cff]/16 text-white"
                      : "border-white/10 bg-black/35 text-zinc-100"
                  }`}
                >
                  {message.role === "assistant" && (
                    <div className="mb-3 flex flex-wrap items-center gap-2">
                      <Pill tone={message.status === "provider_unavailable" ? "warn" : "good"}>
                        {studioOutputTitle(message)}
                      </Pill>
                      {message.status !== "provider_unavailable" && studioProviderNotice(message) && (
                        <span className="text-xs text-zinc-500">
                          {studioProviderNotice(message)}
                        </span>
                      )}
                    </div>
                  )}
                  {message.role === "assistant" && message.generationType === "image" && studioMediaUrl(message) && (
                    <img
                      alt="AI Studio generated visual"
                      className="mb-4 max-h-[360px] w-full rounded-2xl border border-white/10 object-cover"
                      src={studioPreviewUrl(message) || ""}
                    />
                  )}
                  {message.role === "assistant" && message.generationType === "voice" && studioMediaUrl(message) && (
                    <audio className="mb-4 w-full" controls src={studioMediaUrl(message) || ""} />
                  )}
                  {message.role === "assistant" && message.generationType === "video" && studioMediaUrl(message) && (
                    <video className="mb-4 max-h-[360px] w-full rounded-2xl border border-white/10" controls src={studioMediaUrl(message) || ""} />
                  )}
                  {message.role === "assistant" &&
                    message.status === "provider_unavailable" &&
                    (message.generationType === "image" ||
                      message.generationType === "voice" ||
                      message.generationType === "video") && (
                      <div className="mb-4 rounded-2xl border border-[#d7b56d]/20 bg-[#d7b56d]/8 p-3 text-xs leading-5 text-[#fff0bd]">
                        {studioProviderNotice(message)}
                      </div>
                    )}
                  {message.role === "assistant" && message.estimatedWaitMessage && (
                    <p className="mb-3 text-xs text-zinc-500">
                      {message.estimatedWaitMessage}
                    </p>
                  )}
                  {message.role === "assistant" && message.generationType === "image" && (
                    <div className="mb-4 grid gap-2 text-xs leading-5 text-zinc-400 sm:grid-cols-2">
                      <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3">
                        <span className="text-zinc-500">Image Type</span>
                        <p className="mt-1 font-semibold text-zinc-200">{studioImageActionLabel(message.imageAction)}</p>
                      </div>
                      <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3">
                        <span className="text-zinc-500">Aspect Ratio</span>
                        <p className="mt-1 font-semibold text-zinc-200">{message.aspectRatio || "Auto"}</p>
                      </div>
                      <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3">
                        <span className="text-zinc-500">Image Style</span>
                        <p className="mt-1 font-semibold text-zinc-200">{message.imageStyle || "Auto"}</p>
                      </div>
                      <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3">
                        <span className="text-zinc-500">Text to Include</span>
                        <p className="mt-1 font-semibold text-zinc-200">{message.textToInclude || "None"}</p>
                      </div>
                      {message.layoutNotes && (
                        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3 sm:col-span-2">
                          <span className="text-zinc-500">Layout Notes</span>
                          <p className="mt-1 text-zinc-200">{message.layoutNotes}</p>
                        </div>
                      )}
                      {message.negativePrompt && (
                        <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3 sm:col-span-2">
                          <span className="text-zinc-500">Negative Prompt</span>
                          <p className="mt-1 text-zinc-200">{message.negativePrompt}</p>
                        </div>
                      )}
                    </div>
                  )}
                  {message.content}
                  {message.role === "assistant" && (
                    <div className="mt-4 space-y-4 border-t border-white/10 pt-4">
                      <div className="grid gap-2 sm:grid-cols-2">
                        {studioChecklist(message).map((item) => (
                          <div
                            className="flex items-center gap-2 rounded-2xl border border-white/10 bg-white/[0.03] px-3 py-2 text-[11px] text-zinc-300"
                            key={item.label}
                          >
                            <span
                              className={`h-1.5 w-1.5 rounded-full ${
                                item.complete ? "bg-[#8f5cff]" : "bg-[#d7b56d]"
                              }`}
                            />
                            {item.label}
                          </div>
                        ))}
                      </div>
                      {(message.missingDetails ?? []).length > 0 && (
                        <p className="text-xs text-zinc-500">
                          Missing details: {(message.missingDetails ?? []).join(", ")}
                        </p>
                      )}
                      <div className="flex flex-wrap gap-2">
                        {studioActionSet(message.generationType).map(([label, instruction]) => (
                          <button
                            className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                            disabled={!canManageStudio && instruction !== "copy"}
                            key={label}
                            onClick={() =>
                              instruction === "copy"
                                ? onCopyOutput()
                                : onStudioAction(instruction)
                            }
                            type="button"
                          >
                            {label}
                          </button>
                        ))}
                        <button
                          className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                          disabled={!canManageStudio}
                          onClick={() => onSaveOutput(message)}
                          type="button"
                        >
                          Save
                        </button>
                        <button
                          className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                          onClick={() => onDownloadOutput(message.content)}
                          type="button"
                        >
                          Download TXT
                        </button>
                        {(message.generationType === "image" || message.generationType === "video") && studioMediaUrl(message) && (
                          <a
                            className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                            href={studioMediaUrl(message) || ""}
                            rel="noreferrer"
                            target="_blank"
                          >
                            Open Full Size
                          </a>
                        )}
                        {studioDownloadUrl(message) && (
                          <a
                            className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                            href={studioDownloadUrl(message) || ""}
                            rel="noreferrer"
                            target="_blank"
                          >
                            {message.generationType === "image"
                              ? "Download Image"
                              : message.generationType === "video"
                                ? "Download Video"
                                : message.generationType === "voice"
                                  ? "Download Audio"
                                  : "Download Media"}
                          </a>
                        )}
                        <button
                          className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                          onClick={() => void navigator.clipboard?.writeText(message.content)}
                          type="button"
                        >
                          Copy as WhatsApp
                        </button>
                        <button
                          className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200 transition hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                          onClick={() => void navigator.clipboard?.writeText(message.content)}
                          type="button"
                        >
                          Copy as Instagram Caption
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {isGenerating && (
              <div className="max-w-[78%] animate-pulse rounded-[1.5rem] border border-white/10 bg-white/[0.04] p-4 text-sm text-zinc-400">
                Creating your content...
              </div>
            )}

            {mutationState.status === "error" && (
              <div className="rounded-3xl border border-[#ffb4b4]/25 bg-[#ffb4b4]/10 p-4 text-sm text-[#ffd6d6]">
                {mutationState.message || "Could not create content. Please try again."}
              </div>
            )}
          </div>

          <div className="border-t border-white/10 bg-black/35 p-4 sm:p-5">
            <div className="mb-3 flex flex-wrap gap-2">
              {(["auto", "text", "image", "voice", "video"] as StudioGenerationType[]).map((mode) => (
                <button
                  className={`rounded-full px-3 py-1.5 text-[11px] font-semibold capitalize transition ${
                    generationType === mode
                      ? "bg-white text-black"
                      : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:border-[#8f5cff]/40 hover:bg-[#8f5cff]/12"
                  }`}
                  key={mode}
                  onClick={() => onGenerationTypeChange(mode)}
                  type="button"
                >
                  {mode}
                </button>
              ))}
            </div>
            <form className="flex flex-col gap-3 sm:flex-row" onSubmit={onGenerateCommand}>
              <textarea
                className="min-h-[58px] flex-1 resize-none rounded-[1.25rem] border border-white/10 bg-black/55 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
                disabled={!canManageStudio}
                onChange={(event) => onCommandChange(event.target.value)}
                placeholder="Example: Create a WhatsApp ad for fresh chicken..."
                value={command}
              />
              <button
                className="rounded-full bg-white px-6 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-60"
                disabled={!canManageStudio || isGenerating || !command.trim()}
                type="submit"
              >
                {isGenerating ? "Creating..." : "Generate"}
              </button>
            </form>
            {!canManageStudio && (
              <p className="mt-3 rounded-2xl border border-[#d7b56d]/20 bg-[#d7b56d]/8 px-4 py-3 text-xs text-[#fff0bd]">
                You can view AI Studio, but creating or saving content needs owner approval.
              </p>
            )}

            <button
              className="mt-3 text-xs font-semibold text-[#d7b56d] transition hover:text-[#fff0bd]"
              onClick={() => onAdvancedOpenChange(!advancedOpen)}
              type="button"
            >
              {advancedOpen ? "Hide More Details" : "More Details"}
            </button>
            <button
              className="ml-4 mt-3 text-xs font-semibold text-[#d7b56d] transition hover:text-[#fff0bd]"
              onClick={() => onToolsOpenChange(!toolsOpen)}
              type="button"
            >
              {toolsOpen ? "Hide Tools" : "Tools"}
            </button>
          </div>
        </div>

        {toolsOpen && (
          <div className="relative border-t border-white/10 bg-black/45 p-5 sm:p-6">
            <div className="grid gap-4 lg:grid-cols-[1fr_1fr]">
              <AiAssetLibraryPanel
                assetFilter={assetFilter}
                assetListState={assetListState}
                assetMutationState={assetMutationState}
                assetSearch={assetSearch}
                assetSort={assetSort}
                assetViewMode={assetViewMode}
                onArchive={onArchiveAsset}
                onCopyPrompt={onCopyAssetPrompt}
                onCreateVariation={onCreateAssetVariation}
                onDelete={onDeleteAsset}
                onDuplicate={onDuplicateAsset}
                onOpenInStudio={onOpenAssetInStudio}
                onRegenerate={onRegenerateAsset}
                onRename={onRenameAsset}
                onRestore={onRestoreAsset}
                onSearchChange={onAssetSearchChange}
                onSelectAsset={onSelectAsset}
                onSetFilter={onSetAssetFilter}
                onSetSort={onSetAssetSort}
                onSetViewMode={onSetAssetViewMode}
                onToggleFavorite={onToggleAssetFavorite}
                selectedAsset={selectedAsset}
              />

              <div className="rounded-3xl border border-white/10 bg-white/[0.03] p-4">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-semibold text-white">Templates</p>
                    <p className="mt-1 text-xs text-zinc-500">Pick a starting point for the command.</p>
                  </div>
                  {selectedTemplate && <Pill tone="good">{selectedTemplate}</Pill>}
                </div>
                <div className="mt-4 flex flex-wrap gap-2">
                  {studioTemplates.map((template) => (
                    <button
                      className={`rounded-full px-3 py-1.5 text-[11px] font-semibold transition ${
                        selectedTemplate === template
                          ? "bg-white text-black"
                          : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:border-[#8f5cff]/40"
                      }`}
                      key={template}
                      onClick={() => onSelectTemplate(template)}
                      type="button"
                    >
                      {template}
                    </button>
                  ))}
                </div>
              </div>

              <div className="rounded-3xl border border-white/10 bg-white/[0.03] p-4">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-semibold text-white">Saved Outputs</p>
                    <p className="mt-1 text-xs text-zinc-500">Saved in this session.</p>
                  </div>
                  <button
                    className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-200"
                    disabled={!canManageStudio}
                    onClick={() => onSaveOutput()}
                    type="button"
                  >
                    Save current
                  </button>
                </div>
                <div className="mt-4 space-y-2">
                  {savedOutputs.length === 0 ? (
                    <p className="rounded-2xl border border-dashed border-white/10 p-3 text-xs text-zinc-500">
                      No saved outputs yet.
                    </p>
                  ) : (
                    savedOutputs.map((output) => (
                      <div
                        className="rounded-2xl border border-white/10 bg-black/25 p-3"
                        key={output.id}
                      >
                        <p className="text-sm font-semibold text-white">{output.title}</p>
                        <p className="mt-1 line-clamp-2 text-xs leading-5 text-zinc-500">
                          {output.content}
                        </p>
                        <div className="mt-3 flex flex-wrap gap-2">
                          <button className="text-xs font-semibold text-[#d7b56d]" onClick={() => void navigator.clipboard?.writeText(output.content)} type="button">Copy</button>
                          {canManageStudio && (
                            <button className="text-xs font-semibold text-zinc-300" onClick={() => onRenameSavedOutput(output.id)} type="button">Rename</button>
                          )}
                          <button className="text-xs font-semibold text-zinc-300" onClick={() => onDownloadOutput(output.content)} type="button">Download TXT</button>
                          {canManageStudio && (
                            <button className="text-xs font-semibold text-[#ffb4b4]" onClick={() => onDeleteSavedOutput(output.id)} type="button">Delete</button>
                          )}
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>

              <div className="rounded-3xl border border-white/10 bg-white/[0.03] p-4">
                <p className="text-sm font-semibold text-white">Brand Voice</p>
                <p className="mt-1 text-xs text-zinc-500">Optional style guidance for this session.</p>
                <div className="mt-4 grid gap-3 sm:grid-cols-2">
                  <StudioField label="Brand style">
                    <select
                      className={studioInputClass()}
                      onChange={(event) =>
                        onBrandVoiceChange({ ...brandVoice, brandStyle: event.target.value })
                      }
                      value={brandVoice.brandStyle}
                    >
                      {studioBrandStyles.map((style) => (
                        <option key={style} value={style}>{style}</option>
                      ))}
                    </select>
                  </StudioField>
                  <StudioField label="Business tone">
                    <input
                      className={studioInputClass()}
                      onChange={(event) =>
                        onBrandVoiceChange({ ...brandVoice, businessTone: event.target.value })
                      }
                      placeholder="Warm, direct, trustworthy..."
                      value={brandVoice.businessTone}
                    />
                  </StudioField>
                  <StudioField label="Words to use">
                    <input
                      className={studioInputClass()}
                      onChange={(event) =>
                        onBrandVoiceChange({ ...brandVoice, wordsToUse: event.target.value })
                      }
                      placeholder="Fresh, reliable, premium..."
                      value={brandVoice.wordsToUse}
                    />
                  </StudioField>
                  <StudioField label="Words to avoid">
                    <input
                      className={studioInputClass()}
                      onChange={(event) =>
                        onBrandVoiceChange({ ...brandVoice, wordsToAvoid: event.target.value })
                      }
                      placeholder="Fake discounts, overpromises..."
                      value={brandVoice.wordsToAvoid}
                    />
                  </StudioField>
                </div>
              </div>

              <div className="rounded-3xl border border-white/10 bg-white/[0.03] p-4">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="text-sm font-semibold text-white">Campaign</p>
                    <p className="mt-1 text-xs text-zinc-500">Generate a full set of content together.</p>
                  </div>
                  <button
                    className={`rounded-full px-3 py-1.5 text-[11px] font-semibold transition ${
                      campaignMode ? "bg-white text-black" : "border border-white/10 bg-white/[0.04] text-zinc-300"
                    }`}
                    onClick={() => onCampaignModeChange(!campaignMode)}
                    type="button"
                  >
                    {campaignMode ? "Campaign on" : "Campaign off"}
                  </button>
                </div>
                <div className="mt-4">
                  <p className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">Audience</p>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {studioAudienceOptions.map((audience) => (
                      <button
                        className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-300 hover:border-[#8f5cff]/40"
                        key={audience}
                        onClick={() => onAudienceSelect(audience)}
                        type="button"
                      >
                        {audience}
                      </button>
                    ))}
                  </div>
                </div>
                {productListState.status !== "loading" && productListState.ok && productListState.data.products.length > 0 && (
                  <div className="mt-5">
                    <p className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">Products / Services</p>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {productListState.data.products.slice(0, 8).map((product) => (
                        <button
                          className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-[11px] font-semibold text-zinc-300 hover:border-[#8f5cff]/40"
                          key={product.id}
                          onClick={() => onProductSelect(product)}
                          type="button"
                        >
                          {product.name}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {advancedOpen && (
          <div className="relative border-t border-white/10 bg-black/45 p-5 sm:p-6">
            <div className="flex flex-wrap gap-2">
              {studioCategories.map((category) => (
                <button
                  className={`rounded-full px-4 py-2 text-xs font-semibold transition ${
                    activeCategory === category.id
                      ? "bg-white text-black"
                      : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:bg-white/[0.08]"
                  }`}
                  key={category.id}
                  onClick={() => onCategoryChange(category.id)}
                  type="button"
                >
                  {category.label}
                </button>
              ))}
            </div>
            <div className="mt-5 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {filteredContentTypes.map((contentType) => (
                <button
                  className={`rounded-3xl border p-4 text-left transition hover:-translate-y-0.5 ${
                    selectedContentType.id === contentType.id
                      ? "border-[#8f5cff]/55 bg-[#8f5cff]/12"
                      : "border-white/10 bg-black/25 hover:border-white/18"
                  }`}
                  key={contentType.id}
                  onClick={() => onSelectContentType(contentType)}
                  type="button"
                >
                  <p className="text-sm font-semibold text-white">{contentType.label}</p>
                  <p className="mt-2 text-xs leading-5 text-zinc-500">
                    {contentType.description}
                  </p>
                </button>
              ))}
            </div>

            <div className="mt-5 grid gap-4 md:grid-cols-2">
              <StudioField label="Image Type">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      imageAction: event.target.value as StudioImageAction,
                    })
                  }
                  value={form.imageAction}
                >
                  {studioImageActions.map((action) => (
                    <option key={action.value} value={action.value}>
                      {action.label}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Image Style">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      imageStyle: event.target.value as StudioImageStyle,
                    })
                  }
                  value={form.imageStyle}
                >
                  {studioImageStyles.map((style) => (
                    <option key={style} value={style}>
                      {style}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Aspect Ratio">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      aspectRatio: event.target.value as StudioAspectRatio,
                    })
                  }
                  value={form.aspectRatio}
                >
                  {studioAspectRatios.map((ratio) => (
                    <option key={ratio} value={ratio}>
                      {ratio}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Upload Image">
                <input
                  accept="image/png,image/jpeg,image/jpg,image/webp"
                  className={studioInputClass()}
                  onChange={(event) => {
                    const file = event.target.files?.[0];
                    onFormChange({
                      ...form,
                      sourceImageName: file?.name ?? "",
                      sourceImageProvided: Boolean(file),
                    });
                  }}
                  type="file"
                />
                {form.sourceImageProvided && (
                  <p className="mt-2 text-xs text-zinc-500">
                    Selected: {form.sourceImageName}
                  </p>
                )}
              </StudioField>
              <StudioField label="Text to Include">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, textToInclude: event.target.value })
                  }
                  placeholder="Optional words on the image"
                  value={form.textToInclude}
                />
              </StudioField>
              <StudioField label="Background">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, background: event.target.value })
                  }
                  placeholder="Clean shop counter, studio, kitchen..."
                  value={form.background}
                />
              </StudioField>
              <StudioField label="Replacement Background">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      replacementBackground: event.target.value,
                    })
                  }
                  placeholder="Needed for background replacement"
                  value={form.replacementBackground}
                />
              </StudioField>
              <StudioField label="Lighting">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, lighting: event.target.value })
                  }
                  placeholder="Soft studio light, natural daylight..."
                  value={form.lighting}
                />
              </StudioField>
              <StudioField label="Camera / Look">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, cameraLook: event.target.value })
                  }
                  placeholder="Close-up, wide banner, product angle..."
                  value={form.cameraLook}
                />
              </StudioField>
              <StudioField label="Negative Instructions">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      negativeInstructions: event.target.value,
                    })
                  }
                  placeholder="Avoid clutter, fake offers, wrong spelling..."
                  value={form.negativeInstructions}
                />
              </StudioField>
              <StudioField label="Voice Type">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      voiceAction: event.target.value as StudioVoiceAction,
                    })
                  }
                  value={form.voiceAction}
                >
                  {studioVoiceActions.map((action) => (
                    <option key={action.value} value={action.value}>
                      {action.label}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Voice Style">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, voiceStyle: event.target.value })
                  }
                  value={form.voiceStyle}
                >
                  {studioVoiceStyles.map((style) => (
                    <option key={style} value={style}>
                      {style}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Speed">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, voiceSpeed: event.target.value })
                  }
                  value={form.voiceSpeed}
                >
                  {studioVoiceSpeeds.map((speed) => (
                    <option key={speed} value={speed}>
                      {speed}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Duration">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, voiceDuration: event.target.value })
                  }
                  placeholder="15 seconds, 30 seconds..."
                  value={form.voiceDuration}
                />
              </StudioField>
              <StudioField label="Script Text">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, voiceScriptText: event.target.value })
                  }
                  placeholder="Optional text to speak"
                  value={form.voiceScriptText}
                />
              </StudioField>
              <StudioField label="Video Type">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      videoAction: event.target.value as StudioVideoAction,
                    })
                  }
                  value={form.videoAction}
                >
                  {studioVideoActions.map((action) => (
                    <option key={action.value} value={action.value}>
                      {action.label}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Video Duration">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, videoDuration: event.target.value })
                  }
                  placeholder="15 seconds, 30 seconds..."
                  value={form.videoDuration}
                />
              </StudioField>
              <StudioField label="Visual Style">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, videoVisualStyle: event.target.value })
                  }
                  value={form.videoVisualStyle}
                >
                  {studioVideoStyles.map((style) => (
                    <option key={style} value={style}>
                      {style}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Voiceover Needed">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      videoVoiceoverNeeded: event.target.value === "yes",
                    })
                  }
                  value={form.videoVoiceoverNeeded ? "yes" : "no"}
                >
                  <option value="yes">Yes</option>
                  <option value="no">No</option>
                </select>
              </StudioField>
              <StudioField label="On-screen Text">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, videoOnScreenText: event.target.value })
                  }
                  placeholder="Words to show in the video"
                  value={form.videoOnScreenText}
                />
              </StudioField>
              <StudioField label="CTA Ending">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, videoCta: event.target.value })
                  }
                  placeholder="Order now, call today, visit shop..."
                  value={form.videoCta}
                />
              </StudioField>
              <StudioField label="Background Music Style">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, videoBackgroundMusic: event.target.value })
                  }
                  placeholder="Upbeat, calm, premium, festive..."
                  value={form.videoBackgroundMusic}
                />
              </StudioField>
              <StudioField label="Product / Service Name">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, productOrService: event.target.value })
                  }
                  placeholder="Chicken supply, salon package, repair service..."
                  value={form.productOrService}
                />
              </StudioField>
              <StudioField label="Target customers">
                <input
                  className={studioInputClass()}
                  onChange={(event) => onFormChange({ ...form, audience: event.target.value })}
                  placeholder="Local families, hotels, shop owners..."
                  value={form.audience}
                />
              </StudioField>
              <StudioField label="Offer / Discount">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, offerDetails: event.target.value })
                  }
                  placeholder="Only if real offer exists"
                  value={form.offerDetails}
                />
              </StudioField>
              <StudioField label="Platform">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, platform: event.target.value as StudioPlatform })
                  }
                  value={form.platform}
                >
                  {studioPlatforms.map((platform) => (
                    <option key={platform} value={platform}>
                      {platform}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Tone">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, tone: event.target.value as StudioTone })
                  }
                  value={form.tone}
                >
                  {studioTones.map((tone) => (
                    <option key={tone} value={tone}>
                      {tone}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Output language">
                <select
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({
                      ...form,
                      outputLanguage: event.target.value as StudioLanguage,
                    })
                  }
                  value={form.outputLanguage}
                >
                  {studioLanguages.map((language) => (
                    <option key={language} value={language}>
                      {language}
                    </option>
                  ))}
                </select>
              </StudioField>
              <StudioField label="Extra details">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, extraInstructions: event.target.value })
                  }
                  placeholder="Timing, delivery area, call to action..."
                  value={form.extraInstructions}
                />
              </StudioField>
              <StudioField label="What do you want to promote?">
                <input
                  className={studioInputClass()}
                  onChange={(event) =>
                    onFormChange({ ...form, promoteGoal: event.target.value })
                  }
                  placeholder="New product, discount, daily offer..."
                  value={form.promoteGoal}
                />
              </StudioField>
            </div>

            {missingDetails.length > 0 && (
              <div className="mt-5 rounded-3xl border border-[#e7d28f]/25 bg-[#e7d28f]/10 p-4">
                <p className="text-sm font-semibold text-[#fff0bd]">
                  Add product and customer details for better output.
                </p>
                <div className="mt-3 flex flex-wrap gap-2">
                  {missingDetails.map((detail) => (
                    <Pill key={detail} tone="warn">
                      {detail}
                    </Pill>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </Card>
    </section>
  );
}

function toReportNumber(value: string | number | null | undefined): number {
  const numberValue = Number(value ?? 0);
  return Number.isFinite(numberValue) ? numberValue : 0;
}

function isReportLoadingState(state: unknown): boolean {
  return (
    typeof state === "object" &&
    state !== null &&
    "status" in state &&
    (state as { status?: unknown }).status === "loading"
  );
}

function isReportErrorState(state: unknown): boolean {
  return (
    typeof state === "object" &&
    state !== null &&
    "ok" in state &&
    (state as { ok?: unknown }).ok === false
  );
}

function isThisMonth(dateValue: string): boolean {
  return dateValue.startsWith(todayInputDate().slice(0, 7));
}

function ReportMetricCard({
  label,
  value,
  hint,
}: {
  hint?: string;
  label: string;
  value: string;
}) {
  return (
    <Card className="min-h-[118px]">
      <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-zinc-500">
        {label}
      </p>
      <p className="mt-4 text-2xl font-semibold tracking-[-0.04em] text-white">
        {value}
      </p>
      {hint && <p className="mt-2 text-xs leading-5 text-zinc-500">{hint}</p>}
    </Card>
  );
}

function ReportInsightCard({
  label,
  text,
}: {
  label: "Good" | "Needs Attention" | "Important";
  text: string;
}) {
  const tone =
    label === "Good" ? "good" : label === "Important" ? "warn" : "neutral";

  return (
    <div className="rounded-3xl border border-white/[0.08] bg-black/30 p-5">
      <Pill tone={tone}>{label}</Pill>
      <p className="mt-4 text-sm leading-6 text-zinc-300">{text}</p>
    </div>
  );
}

function ReportEmptyState({
  action,
  title,
}: {
  action?: React.ReactNode;
  title: string;
}) {
  return (
    <div className="rounded-3xl border border-dashed border-white/12 bg-white/[0.025] p-6 text-sm text-zinc-400">
      <p>{title}</p>
      {action && <div className="mt-4">{action}</div>}
    </div>
  );
}

function ReportsDashboard({
  businessSetup,
  clientListState,
  documentListState,
  moneySummaryState,
  moneyTransactionListState,
  onTabChange,
  productListState,
  tab,
}: {
  businessSetup: WorkspaceSetupSummary | null;
  clientListState: ApiResult<ClientHubClientListResponse> | { status: "loading" };
  documentListState: ApiResult<BusinessDocumentListResponse> | { status: "loading" };
  moneySummaryState: ApiResult<MoneySummaryResponse> | { status: "loading" };
  moneyTransactionListState:
    | ApiResult<MoneyTransactionListResponse>
    | { status: "loading" };
  onTabChange: (tab: ReportTab) => void;
  productListState: ApiResult<CatalogProductListResponse> | { status: "loading" };
  tab: ReportTab;
}) {
  const labels = reportCopy();
  const clients = "ok" in clientListState && clientListState.ok ? clientListState.data.clients : [];
  const products = "ok" in productListState && productListState.ok ? productListState.data.products : [];
  const documents = "ok" in documentListState && documentListState.ok ? documentListState.data.documents : [];
  const transactions =
    "ok" in moneyTransactionListState && moneyTransactionListState.ok
      ? moneyTransactionListState.data.transactions
      : [];
  const summary =
    "ok" in moneySummaryState && moneySummaryState.ok ? moneySummaryState.data : null;
  const isLoading =
    isReportLoadingState(clientListState) ||
    isReportLoadingState(productListState) ||
    isReportLoadingState(documentListState) ||
    isReportLoadingState(moneyTransactionListState) ||
    isReportLoadingState(moneySummaryState);
  const hasReportError =
    isReportErrorState(clientListState) ||
    isReportErrorState(productListState) ||
    isReportErrorState(documentListState) ||
    isReportErrorState(moneyTransactionListState) ||
    isReportErrorState(moneySummaryState);

  const todayPayment = toReportNumber(summary?.today_collection);
  const todayExpense = toReportNumber(summary?.today_expenses);
  const customerDue = toReportNumber(summary?.pending_from_customers);
  const supplierBill = toReportNumber(summary?.supplier_dues);
  const thisMonthPayment = toReportNumber(summary?.month_collection);
  const monthExpense = transactions
    .filter((transaction) => transaction.type === "expense" && isThisMonth(transaction.transaction_date))
    .reduce((total, transaction) => total + toReportNumber(transaction.amount), 0);
  const netAmount = todayPayment - todayExpense;
  const lowStockProducts = products.filter((product) => stockBadge(product).label === "Low stock");
  const outOfStockProducts = products.filter((product) => stockBadge(product).label === "Out of stock");
  const productsWithoutPrice = products.filter((product) => !product.price);
  const productsWithoutStock = products.filter((product) => product.stock_quantity === null || product.stock_quantity === "");
  const activeProducts = products.filter((product) => product.status === "active");
  const activeCustomers = clients.filter((client) => client.status === "active");
  const followUpCustomers = clients.filter((client) =>
    ["needed", "scheduled", "blocked"].includes(client.follow_up_status),
  );
  const customersWithoutPhone = clients.filter((client) => !client.phone);
  const paidRecords = transactions.filter((transaction) => transaction.status === "paid");
  const pendingRecords = transactions.filter((transaction) => transaction.status === "pending");
  const customerDueRecords = transactions.filter(
    (transaction) => transaction.type === "receivable" && transaction.status === "pending",
  );
  const supplierBillRecords = transactions.filter(
    (transaction) => transaction.type === "payable" && transaction.status === "pending",
  );
  const recentTransactions = [...transactions].slice(0, 5);
  const recentCustomers = [...clients].slice(0, 5);
  const recentDocuments = [...documents].slice(0, 5);
  const documentProblemCount = documents.filter((documentItem) =>
    documentItem.status.toLowerCase().includes("fail") ||
    documentItem.status.toLowerCase().includes("error"),
  ).length;
  const methodCounts = transactions.reduce<Record<string, number>>((counts, transaction) => {
    counts[transaction.payment_method] = (counts[transaction.payment_method] ?? 0) + 1;
    return counts;
  }, {});
  const mostUsedMethod = Object.entries(methodCounts).sort((a, b) => b[1] - a[1])[0]?.[0];
  const highestPendingDue = [...customerDueRecords].sort(
    (a, b) => toReportNumber(b.amount) - toReportNumber(a.amount),
  )[0];
  const businessProfileComplete = isBusinessProfileComplete(businessSetup);
  const summaryCards = [
    [labels.todayPayment, formatMoneyAmount(todayPayment)],
    [labels.todayExpense, formatMoneyAmount(todayExpense)],
    [labels.customerDue, formatMoneyAmount(customerDue)],
    [labels.supplierBill, formatMoneyAmount(supplierBill)],
    [labels.lowStock, String(lowStockProducts.length + outOfStockProducts.length)],
    [labels.thisMonthPayment, formatMoneyAmount(thisMonthPayment)],
  ];
  const insights: Array<{ label: "Good" | "Needs Attention" | "Important"; text: string }> = [
    transactions.length
      ? { label: "Good", text: "Payment tracking has started." }
      : { label: "Needs Attention", text: "No payment records yet. Add payments to see better reports." },
    customerDue > 0
      ? { label: "Needs Attention", text: "Customer dues are pending. Follow up regularly." }
      : { label: "Good", text: "No major customer due is showing right now." },
    supplierBill > 0
      ? { label: "Needs Attention", text: "Supplier bills are pending. Keep a clear payment plan." }
      : { label: "Good", text: "Supplier bills look clear right now." },
    lowStockProducts.length + outOfStockProducts.length > 0
      ? { label: "Important", text: "Some products need a stock update." }
      : products.length
        ? { label: "Good", text: "No major stock issue is showing right now." }
        : { label: "Needs Attention", text: "No stock data yet. Add products to see stock reports." },
    documents.length
      ? { label: "Good", text: "Documents are uploaded. Ask AI can use better business context." }
      : { label: "Needs Attention", text: "Upload documents to improve reports." },
    businessProfileComplete
      ? { label: "Good", text: "Business profile is complete." }
      : { label: "Important", text: "Business profile is incomplete. Complete it for better analysis." },
    todayExpense > todayPayment
      ? { label: "Needs Attention", text: "Today’s expense is higher than today’s payment." }
      : { label: "Good", text: "Today’s payment is not lower than today’s expense." },
  ];

  return (
    <section className="space-y-5">
      <Card className="relative overflow-hidden p-5 sm:p-6">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_85%_15%,rgba(143,92,255,0.18),transparent_28%)]" />
        <div className="relative flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
              Reports
            </p>
            <h1 className="mt-3 text-3xl font-semibold tracking-[-0.04em] text-[#fff8ec] sm:text-4xl">
              {labels.pageTitle}
            </h1>
            <p className="mt-3 max-w-2xl text-sm leading-6 text-zinc-400">
              {labels.pageSubtitle}
            </p>
          </div>
          <Pill tone={businessProfileComplete ? "good" : "warn"}>
            {businessProfileComplete ? "Good" : "Needs Attention"}
          </Pill>
        </div>
      </Card>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
        {summaryCards.map(([label, value]) => (
          <ReportMetricCard key={label} label={label} value={isLoading ? "Checking..." : value} />
        ))}
      </section>

      {!isLoading && hasReportError && (
        <div className="rounded-3xl border border-[#e7d28f]/20 bg-[#e7d28f]/10 px-5 py-4 text-sm text-[#fff0bd]">
          Some data could not load. Please refresh and try again.
        </div>
      )}

      <Card className="p-3">
        <div className="flex flex-wrap gap-2">
          {(Object.keys(labels.tabs) as ReportTab[]).map((tabKey) => (
            <button
              className={`rounded-full px-4 py-2 text-xs font-semibold transition ${
                tab === tabKey
                  ? "bg-white text-black"
                  : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:bg-white/[0.08]"
              }`}
              key={tabKey}
              onClick={() => onTabChange(tabKey)}
              type="button"
            >
              {labels.tabs[tabKey]}
            </button>
          ))}
        </div>
      </Card>

      {tab === "summary" && (
        <section className="grid gap-4 lg:grid-cols-3">
          <Card>
            <h2 className="text-xl font-semibold text-white">Business Summary</h2>
            <div className="mt-5 grid gap-3">
              <ReportMetricCard label={labels.netAmount} value={formatMoneyAmount(netAmount)} />
              <ReportMetricCard label="Total Customers" value={String(clients.length)} />
              <ReportMetricCard label="Total Products" value={String(products.length)} />
              <ReportMetricCard label={labels.documentsUploaded} value={String(documents.length)} />
            </div>
          </Card>
          <Card className="lg:col-span-2">
            <h2 className="text-xl font-semibold text-white">Useful Suggestions</h2>
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              {insights.slice(0, 4).map((insight) => (
                <ReportInsightCard key={insight.text} {...insight} />
              ))}
            </div>
          </Card>
        </section>
      )}

      {tab === "payments" && (
        <section className="grid gap-4 lg:grid-cols-[0.9fr_1.1fr]">
          <Card>
            <h2 className="text-xl font-semibold text-white">Payment Report</h2>
            <div className="mt-5 grid gap-3">
              <ReportMetricCard label={labels.thisMonthPayment} value={formatMoneyAmount(thisMonthPayment)} />
              <ReportMetricCard label="This Month Expense" value={formatMoneyAmount(monthExpense)} />
              <ReportMetricCard label="Pending Records" value={String(pendingRecords.length)} />
              <ReportMetricCard label="Paid Records" value={String(paidRecords.length)} />
            </div>
          </Card>
          <Card>
            <h2 className="text-xl font-semibold text-white">Payment Insights</h2>
            <div className="mt-5 grid gap-3">
              {transactions.length === 0 ? (
                <ReportEmptyState title="No payment records yet. Add payments to see better reports." />
              ) : (
                <>
                  {mostUsedMethod && (
                    <ReportInsightCard label="Good" text={`Most payments are coming through ${mostUsedMethod.toUpperCase()}.`} />
                  )}
                  {pendingRecords.length > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Some payments are still pending." />
                  )}
                  {todayExpense > todayPayment && (
                    <ReportInsightCard label="Needs Attention" text="Today’s expense is higher." />
                  )}
                  {highestPendingDue && (
                    <ReportInsightCard
                      label="Important"
                      text={`Highest customer due is ${formatMoneyAmount(highestPendingDue.amount, highestPendingDue.currency)}${highestPendingDue.counterparty_name ? `: ${highestPendingDue.counterparty_name}` : ""}.`}
                    />
                  )}
                </>
              )}
            </div>
            <div className="mt-5 space-y-3">
              {recentTransactions.map((transaction) => (
                <div className="rounded-2xl border border-white/10 bg-black/25 p-4" key={transaction.id}>
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="font-semibold text-white">{transaction.counterparty_name || "Payment record"}</p>
                      <p className="mt-1 text-xs text-zinc-500">
                        {transaction.payment_method.toUpperCase()} · {transaction.transaction_date}
                      </p>
                    </div>
                    <p className="text-sm font-semibold text-white">
                      {formatMoneyAmount(transaction.amount, transaction.currency)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </section>
      )}

      {tab === "stock" && (
        <section className="grid gap-4 lg:grid-cols-[0.8fr_1.2fr]">
          <Card>
            <h2 className="text-xl font-semibold text-white">Stock Report</h2>
            <div className="mt-5 grid gap-3">
              <ReportMetricCard label="Total Products" value={String(products.length)} />
              <ReportMetricCard label="Active Products" value={String(activeProducts.length)} />
              <ReportMetricCard label="Low Stock Products" value={String(lowStockProducts.length)} />
              <ReportMetricCard label="Out Of Stock Products" value={String(outOfStockProducts.length)} />
              <ReportMetricCard label="Products Without Price" value={String(productsWithoutPrice.length)} />
              <ReportMetricCard label="Products Without Stock" value={String(productsWithoutStock.length)} />
            </div>
          </Card>
          <Card>
            <h2 className="text-xl font-semibold text-white">Stock Suggestions</h2>
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              {products.length === 0 ? (
                <ReportEmptyState title="No stock data yet. Add products to see stock reports." />
              ) : (
                <>
                  {(lowStockProducts.length > 0 || outOfStockProducts.length > 0) && (
                    <ReportInsightCard label="Important" text="Update stock for low stock products." />
                  )}
                  {productsWithoutStock.length > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Add stock quantity for products." />
                  )}
                  {productsWithoutPrice.length > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Add product prices for better reports." />
                  )}
                </>
              )}
            </div>
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              {[...lowStockProducts, ...outOfStockProducts].slice(0, 6).map((product) => (
                <div className="rounded-2xl border border-white/10 bg-black/25 p-4" key={product.id}>
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="font-semibold text-white">{product.name}</p>
                      <p className="mt-1 text-xs text-zinc-500">
                        Stock: {product.stock_quantity ?? "Not added"} · {product.unit}
                      </p>
                    </div>
                    <Pill tone={stockBadge(product).tone}>{stockBadge(product).label}</Pill>
                  </div>
                </div>
              ))}
            </div>
          </Card>
        </section>
      )}

      {tab === "customers" && (
        <section className="grid gap-4 lg:grid-cols-[0.8fr_1.2fr]">
          <Card>
            <h2 className="text-xl font-semibold text-white">Customer Report</h2>
            <div className="mt-5 grid gap-3">
              <ReportMetricCard label="Total Customers" value={String(clients.length)} />
              <ReportMetricCard label="Active Customers" value={String(activeCustomers.length)} />
              <ReportMetricCard label="Follow-up Customers" value={String(followUpCustomers.length)} />
              <ReportMetricCard label="Customers Without Phone" value={String(customersWithoutPhone.length)} />
              <ReportMetricCard label="Customers With Due" value={String(customerDueRecords.length)} />
            </div>
          </Card>
          <Card>
            <h2 className="text-xl font-semibold text-white">Customer Suggestions</h2>
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              {clients.length === 0 ? (
                <ReportEmptyState title="No customer data yet. Add customers to see customer reports." />
              ) : (
                <>
                  {followUpCustomers.length > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Follow up with pending customers." />
                  )}
                  {customersWithoutPhone.length > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Add phone numbers for customers." />
                  )}
                  {customerDueRecords.length > 0 && (
                    <ReportInsightCard label="Important" text="Track customer dues regularly." />
                  )}
                </>
              )}
            </div>
            <div className="mt-5 space-y-3">
              {recentCustomers.map((client) => (
                <div className="rounded-2xl border border-white/10 bg-black/25 p-4" key={client.id}>
                  <p className="font-semibold text-white">{client.name}</p>
                  <p className="mt-1 text-xs text-zinc-500">
                    {client.type} · Follow-up: {client.follow_up_status}
                  </p>
                </div>
              ))}
            </div>
          </Card>
        </section>
      )}

      {tab === "documents" && (
        <section className="grid gap-4 lg:grid-cols-[0.8fr_1.2fr]">
          <Card>
            <h2 className="text-xl font-semibold text-white">Documents Report</h2>
            <div className="mt-5 grid gap-3">
              <ReportMetricCard label="Total Documents" value={String(documents.length)} />
              <ReportMetricCard label="Needs Attention" value={String(documentProblemCount)} />
            </div>
          </Card>
          <Card>
            <h2 className="text-xl font-semibold text-white">Document Suggestions</h2>
            <div className="mt-5 grid gap-3">
              {documents.length === 0 ? (
                <ReportEmptyState title="No documents yet. Upload documents to improve reports." />
              ) : (
                <>
                  <ReportInsightCard label="Good" text="Upload product lists, bills, and business notes so AI can help better." />
                  {documentProblemCount > 0 && (
                    <ReportInsightCard label="Needs Attention" text="Some documents may not be ready for AI answers yet." />
                  )}
                </>
              )}
            </div>
            <div className="mt-5 space-y-3">
              {recentDocuments.map((documentItem) => (
                <div className="rounded-2xl border border-white/10 bg-black/25 p-4" key={documentItem.id}>
                  <p className="font-semibold text-white">{documentItem.title || documentItem.file_name}</p>
                  <p className="mt-1 text-xs text-zinc-500">
                    {documentItem.category} · {new Date(documentItem.created_at).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>
          </Card>
        </section>
      )}

      {tab === "insights" && (
        <Card>
          <h2 className="text-xl font-semibold text-white">{labels.businessHealth}</h2>
          <div className="mt-5 grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {insights.map((insight) => (
              <ReportInsightCard key={insight.text} {...insight} />
            ))}
          </div>
        </Card>
      )}
    </section>
  );
}

function StaffDashboard({
  currentPermissionsState,
  editingStaff,
  form,
  formMode,
  inviteListState,
  latestInviteLink,
  listState,
  mutationState,
  onArchiveStaff,
  onCancelForm,
  onCancelInvite,
  onCopyInviteLink,
  onFormChange,
  onResendInvite,
  onRestoreStaff,
  onStartCreateStaff,
  onStartInviteStaff,
  onStartEditStaff,
  onSubmitForm,
}: {
  currentPermissionsState:
    | ApiResult<CurrentStaffPermissionsResponse>
    | { status: "loading" };
  editingStaff: StaffMemberSummary | null;
  form: StaffFormState;
  formMode: "closed" | "create" | "edit" | "invite";
  inviteListState: ApiResult<StaffInviteListResponse> | { status: "loading" };
  latestInviteLink: StaffInviteLinkState | null;
  listState: ApiResult<StaffMemberListResponse> | { status: "loading" };
  mutationState: MutationState;
  onArchiveStaff: (member: StaffMemberSummary) => void;
  onCancelForm: () => void;
  onCancelInvite: (invite: StaffInviteSummary) => void;
  onCopyInviteLink: (link: string) => void;
  onFormChange: (nextForm: StaffFormState) => void;
  onResendInvite: (invite: StaffInviteSummary) => void;
  onRestoreStaff: (member: StaffMemberSummary) => void;
  onStartCreateStaff: () => void;
  onStartInviteStaff: () => void;
  onStartEditStaff: (member: StaffMemberSummary) => void;
  onSubmitForm: () => void;
}) {
  const permissionsLoading = currentPermissionsState.status === "loading";
  const staffListLoading = listState.status === "loading";
  const inviteListLoading = inviteListState.status === "loading";
  const canManage =
    !permissionsLoading &&
    currentPermissionsState.ok &&
    hasStaffPermission(
      currentPermissionsState.data.permissions,
      "staff_management",
      "manage",
    );

  return (
    <div className="space-y-5">
      <section className="flex flex-col gap-4 rounded-[1.25rem] border border-white/[0.08] bg-black/70 p-5 shadow-[0_22px_90px_rgba(0,0,0,0.28)] sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
            Staff
          </p>
          <h1 className="mt-2 text-2xl font-semibold text-[#fff5dc]">
            Staff
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-400">
            Manage your team and control what they can access.
          </p>
        </div>
        <button
          className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
          disabled={!canManage}
          onClick={onStartInviteStaff}
          type="button"
        >
          Invite Staff
        </button>
      </section>

      {permissionsLoading ? (
        <Card>
          <SafeMessage
            message="Checking your staff access."
            title="Loading permissions"
            tone="neutral"
          />
        </Card>
      ) : !currentPermissionsState.ok ? (
        <Card>
          <SafeMessage
            message="Could not load your staff access. Refresh and try again."
            title="Staff access unavailable"
            tone="error"
          />
        </Card>
      ) : (
        <>
          {canManage && formMode !== "closed" && (
            <Card className="space-y-5">
              <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                    {formMode === "edit"
                      ? "Edit Staff"
                      : formMode === "invite"
                        ? "Invite Staff"
                        : "Add Staff"}
                  </p>
                  <h2 className="mt-2 text-lg font-semibold text-[#fff5dc]">
                    {formMode === "edit"
                      ? `Update ${editingStaff?.name ?? "staff member"}`
                      : formMode === "invite"
                        ? "Send a staff invite"
                        : "Create a staff member"}
                  </h2>
                  <p className="mt-2 text-sm text-zinc-400">
                    {formMode === "invite"
                      ? "Create an invite link and share it with your staff member."
                      : "Choose simple permissions for each business area."}
                  </p>
                </div>
                <button
                  className="rounded-full border border-white/10 px-4 py-2 text-xs font-medium text-zinc-300 transition hover:bg-white/[0.06]"
                  onClick={onCancelForm}
                  type="button"
                >
                  Cancel
                </button>
              </div>

              <div className="grid gap-3 md:grid-cols-2">
                <label className="space-y-2 text-sm text-zinc-300">
                  <span>Name</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-sm text-white outline-none transition focus:border-[#d7b56d]/50"
                    onChange={(event) =>
                      onFormChange({ ...form, name: event.target.value })
                    }
                    placeholder="Amina Khan"
                    value={form.name}
                  />
                </label>
                <label className="space-y-2 text-sm text-zinc-300">
                  <span>Email optional</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-sm text-white outline-none transition focus:border-[#d7b56d]/50"
                    onChange={(event) =>
                      onFormChange({ ...form, email: event.target.value })
                    }
                    placeholder="staff@example.com"
                    type="email"
                    value={form.email}
                  />
                </label>
                <label className="space-y-2 text-sm text-zinc-300">
                  <span>Phone optional</span>
                  <input
                    className="w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-sm text-white outline-none transition focus:border-[#d7b56d]/50"
                    onChange={(event) =>
                      onFormChange({ ...form, phone: event.target.value })
                    }
                    placeholder="+91 99999 99999"
                    value={form.phone}
                  />
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <label className="space-y-2 text-sm text-zinc-300">
                    <span>Role</span>
                    <select
                      className="w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-sm text-white outline-none transition focus:border-[#d7b56d]/50"
                      onChange={(event) => {
                        const role = event.target.value as StaffMemberRole;
                        onFormChange({
                          ...form,
                          role,
                          permissions: defaultStaffPermissions(role),
                        });
                      }}
                      value={form.role}
                    >
                      {staffRoles.map((role) => (
                        <option key={role} value={role}>
                          {roleLabel(role)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className="space-y-2 text-sm text-zinc-300">
                    <span>Status</span>
                    <select
                      className="w-full rounded-2xl border border-white/10 bg-black/40 px-4 py-3 text-sm text-white outline-none transition focus:border-[#d7b56d]/50"
                      onChange={(event) =>
                        onFormChange({
                          ...form,
                          status: event.target.value as StaffMemberStatus,
                        })
                      }
                      value={form.status}
                    >
                      {staffStatuses.map((status) => (
                        <option key={status} value={status}>
                          {status.charAt(0).toUpperCase() + status.slice(1)}
                        </option>
                      ))}
                    </select>
                  </label>
                </div>
              </div>

              {form.role === "owner" && (
                <SafeMessage
                  message="Owners always keep full access. Owner access cannot be removed from yourself."
                  title="Owner safety"
                  tone="warn"
                />
              )}

              <div className="grid gap-3 lg:grid-cols-3">
                {STAFF_PERMISSION_AREAS.map((area) => {
                  const areaPermissions = form.permissions[area.key];
                  const disabled = form.role === "owner";
                  return (
                    <div
                      className="rounded-2xl border border-white/[0.08] bg-white/[0.03] p-4"
                      key={area.key}
                    >
                      <div>
                        <p className="text-sm font-semibold text-[#fff5dc]">
                          {area.label}
                        </p>
                        <p className="mt-1 text-xs leading-5 text-zinc-500">
                          {area.description}
                        </p>
                      </div>
                      <div className="mt-4 grid grid-cols-2 gap-2">
                        {(["view", "manage"] as const).map((action) => (
                          <label
                            className="flex items-center gap-2 rounded-xl border border-white/10 bg-black/30 px-3 py-2 text-xs text-zinc-300"
                            key={action}
                          >
                            <input
                              checked={Boolean(areaPermissions?.[action])}
                              disabled={disabled}
                              onChange={(event) => {
                                const nextPermissions = {
                                  ...form.permissions,
                                  [area.key]: {
                                    ...areaPermissions,
                                    [action]: event.target.checked,
                                  },
                                } as StaffPermissionMap;
                                if (
                                  action === "manage" &&
                                  event.target.checked
                                ) {
                                  nextPermissions[area.key].view = true;
                                }
                                onFormChange({
                                  ...form,
                                  permissions: nextPermissions,
                                });
                              }}
                              type="checkbox"
                            />
                            <span>
                              {action === "view" ? "View" : "Manage"}
                            </span>
                          </label>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>

              {mutationState.status === "error" && (
                <SafeMessage
                  message={mutationState.message}
                  title="Could not save staff"
                  tone="error"
                />
              )}
              {mutationState.status === "success" && (
                <SafeMessage
                  message={mutationState.message}
                  title="Staff saved"
                  tone="good"
                />
              )}

              <div className="flex flex-col gap-3 sm:flex-row">
                <button
                  className="rounded-full bg-[#d7b56d] px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-[#f0cf82] disabled:cursor-not-allowed disabled:opacity-60"
                  disabled={mutationState.status === "loading"}
                  onClick={onSubmitForm}
                  type="button"
                >
                  {mutationState.status === "loading"
                    ? "Saving..."
                    : formMode === "edit"
                      ? "Save Changes"
                      : formMode === "invite"
                        ? "Invite Staff"
                      : "Add Staff"}
                </button>
                <button
                  className="rounded-full border border-white/10 px-5 py-3 text-sm font-semibold text-zinc-300 transition hover:bg-white/[0.06]"
                  onClick={onCancelForm}
                  type="button"
                >
                  Cancel
                </button>
              </div>

              {latestInviteLink && formMode === "invite" && (
                <div className="rounded-2xl border border-[#d7b56d]/25 bg-[#d7b56d]/10 p-4">
                  <p className="text-sm font-semibold text-[#fff5dc]">
                    Invite sent
                  </p>
                  <p className="mt-2 break-all text-xs leading-5 text-zinc-300">
                    {latestInviteLink.inviteLink}
                  </p>
                  <button
                    className="mt-3 rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:bg-zinc-200"
                    onClick={() => onCopyInviteLink(latestInviteLink.inviteLink)}
                    type="button"
                  >
                    Copy Invite Link
                  </button>
                </div>
              )}
            </Card>
          )}

          <Card className="space-y-4">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-lg font-semibold text-[#fff5dc]">
                  Pending Invites
                </h2>
                <p className="mt-1 text-sm text-zinc-500">
                  Create invite links and manage staff invites.
                </p>
              </div>
              <button
                className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-200 transition hover:bg-white/[0.06] disabled:cursor-not-allowed disabled:opacity-50"
                disabled={!canManage}
                onClick={onStartInviteStaff}
                type="button"
              >
                Invite Staff
              </button>
            </div>

            {inviteListLoading ? (
              <div className="h-24 animate-pulse rounded-2xl border border-white/10 bg-white/[0.035]" />
            ) : !inviteListState.ok ? (
              <SafeMessage
                message="Could not load staff invites. Refresh and try again."
                title="Invites unavailable"
                tone="error"
              />
            ) : inviteListState.data.invites.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-white/15 bg-black/30 p-5 text-sm text-zinc-500">
                No pending invites yet.
              </div>
            ) : (
              <div className="grid gap-3 lg:grid-cols-2">
                {inviteListState.data.invites.map((invite) => {
                  const lastGeneratedLink =
                    latestInviteLink?.inviteId === invite.id
                      ? latestInviteLink.inviteLink
                      : null;
                  const canChangeInvite = canManage && invite.status === "pending";
                  return (
                    <article
                      className="rounded-2xl border border-white/[0.08] bg-white/[0.03] p-4"
                      key={invite.id}
                    >
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h3 className="text-base font-semibold text-[#fff5dc]">
                              {invite.email || invite.phone || "Staff invite"}
                            </h3>
                            <Pill tone={inviteStatusTone(invite.status)}>
                              {inviteStatusLabel(invite.status)}
                            </Pill>
                          </div>
                          <p className="mt-2 text-xs text-zinc-500">
                            Expires {new Date(invite.expires_at).toLocaleDateString()}
                          </p>
                          {invite.last_sent_at && (
                            <p className="mt-1 text-xs text-zinc-600">
                              Last sent {new Date(invite.last_sent_at).toLocaleDateString()}
                            </p>
                          )}
                        </div>
                        <div className="flex flex-wrap gap-2">
                          {lastGeneratedLink && (
                            <button
                              className="rounded-full border border-white/10 px-3 py-2 text-xs font-medium text-zinc-300 transition hover:bg-white/[0.06]"
                              onClick={() => onCopyInviteLink(lastGeneratedLink)}
                              type="button"
                            >
                              Copy Invite Link
                            </button>
                          )}
                          <button
                            className="rounded-full border border-white/10 px-3 py-2 text-xs font-medium text-zinc-300 transition hover:bg-white/[0.06] disabled:cursor-not-allowed disabled:opacity-50"
                            disabled={!canChangeInvite}
                            onClick={() => onResendInvite(invite)}
                            type="button"
                          >
                            Resend Invite
                          </button>
                          <button
                            className="rounded-full border border-white/10 px-3 py-2 text-xs font-medium text-zinc-300 transition hover:bg-white/[0.06] disabled:cursor-not-allowed disabled:opacity-50"
                            disabled={!canChangeInvite}
                            onClick={() => onCancelInvite(invite)}
                            type="button"
                          >
                            Cancel Invite
                          </button>
                        </div>
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </Card>

          <Card className="space-y-4">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-lg font-semibold text-[#fff5dc]">
                  Staff list
                </h2>
                <p className="mt-1 text-sm text-zinc-500">
                  Add people and control what each person can view or manage.
                </p>
              </div>
              {mutationState.status === "success" && (
                <Pill tone="good">{mutationState.message}</Pill>
              )}
            </div>

            {staffListLoading ? (
              <div className="grid gap-3 md:grid-cols-2">
                {[0, 1, 2].map((item) => (
                  <div
                    className="h-32 animate-pulse rounded-2xl border border-white/10 bg-white/[0.035]"
                    key={item}
                  />
                ))}
              </div>
            ) : !listState.ok ? (
              <SafeMessage
                message="Could not load staff. Refresh and try again."
                title="Staff list unavailable"
                tone="error"
              />
            ) : listState.data.members.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-white/15 bg-black/30 p-6 text-center">
                <h3 className="text-lg font-semibold text-[#fff5dc]">
                  No staff yet
                </h3>
                <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-zinc-500">
                  Add your first staff member and give access only to the parts
                  of the business they need.
                </p>
                <button
                  className="mt-5 rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
                  disabled={!canManage}
                  onClick={onStartCreateStaff}
                  type="button"
                >
                  Add Staff
                </button>
              </div>
            ) : (
              <div className="grid gap-3 lg:grid-cols-2">
                {listState.data.members.map((member) => {
                  const granted = STAFF_PERMISSION_AREAS.filter((area) =>
                    hasStaffPermission(member.permissions, area.key, "view"),
                  );
                  return (
                    <article
                      className="rounded-2xl border border-white/[0.08] bg-white/[0.03] p-4"
                      key={member.id}
                    >
                      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <h3 className="text-base font-semibold text-[#fff5dc]">
                              {member.name}
                            </h3>
                            <Pill
                              tone={
                                member.status === "active"
                                  ? "good"
                                  : member.status === "archived"
                                    ? "warn"
                                    : "neutral"
                              }
                            >
                              {member.status}
                            </Pill>
                          </div>
                          <p className="mt-1 text-xs font-medium text-[#d7b56d]">
                            {roleLabel(member.role)}
                          </p>
                          <p className="mt-2 text-sm text-zinc-400">
                            {[member.email, member.phone]
                              .filter(Boolean)
                              .join(" / ") || "No contact added"}
                          </p>
                        </div>
                        <div className="flex flex-wrap gap-2">
                          <button
                            className="rounded-full border border-white/10 px-3 py-2 text-xs font-medium text-zinc-300 transition hover:bg-white/[0.06]"
                            onClick={() => onStartEditStaff(member)}
                            type="button"
                          >
                            Edit
                          </button>
                          {member.status === "archived" ? (
                            <button
                              className="rounded-full border border-emerald-400/25 bg-emerald-400/10 px-3 py-2 text-xs font-medium text-emerald-200 transition hover:bg-emerald-400/15"
                              onClick={() => onRestoreStaff(member)}
                              type="button"
                            >
                              Restore
                            </button>
                          ) : (
                            <button
                              className="rounded-full border border-red-400/25 bg-red-400/10 px-3 py-2 text-xs font-medium text-red-200 transition hover:bg-red-400/15"
                              onClick={() => onArchiveStaff(member)}
                              type="button"
                            >
                              Archive
                            </button>
                          )}
                        </div>
                      </div>
                      <div className="mt-4 flex flex-wrap gap-2">
                        {granted.length > 0 ? (
                          granted.slice(0, 6).map((area) => (
                            <span
                              className="rounded-full border border-white/10 bg-black/30 px-3 py-1 text-[11px] text-zinc-300"
                              key={area.key}
                            >
                              {area.label}
                            </span>
                          ))
                        ) : (
                          <span className="text-xs text-zinc-500">
                            No areas selected yet.
                          </span>
                        )}
                      </div>
                    </article>
                  );
                })}
              </div>
            )}
          </Card>
        </>
      )}
    </div>
  );
}

function MoneyDashboard({
  editingTransaction,
  form,
  formMode,
  isWorkspaceVerified,
  canManageMoney,
  mutationState,
  onCancelForm,
  onDeleteTransaction,
  onEditTransaction,
  onFormChange,
  onMarkPaid,
  onPaymentMethodFilterChange,
  onSearchChange,
  onStartCreateTransaction,
  onStatusFilterChange,
  onSubmitForm,
  onTabChange,
  onTypeFilterChange,
  paymentMethodFilter,
  search,
  statusFilter,
  summaryState,
  tab,
  transactionListState,
  typeFilter,
}: {
  editingTransaction: MoneyTransactionSummary | null;
  form: MoneyFormState;
  formMode: "closed" | "create" | "edit";
  isWorkspaceVerified: boolean;
  canManageMoney: boolean;
  mutationState: MutationState;
  onCancelForm: () => void;
  onDeleteTransaction: (transaction: MoneyTransactionSummary) => void;
  onEditTransaction: (transaction: MoneyTransactionSummary) => void;
  onFormChange: (nextForm: MoneyFormState) => void;
  onMarkPaid: (transaction: MoneyTransactionSummary) => void;
  onPaymentMethodFilterChange: (method: MoneyPaymentMethod | "all") => void;
  onSearchChange: (search: string) => void;
  onStartCreateTransaction: (
    type: MoneyTransactionType,
    status?: MoneyTransactionStatus,
  ) => void;
  onStatusFilterChange: (status: MoneyTransactionStatus | "all") => void;
  onSubmitForm: () => void;
  onTabChange: (tab: MoneyTab) => void;
  onTypeFilterChange: (type: MoneyTransactionType | "all") => void;
  paymentMethodFilter: MoneyPaymentMethod | "all";
  search: string;
  statusFilter: MoneyTransactionStatus | "all";
  summaryState: ApiResult<MoneySummaryResponse> | { status: "loading" };
  tab: MoneyTab;
  transactionListState:
    | ApiResult<MoneyTransactionListResponse>
    | { status: "loading" };
  typeFilter: MoneyTransactionType | "all";
}) {
  const labels = moneyCopy();
  const transactionsReady =
    transactionListState.status !== "loading" && transactionListState.ok;
  const transactions = transactionsReady
    ? transactionListState.data.transactions
    : [];
  const canWrite = isWorkspaceVerified && canManageMoney;
  const visibleTransactions = transactions.filter((transaction) => {
    if (tab === "pending") {
      return transaction.status === "pending";
    }
    if (tab === "expenses") {
      return transaction.type === "expense" || transaction.type === "payable";
    }
    return true;
  });
  const summary =
    summaryState.status !== "loading" && summaryState.ok
      ? summaryState.data
      : null;
  const customerDues = transactions.filter(
    (transaction) =>
      transaction.type === "receivable" && transaction.status === "pending",
  );
  const supplierDues = transactions.filter(
    (transaction) =>
      transaction.type === "payable" && transaction.status === "pending",
  );
  const tabTransactions =
    tab === "overview"
      ? visibleTransactions.slice(0, 4)
      : tab === "reports"
        ? []
        : visibleTransactions;

  return (
    <div className="space-y-5">
      <section className="relative overflow-hidden rounded-[1.5rem] border border-white/10 bg-black/70 p-5 shadow-[0_20px_70px_rgba(0,0,0,0.28)] sm:p-6">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_90%_0%,rgba(143,92,255,0.18),transparent_26%),linear-gradient(180deg,rgba(255,255,255,0.035),transparent)]" />
        <div className="relative flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h2 className="text-2xl font-semibold tracking-[-0.04em] text-white sm:text-3xl">
              {labels.title}
            </h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-zinc-400">
              {labels.subtitle}
            </p>
          </div>
          <button
            className="inline-flex w-fit rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
            disabled={!canWrite || mutationState.status === "loading"}
            onClick={() => onStartCreateTransaction("income", "paid")}
            type="button"
          >
            {labels.primaryAction}
          </button>
        </div>
      </section>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
        <MoneyMetricCard
          label={labels.todayPayment}
          value={formatMoneyAmount(summary?.today_collection ?? "0")}
        />
        <MoneyMetricCard
          label={labels.todayExpense}
          value={formatMoneyAmount(summary?.today_expenses ?? "0")}
        />
        <MoneyMetricCard
          label={labels.customerDue}
          value={formatMoneyAmount(summary?.pending_from_customers ?? "0")}
        />
        <MoneyMetricCard
          label={labels.supplierBill}
          value={formatMoneyAmount(summary?.supplier_dues ?? "0")}
        />
        <MoneyMetricCard
          label={labels.thisMonthPayment}
          value={formatMoneyAmount(summary?.month_collection ?? "0")}
        />
      </section>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <MoneyActionCard
          disabled={!canWrite || mutationState.status === "loading"}
          label={labels.addPayment}
          note={labels.formHelp}
          onClick={() => onStartCreateTransaction("income", "paid")}
        />
        <MoneyActionCard
          disabled={!canWrite || mutationState.status === "loading"}
          label={labels.addExpense}
          note="Stock purchase, rent, salary, transport."
          onClick={() => onStartCreateTransaction("expense", "paid")}
        />
        <MoneyActionCard
          disabled={!canWrite || mutationState.status === "loading"}
          label={labels.addCustomerDue}
          note={labels.customerDueHint}
          onClick={() => onStartCreateTransaction("receivable", "pending")}
        />
        <MoneyActionCard
          disabled={!canWrite || mutationState.status === "loading"}
          label={labels.addSupplierBill}
          note={labels.supplierBillHint}
          onClick={() => onStartCreateTransaction("payable", "pending")}
        />
      </section>

      {formMode !== "closed" && (
        <MoneyTransactionForm
          editingTransaction={editingTransaction}
          form={form}
          formMode={formMode}
          mutationState={mutationState}
          onCancel={onCancelForm}
          onChange={onFormChange}
          onSubmit={onSubmitForm}
        />
      )}

      <Card className="border-white/10 bg-white/[0.035] p-4 shadow-[0_20px_70px_rgba(0,0,0,0.28)] sm:p-5">
        <div className="flex flex-col gap-4 xl:flex-row xl:items-center xl:justify-between">
          <div className="flex flex-wrap gap-2">
            {(["overview", "transactions", "pending", "expenses", "reports"] as MoneyTab[]).map((item) => (
              <button
                className={`rounded-full px-4 py-2 text-xs font-semibold transition ${
                  tab === item
                    ? "bg-white text-black"
                    : "border border-white/10 bg-white/[0.04] text-zinc-300 hover:border-white/25"
                }`}
                key={item}
                onClick={() => onTabChange(item)}
                type="button"
              >
                {moneyTabLabel(item)}
              </button>
            ))}
          </div>
          <div className="grid gap-3 lg:grid-cols-[minmax(220px,1fr)_150px_150px_150px] xl:min-w-[720px]">
            <input
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
              onChange={(event) => onSearchChange(event.target.value)}
              placeholder={labels.searchPlaceholder}
              value={search}
            />
            <select
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
              onChange={(event) =>
                onTypeFilterChange(event.target.value as MoneyTransactionType | "all")
              }
              value={typeFilter}
            >
              <option value="all">{labels.allTypes}</option>
              {moneyTransactionTypes.map((type) => (
                <option key={type} value={type}>
                  {moneyTypeLabel(type)}
                </option>
              ))}
            </select>
            <select
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
              onChange={(event) =>
                onStatusFilterChange(event.target.value as MoneyTransactionStatus | "all")
              }
              value={statusFilter}
            >
              <option value="all">{labels.allStatus}</option>
              {moneyTransactionStatuses.map((status) => (
                <option key={status} value={status}>
                  {status === "paid"
                    ? labels.paid
                    : status === "pending"
                      ? labels.pending
                      : status === "failed"
                        ? labels.failed
                        : labels.cancelled}
                </option>
              ))}
            </select>
            <select
              className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
              onChange={(event) =>
                onPaymentMethodFilterChange(
                  event.target.value as MoneyPaymentMethod | "all",
                )
              }
              value={paymentMethodFilter}
            >
              <option value="all">{labels.allMethods}</option>
              {moneyPaymentMethods.map((method) => (
                <option key={method} value={method}>
                  {moneyMethodLabel(method)}
                </option>
              ))}
            </select>
          </div>
        </div>

        {tab === "pending" && (
          <div className="mt-5 grid gap-3 md:grid-cols-2">
            <div className="rounded-[1.5rem] border border-white/10 bg-black/35 p-5">
              <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
                {labels.customerDue}
              </p>
              <p className="mt-2 text-sm text-zinc-400">
                {labels.customerDueHint}
              </p>
              <p className="mt-4 text-2xl font-semibold text-white">
                {customerDues.length}
              </p>
            </div>
            <div className="rounded-[1.5rem] border border-white/10 bg-black/35 p-5">
              <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
                {labels.supplierBill}
              </p>
              <p className="mt-2 text-sm text-zinc-400">
                {labels.supplierBillHint}
              </p>
              <p className="mt-4 text-2xl font-semibold text-white">
                {supplierDues.length}
              </p>
            </div>
          </div>
        )}

        <MutationNotice state={mutationState} />

        <div className="mt-5">
          {transactionListState.status === "loading" ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message="Loading money records."
                title="Loading payments"
                tone="neutral"
              />
            </Card>
          ) : !transactionListState.ok ? (
            <Card className="border-white/10 bg-black/35">
              <SafeMessage
                message={compactServiceMessage(transactionListState.message)}
                title="Money records unavailable"
                tone="warn"
              />
            </Card>
          ) : tab === "reports" ? (
            <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-5">
                <MoneyMetricCard
                label={labels.todayPayment}
                value={formatMoneyAmount(summary?.today_collection ?? "0")}
              />
              <MoneyMetricCard
                label={labels.todayExpense}
                value={formatMoneyAmount(summary?.today_expenses ?? "0")}
              />
              <MoneyMetricCard
                label={labels.customerDue}
                value={formatMoneyAmount(summary?.pending_from_customers ?? "0")}
              />
              <MoneyMetricCard
                label={labels.supplierBill}
                value={formatMoneyAmount(summary?.supplier_dues ?? "0")}
              />
              <MoneyMetricCard
                label={labels.thisMonthPayment}
                value={formatMoneyAmount(summary?.month_collection ?? "0")}
              />
            </div>
          ) : tabTransactions.length === 0 ? (
            <Card className="border-white/10 bg-black/35 p-8">
              <p className="text-[10px] font-semibold uppercase tracking-[0.28em] text-[#d7b56d]">
                Nothing here yet
              </p>
              <h3 className="mt-3 text-2xl font-semibold tracking-[-0.04em] text-[#fff5dc]">
                {moneyEmptyTitle(tab)}
              </h3>
              <p className="mt-3 max-w-xl text-sm leading-6 text-zinc-500">
                {labels.formHelp}
              </p>
            </Card>
          ) : (
            <div className="grid gap-4 xl:grid-cols-2">
              {tabTransactions.map((transaction) => (
                <MoneyTransactionCard
                  canManage={canManageMoney}
                  key={transaction.id}
                  onDelete={onDeleteTransaction}
                  onEdit={onEditTransaction}
                  onMarkPaid={onMarkPaid}
                  transaction={transaction}
                />
              ))}
            </div>
          )}
        </div>
      </Card>
    </div>
  );
}

type MoneyTab = "overview" | "transactions" | "pending" | "expenses" | "reports";

function MoneyActionCard({
  disabled,
  label,
  note,
  onClick,
}: {
  disabled: boolean;
  label: string;
  note: string;
  onClick: () => void;
}) {
  return (
    <button
      className="group rounded-[1.35rem] border border-white/10 bg-white/[0.035] p-4 text-left transition hover:-translate-y-0.5 hover:border-[#8f5cff]/50 hover:bg-white/[0.06] disabled:cursor-not-allowed disabled:opacity-50 disabled:hover:translate-y-0"
      disabled={disabled}
      onClick={onClick}
      type="button"
    >
      <span className="inline-flex h-9 w-9 items-center justify-center rounded-full border border-white/10 bg-black/45 text-sm font-semibold text-[#d7b56d] transition group-hover:border-[#d7b56d]/45">
        +
      </span>
      <span className="mt-4 block text-base font-semibold text-[#fff5dc]">
        {label}
      </span>
      <span className="mt-2 block text-xs leading-5 text-zinc-500">
        {note}
      </span>
    </button>
  );
}

function MoneyMetricCard({
  className = "",
  label,
  value,
}: {
  className?: string;
  label: string;
  value: string;
}) {
  return (
    <div className={`rounded-[1.5rem] border border-white/10 bg-white/[0.04] p-5 ${className}`}>
      <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-zinc-500">
        {label}
      </p>
      <p className="mt-3 text-2xl font-semibold tracking-[-0.04em] text-white">
        {value}
      </p>
    </div>
  );
}

function MoneyTransactionForm({
  editingTransaction,
  form,
  formMode,
  mutationState,
  onCancel,
  onChange,
  onSubmit,
}: {
  editingTransaction: MoneyTransactionSummary | null;
  form: MoneyFormState;
  formMode: "create" | "edit";
  mutationState: MutationState;
  onCancel: () => void;
  onChange: (nextForm: MoneyFormState) => void;
  onSubmit: () => void;
}) {
  const labels = moneyCopy();
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <form
      className="mt-5 rounded-[1.5rem] border border-white/10 bg-black/40 p-5"
      onSubmit={handleSubmit}
    >
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h4 className="text-lg font-semibold text-[#fff5dc]">
            {formMode === "edit" ? "Edit payment" : labels.addPaymentBill}
          </h4>
          <p className="mt-1 text-xs text-zinc-500">
            {editingTransaction
              ? "Update this payment history item."
              : labels.formHelp}
          </p>
        </div>
        <Pill tone={form.status === "paid" ? "good" : "warn"}>
          {form.status === "paid" ? labels.paid : form.status === "pending" ? labels.pending : titleCase(form.status)}
        </Pill>
      </div>
      <div className="mt-5 grid gap-3 md:grid-cols-2 xl:grid-cols-4">
        <select
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({ ...form, type: event.target.value as MoneyTransactionType })
          }
          value={form.type}
        >
          {moneyTransactionTypes.map((type) => (
            <option key={type} value={type}>
              {moneyTypeLabel(type)}
            </option>
          ))}
        </select>
        <select
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({ ...form, status: event.target.value as MoneyTransactionStatus })
          }
          value={form.status}
        >
          {moneyTransactionStatuses.map((status) => (
            <option key={status} value={status}>
              {status === "paid"
                ? labels.paid
                : status === "pending"
                  ? labels.pending
                  : status === "failed"
                    ? labels.failed
                    : labels.cancelled}
            </option>
          ))}
        </select>
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
          min="0"
          onChange={(event) => onChange({ ...form, amount: event.target.value })}
          placeholder={labels.amount}
          required
          step="0.01"
          type="number"
          value={form.amount}
        />
        <select
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({ ...form, payment_method: event.target.value as MoneyPaymentMethod })
          }
          value={form.payment_method}
        >
          {moneyPaymentMethods.map((method) => (
            <option key={method} value={method}>
              {moneyMethodLabel(method)}
            </option>
          ))}
        </select>
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({ ...form, counterparty_name: event.target.value })
          }
          placeholder="Royal Hotel"
          value={form.counterparty_name}
        />
        <select
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({
              ...form,
              counterparty_type: event.target.value as MoneyCounterpartyType | "",
            })
          }
          value={form.counterparty_type}
        >
          <option value="">{labels.customerSupplier}</option>
          <option value="customer">Customer</option>
          <option value="supplier">Supplier</option>
          <option value="other">Other</option>
        </select>
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none placeholder:text-zinc-600 focus:border-[#8f5cff]/70"
          onChange={(event) => onChange({ ...form, category: event.target.value })}
          placeholder="Chicken supply / Stock purchase / Transport"
          value={form.category}
        />
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) =>
            onChange({ ...form, transaction_date: event.target.value })
          }
          required
          type="date"
          value={form.transaction_date}
        />
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none focus:border-[#8f5cff]/70"
          onChange={(event) => onChange({ ...form, due_date: event.target.value })}
          type="date"
          value={form.due_date}
        />
        <input
          className="rounded-2xl border border-white/10 bg-black/50 px-4 py-3 text-sm text-white outline-none placeholder:text-zinc-600 focus:border-[#8f5cff]/70 md:col-span-2 xl:col-span-3"
          onChange={(event) => onChange({ ...form, note: event.target.value })}
          placeholder={labels.note}
          value={form.note}
        />
      </div>
      <div className="mt-5 flex flex-wrap gap-3">
        <button
          className="rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:bg-zinc-200 disabled:cursor-not-allowed disabled:opacity-50"
          disabled={mutationState.status === "loading"}
          type="submit"
        >
          {formMode === "edit" ? "Save changes" : moneyLanguage === "hinglish" ? "Save Karo" : "Save"}
        </button>
        <button
          className="rounded-full border border-white/10 px-5 py-3 text-sm font-semibold text-white transition hover:border-white/30"
          onClick={onCancel}
          type="button"
        >
          Cancel
        </button>
      </div>
    </form>
  );
}

function MoneyTransactionCard({
  canManage,
  onDelete,
  onEdit,
  onMarkPaid,
  transaction,
}: {
  canManage: boolean;
  onDelete: (transaction: MoneyTransactionSummary) => void;
  onEdit: (transaction: MoneyTransactionSummary) => void;
  onMarkPaid: (transaction: MoneyTransactionSummary) => void;
  transaction: MoneyTransactionSummary;
}) {
  const labels = moneyCopy();
  const title =
    transaction.counterparty_name ??
    transaction.category ??
    moneyTypeLabel(transaction.type);

  return (
    <article className="rounded-[1.5rem] border border-white/10 bg-black/35 p-5 transition hover:border-[#8f5cff]/45 hover:bg-white/[0.05]">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-[0.24em] text-[#d7b56d]">
            {moneyTypeLabel(transaction.type)} · {moneyMethodLabel(transaction.payment_method)}
          </p>
          <h4 className="mt-2 text-xl font-semibold tracking-[-0.03em] text-[#fff5dc]">
            {title}
          </h4>
        </div>
        <Pill tone={moneyStatusTone(transaction.status)}>
          {transaction.status === "paid"
            ? labels.paid
            : transaction.status === "pending"
              ? labels.pending
              : transaction.status === "failed"
                ? labels.failed
                : labels.cancelled}
        </Pill>
      </div>
      <p className="mt-4 text-3xl font-semibold tracking-[-0.04em] text-white">
        {formatMoneyAmount(transaction.amount, transaction.currency)}
      </p>
      <div className="mt-4 grid gap-2 text-xs text-zinc-500 sm:grid-cols-2">
        <span>Date: {transaction.transaction_date}</span>
        <span>Due: {transaction.due_date ?? "Not set"}</span>
        <span>{labels.category}: {transaction.category ?? "General"}</span>
        <span>For: {transaction.counterparty_type ? titleCase(transaction.counterparty_type) : "Not set"}</span>
      </div>
      {transaction.note && (
        <p className="mt-4 rounded-2xl border border-white/10 bg-white/[0.035] p-3 text-sm leading-6 text-zinc-400">
          {transaction.note}
        </p>
      )}
      {canManage && (
      <div className="mt-5 flex flex-wrap gap-2">
        {transaction.status === "pending" && (
          <button
            className="rounded-full bg-white px-4 py-2 text-xs font-semibold text-black transition hover:bg-zinc-200"
            onClick={() => onMarkPaid(transaction)}
            type="button"
          >
            Mark as paid
          </button>
        )}
        <button
          className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:border-white/30"
          onClick={() => onEdit(transaction)}
          type="button"
        >
          Edit
        </button>
        <button
          className="rounded-full border border-white/10 px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:border-rose-300/40 hover:text-rose-100"
          onClick={() => onDelete(transaction)}
          type="button"
        >
          Delete
        </button>
      </div>
      )}
    </article>
  );
}

function DocumentsDashboard({
  documentListState,
  documentMutationState,
  documentCategoryFilter,
  isWorkspaceVerified,
  canManageDocuments,
  onCategoryFilterChange,
  onDeleteDocument,
}: {
  documentListState: ApiResult<BusinessDocumentListResponse> | { status: "loading" };
  documentMutationState: MutationState;
  documentCategoryFilter: BusinessDocumentCategory | "All";
  isWorkspaceVerified: boolean;
  canManageDocuments: boolean;
  onCategoryFilterChange: (category: BusinessDocumentCategory | "All") => void;
  onDeleteDocument: (document: BusinessDocumentSummary) => void;
}) {
  const documentsReady = documentListState.status !== "loading" && documentListState.ok;
  const documents = documentsReady ? documentListState.data.documents : [];
  const totalSizeBytes = documents.reduce(
    (total, document) => total + (document.size_bytes ?? 0),
    0,
  );
  const selectedCategoryLabel =
    documentCategoryFilter === "All" ? "All categories" : documentCategoryFilter;

  return (
    <div className="space-y-6">
      <section className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-[#050505] p-6 shadow-[0_30px_120px_rgba(0,0,0,0.45)] md:p-8">
        <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_20%_10%,rgba(143,92,255,0.28),transparent_34%),radial-gradient(circle_at_90%_15%,rgba(255,255,255,0.08),transparent_28%)]" />
        <div className="pointer-events-none absolute inset-x-0 bottom-0 h-px bg-gradient-to-r from-transparent via-[#8f5cff]/60 to-transparent" />

        <div className="relative grid gap-8 lg:grid-cols-[1.1fr_0.9fr] lg:items-end">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.34em] text-[#b895ff]">
              Documents / Knowledge Base
            </p>
            <h2 className="mt-4 max-w-2xl text-4xl font-semibold tracking-[-0.06em] text-white md:text-5xl">
              Business files organized for your workspace.
            </h2>
            <p className="mt-4 max-w-xl text-sm leading-6 text-zinc-400">
              Review uploaded files, filter by category, and manage the source library that will prepare future AI reading.
            </p>
            <div className="mt-6 flex flex-wrap gap-3">
              {canManageDocuments && (
              <Link
                className="inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
                href="/business-documents"
              >
                Upload or manage documents
              </Link>
              )}
              <Pill tone={isWorkspaceVerified ? "good" : "warn"}>
                {isWorkspaceVerified ? "Workspace active" : "Workspace needed"}
              </Pill>
            </div>
          </div>

          <div className="grid gap-3 sm:grid-cols-3 lg:grid-cols-1 xl:grid-cols-3">
            {[
              ["Files", documentsReady ? String(documents.length) : "Loading"],
              ["Category", selectedCategoryLabel],
              ["Library size", documents.length ? formatFileSize(totalSizeBytes) : "Empty"],
            ].map(([label, value]) => (
              <div
                className="rounded-3xl border border-white/10 bg-white/[0.045] p-4 backdrop-blur"
                key={label}
              >
                <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-500">
                  {label}
                </p>
                <p className="mt-3 text-lg font-semibold text-[#fff5dc]">{value}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="rounded-[2rem] border border-white/10 bg-[#080808] p-5 shadow-[0_24px_90px_rgba(0,0,0,0.34)] md:p-6">
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-[0.3em] text-[#d7b56d]">
              Library
            </p>
            <h3 className="mt-3 text-2xl font-semibold tracking-[-0.04em] text-white">
              Workspace documents
            </h3>
            <p className="mt-2 max-w-xl text-sm leading-6 text-zinc-500">
              Filter by category, check upload status, and remove files that no longer belong in this workspace.
            </p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
            <label className="min-w-[220px] space-y-2 text-xs text-zinc-400">
              <span>Category</span>
              <select
                className="w-full rounded-full border border-white/10 bg-black/70 px-4 py-3 text-sm text-white outline-none transition focus:border-[#8f5cff]/70"
                onChange={(event) =>
                  onCategoryFilterChange(event.target.value as BusinessDocumentCategory | "All")
                }
                value={documentCategoryFilter}
              >
                {documentCategories.map((category) => (
                  <option key={category} value={category}>
                    {category}
                  </option>
                ))}
              </select>
            </label>
            {canManageDocuments && (
            <Link
              className="rounded-full border border-white/15 bg-white/[0.04] px-4 py-3 text-center text-sm font-semibold text-zinc-100 transition hover:-translate-y-0.5 hover:border-[#8f5cff]/50 hover:text-white"
              href="/business-documents"
            >
              Manage uploads
            </Link>
            )}
          </div>
        </div>

        {documentMutationState.status !== "idle" && (
          <p
            className={`mt-5 rounded-3xl border px-4 py-3 text-sm ${
              documentMutationState.status === "error"
                ? "border-rose-300/30 bg-rose-500/10 text-rose-100"
                : "border-[#8f5cff]/35 bg-[#8f5cff]/10 text-[#f1eaff]"
            }`}
          >
            {documentMutationState.message}
          </p>
        )}

        {documentListState.status === "loading" ? (
          <div className="mt-6 grid gap-4 xl:grid-cols-2">
            {[0, 1, 2, 3].map((item) => (
              <div
                className="h-36 animate-pulse rounded-3xl border border-white/10 bg-white/[0.035]"
                key={item}
              />
            ))}
          </div>
        ) : !documentListState.ok ? (
          <div className="mt-6">
            <SafeMessage
              message={compactServiceMessage(documentListState.message)}
              title="Documents unavailable"
              tone="error"
            />
          </div>
        ) : documents.length === 0 ? (
          <div className="mt-6 rounded-[2rem] border border-dashed border-white/15 bg-black/45 p-8 text-center">
            <p className="text-xl font-semibold tracking-[-0.03em] text-white">
              No documents in this view.
            </p>
            <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-zinc-500">
              Upload workspace files from Business Documents, then return here to review and manage them.
            </p>
            {canManageDocuments && (
            <Link
              className="mt-6 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
              href="/business-documents"
            >
              Upload documents
            </Link>
            )}
          </div>
        ) : (
          <div className="mt-6 grid gap-4 xl:grid-cols-2">
            {documents.map((document) => (
              <article
                className="group rounded-[1.75rem] border border-white/10 bg-[linear-gradient(145deg,rgba(255,255,255,0.055),rgba(255,255,255,0.018))] p-5 transition hover:-translate-y-1 hover:border-[#8f5cff]/40 hover:shadow-[0_20px_80px_rgba(143,92,255,0.14)]"
                key={document.id}
              >
                <div className="flex h-full flex-col justify-between gap-5">
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0">
                      <p className="truncate text-base font-semibold tracking-[-0.02em] text-white">
                        {document.title || document.file_name}
                      </p>
                      <p className="mt-1 truncate text-xs text-zinc-500">
                        {document.file_name}
                      </p>
                    </div>
                    <Pill tone="good">Uploaded</Pill>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-3">
                    <div className="rounded-2xl border border-white/10 bg-black/35 p-3">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-600">
                        Category
                      </p>
                      <p className="mt-2 text-xs font-semibold text-[#f6e9c7]">
                        {document.category}
                      </p>
                    </div>
                    <div className="rounded-2xl border border-white/10 bg-black/35 p-3">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-600">
                        Size
                      </p>
                      <p className="mt-2 text-xs font-semibold text-zinc-200">
                        {formatFileSize(document.size_bytes)}
                      </p>
                    </div>
                    <div className="rounded-2xl border border-white/10 bg-black/35 p-3">
                      <p className="text-[10px] font-semibold uppercase tracking-[0.22em] text-zinc-600">
                        AI status
                      </p>
                      <p className="mt-2 text-xs font-semibold text-zinc-200">
                        Reading later
                      </p>
                    </div>
                  </div>

                  <div className="flex flex-col gap-3 border-t border-white/10 pt-4 sm:flex-row sm:items-center sm:justify-between">
                    <p className="text-xs leading-5 text-zinc-500">
                      Stored as workspace metadata. Full document reading connects in a later AI phase.
                    </p>
                    {canManageDocuments && (
                    <button
                      className="shrink-0 rounded-full border border-white/15 bg-white/[0.04] px-4 py-2 text-xs font-semibold text-zinc-100 transition hover:border-rose-300/40 hover:text-rose-100"
                      onClick={() => onDeleteDocument(document)}
                      type="button"
                    >
                      Delete
                    </button>
                    )}
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}

export function ModuleDetailClient({
  module,
}: {
  module: BusinessModuleShellItem;
}) {
  const [userState, setUserState] =
    useState<DashboardContextState>(initialState);
  const [workspaceState, setWorkspaceState] =
    useState<DashboardContextState>(initialState);
  const [businessSetup, setBusinessSetup] = useState<BusinessSetupState>(null);
  const [setupResolution, setSetupResolution] =
    useState<SetupResolutionState>("loading");
  const [documentsSetupComplete, setDocumentsSetupComplete] = useState(false);
  const [crmState, setCrmState] = useState<
    ApiResult<CrmFoundationResponse> | { status: "loading" }
  >({ status: "loading" });
  const [clientHubListState, setClientHubListState] = useState<
    ApiResult<ClientHubClientListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [catalogState, setCatalogState] = useState<
    ApiResult<CatalogFoundationResponse> | { status: "loading" }
  >({ status: "loading" });
  const [catalogProductListState, setCatalogProductListState] = useState<
    ApiResult<CatalogProductListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [catalogCategoryListState, setCatalogCategoryListState] = useState<
    ApiResult<CatalogCategoryListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [documentListState, setDocumentListState] = useState<
    ApiResult<BusinessDocumentListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [documentCategoryFilter, setDocumentCategoryFilter] =
    useState<BusinessDocumentCategory | "All">("All");
  const [documentMutationState, setDocumentMutationState] =
    useState<MutationState>({ status: "idle" });
  const [chatMessages, setChatMessages] = useState<AiBrainMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatState, setChatState] = useState<MutationState>({ status: "idle" });
  const [conversationId] = useState(() => `local-${Date.now()}`);
  const [studioActiveCategory, setStudioActiveCategory] =
    useState<StudioCategory>("auto");
  const [studioSelectedContentType, setStudioSelectedContentType] =
    useState<StudioContentType>(studioContentTypes[0]);
  const [studioForm, setStudioForm] = useState<StudioFormState>(() =>
    emptyStudioForm(),
  );
  const [studioOutput, setStudioOutput] = useState<StudioOutput | null>(null);
  const [studioRecentOutputs, setStudioRecentOutputs] = useState<StudioOutput[]>([]);
  const [studioCommand, setStudioCommand] = useState("");
  const [studioMessages, setStudioMessages] = useState<StudioChatMessage[]>([]);
  const [studioAdvancedOpen, setStudioAdvancedOpen] = useState(false);
  const [studioToolsOpen, setStudioToolsOpen] = useState(false);
  const [studioGenerationType, setStudioGenerationType] =
    useState<StudioGenerationType>("auto");
  const [studioBrandVoice, setStudioBrandVoice] =
    useState<StudioBrandVoiceState>(emptyStudioBrandVoice);
  const [studioCampaignMode, setStudioCampaignMode] = useState(false);
  const [studioSavedOutputs, setStudioSavedOutputs] = useState<StudioSavedOutput[]>([]);
  const [studioSelectedTemplate, setStudioSelectedTemplate] = useState<string | null>(null);
  const [studioSelectedProduct, setStudioSelectedProduct] =
    useState<CatalogProductSummary | null>(null);
  const [studioMutationState, setStudioMutationState] =
    useState<MutationState>({ status: "idle" });
  const [assetListState, setAssetListState] = useState<
    ApiResult<AiAssetListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [assetMutationState, setAssetMutationState] =
    useState<MutationState>({ status: "idle" });
  const [assetSearch, setAssetSearch] = useState("");
  const [assetFilter, setAssetFilter] = useState<AiAssetFilter>("all");
  const [assetSort, setAssetSort] = useState<AiAssetSort>("newest");
  const [assetViewMode, setAssetViewMode] = useState<AiAssetViewMode>("grid");
  const [selectedAsset, setSelectedAsset] = useState<AiAssetSummary | null>(null);
  const [productFormMode, setProductFormMode] = useState<
    "closed" | "create" | "edit"
  >("closed");
  const [editingProduct, setEditingProduct] =
    useState<CatalogProductSummary | null>(null);
  const [productForm, setProductForm] =
    useState<ProductFormState>(emptyProductForm);
  const [mutationState, setMutationState] = useState<MutationState>({
    status: "idle",
  });
  const [productSearch, setProductSearch] = useState("");
  const [productCategoryFilter, setProductCategoryFilter] = useState("all");
  const [productStatusFilter, setProductStatusFilter] = useState("all");
  const [categoryFormMode, setCategoryFormMode] = useState<
    "closed" | "create" | "edit"
  >("closed");
  const [editingCategory, setEditingCategory] =
    useState<CatalogCategorySummary | null>(null);
  const [categoryForm, setCategoryForm] =
    useState<CategoryFormState>(emptyCategoryForm);
  const [categoryMutationState, setCategoryMutationState] =
    useState<MutationState>({ status: "idle" });
  const [clientHubMutationState, setClientHubMutationState] =
    useState<MutationState>({ status: "idle" });
  const [clientHubFormMode, setClientHubFormMode] = useState<
    "closed" | "create" | "edit"
  >("closed");
  const [editingClient, setEditingClient] =
    useState<ClientHubClient | null>(null);
  const [clientHubForm, setClientHubForm] =
    useState<ClientHubFormState>(emptyClientHubForm);
  const [clientHubSearch, setClientHubSearch] = useState("");
  const [clientHubTypeFilter, setClientHubTypeFilter] = useState<
    ClientHubClientType | "all"
  >("all");
  const [clientHubStatusFilter, setClientHubStatusFilter] = useState<
    ClientHubClientStatus | "all"
  >("all");
  const [moneyTransactionListState, setMoneyTransactionListState] = useState<
    ApiResult<MoneyTransactionListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [moneySummaryState, setMoneySummaryState] = useState<
    ApiResult<MoneySummaryResponse> | { status: "loading" }
  >({ status: "loading" });
  const [moneyMutationState, setMoneyMutationState] =
    useState<MutationState>({ status: "idle" });
  const [moneyFormMode, setMoneyFormMode] = useState<
    "closed" | "create" | "edit"
  >("closed");
  const [editingMoneyTransaction, setEditingMoneyTransaction] =
    useState<MoneyTransactionSummary | null>(null);
  const [moneyForm, setMoneyForm] = useState<MoneyFormState>(() =>
    emptyMoneyForm(),
  );
  const [moneyTab, setMoneyTab] = useState<MoneyTab>("overview");
  const [moneySearch, setMoneySearch] = useState("");
  const [moneyTypeFilter, setMoneyTypeFilter] = useState<
    MoneyTransactionType | "all"
  >("all");
  const [moneyStatusFilter, setMoneyStatusFilter] = useState<
    MoneyTransactionStatus | "all"
  >("all");
  const [moneyPaymentMethodFilter, setMoneyPaymentMethodFilter] = useState<
    MoneyPaymentMethod | "all"
  >("all");
  const [reportTab, setReportTab] = useState<ReportTab>("summary");
  const [staffListState, setStaffListState] = useState<
    ApiResult<StaffMemberListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [staffInviteListState, setStaffInviteListState] = useState<
    ApiResult<StaffInviteListResponse> | { status: "loading" }
  >({ status: "loading" });
  const [currentStaffPermissionsState, setCurrentStaffPermissionsState] =
    useState<ApiResult<CurrentStaffPermissionsResponse> | { status: "loading" }>(
      { status: "loading" },
    );
  const [staffMutationState, setStaffMutationState] =
    useState<MutationState>({ status: "idle" });
  const [staffFormMode, setStaffFormMode] = useState<
    "closed" | "create" | "edit" | "invite"
  >("closed");
  const [editingStaff, setEditingStaff] = useState<StaffMemberSummary | null>(
    null,
  );
  const [staffForm, setStaffForm] = useState<StaffFormState>(() =>
    emptyStaffForm(),
  );
  const [latestStaffInviteLink, setLatestStaffInviteLink] =
    useState<StaffInviteLinkState | null>(null);

  const loadContext = useCallback(async () => {
    const accessToken = await getCurrentAccessToken();

    let meResult: ApiResult<MeResponse> = unauthenticatedResult;
    let workspaceResult: ApiResult<CurrentWorkspaceResponse> =
      missingWorkspaceResult;
    let crmResult: ApiResult<CrmFoundationResponse> = unauthenticatedCrmResult;
    let clientHubListResult: ApiResult<ClientHubClientListResponse> =
      unauthenticatedClientHubClientsResult;
    let catalogResult: ApiResult<CatalogFoundationResponse> =
      unauthenticatedCatalogResult;
    let catalogProductListResult: ApiResult<CatalogProductListResponse> =
      unauthenticatedCatalogProductsResult;
    let catalogCategoryListResult: ApiResult<CatalogCategoryListResponse> =
      unauthenticatedCatalogCategoriesResult;
    let workspaceListResult: ApiResult<WorkspaceListResponse> =
      unauthenticatedWorkspaceListResult;
    let documentListResult: ApiResult<BusinessDocumentListResponse> =
      unauthenticatedDocumentsResult;
    let moneyTransactionListResult: ApiResult<MoneyTransactionListResponse> =
      unauthenticatedMoneyTransactionsResult;
    let moneySummaryResult: ApiResult<MoneySummaryResponse> =
      unauthenticatedMoneySummaryResult;
    let aiAssetListResult: ApiResult<AiAssetListResponse> | { status: "loading" } =
      { status: "loading" };
    let staffListResult: ApiResult<StaffMemberListResponse> =
      unauthenticatedStaffListResult;
    let staffInviteListResult: ApiResult<StaffInviteListResponse> =
      unauthenticatedStaffInviteListResult;
    let currentStaffPermissionsResult: ApiResult<CurrentStaffPermissionsResponse> =
      unauthenticatedStaffPermissionsResult;

    if (accessToken) {
      [meResult, workspaceListResult] = await Promise.all([
        getCurrentUserContext(accessToken),
        getWorkspaceList(accessToken),
      ]);

      let workspaceIdHint = readWorkspacePreference();

      if (
        workspaceIdHint &&
        workspaceListResult.ok &&
        !workspaceListResult.data.workspaces.some(
          (workspace) => workspace.id === workspaceIdHint,
        )
      ) {
        clearWorkspacePreference();
        workspaceIdHint = null;
      }

      workspaceResult = await getCurrentWorkspaceContext({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
      });

      if (workspaceIdHint && shouldClearWorkspacePreference(workspaceResult)) {
        clearWorkspacePreference();
        workspaceIdHint = null;
        workspaceResult = await getCurrentWorkspaceContext({
          token: accessToken,
        });
      }

      if (
        workspaceIdHint &&
        workspaceResult.ok &&
        !isBusinessProfileComplete(workspaceResult.data.setup)
      ) {
        const defaultWorkspaceResult = await getCurrentWorkspaceContext({
          token: accessToken,
        });

        if (
          defaultWorkspaceResult.ok &&
          isBusinessProfileComplete(defaultWorkspaceResult.data.setup)
        ) {
          clearWorkspacePreference();
          workspaceIdHint = null;
          workspaceResult = defaultWorkspaceResult;
        }
      }

      if (workspaceResult.ok) {
        currentStaffPermissionsResult = await getCurrentStaffPermissions({
          token: accessToken,
          workspaceId: workspaceResult.data.workspace.id,
        });
      }

      if (module.slug === "crm" || module.slug === "analytics") {
        crmResult = await getCrmFoundation({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        });

        if (workspaceIdHint && shouldClearWorkspacePreference(crmResult)) {
          clearWorkspacePreference();
          workspaceIdHint = null;
          crmResult = await getCrmFoundation({
            token: accessToken,
          });
        }

        clientHubListResult = await listClientHubClients({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
          search: module.slug === "crm" ? clientHubSearch : "",
          status: module.slug === "crm" ? clientHubStatusFilter : "all",
          type: module.slug === "crm" ? clientHubTypeFilter : "all",
        });
      }

      if (module.slug === "catalog" || module.slug === "analytics" || module.slug === "ai-studio") {
        catalogResult = await getCatalogFoundation({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        });

        if (workspaceIdHint && shouldClearWorkspacePreference(catalogResult)) {
          clearWorkspacePreference();
          workspaceIdHint = null;
          catalogResult = await getCatalogFoundation({
            token: accessToken,
          });
        }

        catalogProductListResult = await getCatalogProducts({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
          search: module.slug === "catalog" ? productSearch : "",
          categoryId: module.slug === "catalog" ? productCategoryFilter : "all",
          status: module.slug === "catalog" ? productStatusFilter : "all",
        });
        catalogCategoryListResult = await getCatalogCategories({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        });
      }

      if (
        isDocumentsModuleItem(module) ||
        module.slug === "ai-assistant" ||
        module.slug === "analytics"
      ) {
        documentListResult = await getBusinessDocuments({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
          category:
            module.slug === "analytics" || documentCategoryFilter === "All"
              ? undefined
              : documentCategoryFilter,
        });
      }

      if (module.slug === "billing-finance" || module.slug === "analytics") {
        [moneyTransactionListResult, moneySummaryResult] = await Promise.all([
          listMoneyTransactions({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            search: module.slug === "billing-finance" ? moneySearch : "",
            status: module.slug === "billing-finance" ? moneyStatusFilter : "all",
            type: module.slug === "billing-finance" ? moneyTypeFilter : "all",
            paymentMethod:
              module.slug === "billing-finance" ? moneyPaymentMethodFilter : "all",
          }),
          getMoneySummary({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
          }),
        ]);
      }

      if (module.slug === "ai-studio") {
        aiAssetListResult = await listAiAssets({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
          type:
            assetFilter === "all" ||
            assetFilter === "favorites" ||
            assetFilter === "recent" ||
            assetFilter === "today" ||
            assetFilter === "week"
              ? "all"
              : assetFilter,
          favorite: assetFilter === "favorites" ? true : undefined,
          dateFilter:
            assetFilter === "recent" || assetFilter === "today" || assetFilter === "week"
              ? assetFilter
              : undefined,
          search: assetSearch,
          sort: assetSort,
        });
      }

      if (module.slug === "team") {
        [staffListResult, staffInviteListResult] = await Promise.all([
          listStaffMembers({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
          }),
          listStaffInvites({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
          }),
        ]);
      }
    }

    setUserState(
      mapMeResultToDashboardState(meResult, {
        tokenAvailable: Boolean(accessToken),
      }),
    );
    setWorkspaceState(
      mapWorkspaceResultToDashboardState(workspaceResult, {
        tokenAvailable: Boolean(accessToken),
      }),
    );
    setBusinessSetup(workspaceResult.ok ? workspaceResult.data.setup : null);
    setDocumentsSetupComplete(
      workspaceResult.ok
        ? Boolean(workspaceResult.data.setup.documents_setup_complete)
        : false,
    );
    setSetupResolution(
      workspaceResult.ok
        ? isBusinessProfileComplete(workspaceResult.data.setup)
          ? "complete"
          : "incomplete"
        : "error",
    );
    setCrmState(crmResult);
    setClientHubListState(clientHubListResult);
    setCatalogState(catalogResult);
    setCatalogProductListState(catalogProductListResult);
    setCatalogCategoryListState(catalogCategoryListResult);
    setDocumentListState(documentListResult);
    setMoneyTransactionListState(moneyTransactionListResult);
    setMoneySummaryState(moneySummaryResult);
    setAssetListState(aiAssetListResult);
    setCurrentStaffPermissionsState(currentStaffPermissionsResult);
    setStaffListState(staffListResult);
    setStaffInviteListState(staffInviteListResult);
    if ("ok" in aiAssetListResult && aiAssetListResult.ok) {
      setSelectedAsset((current) =>
        current
          ? aiAssetListResult.data.assets.find((asset) => asset.id === current.id) ?? null
          : aiAssetListResult.data.assets[0] ?? null,
      );
    }
  }, [
    assetFilter,
    assetSearch,
    assetSort,
    clientHubSearch,
    clientHubStatusFilter,
    clientHubTypeFilter,
    documentCategoryFilter,
    moneyPaymentMethodFilter,
    moneySearch,
    moneyStatusFilter,
    moneyTypeFilter,
    module.slug,
    productCategoryFilter,
    productSearch,
    productStatusFilter,
  ]);

  const refreshClientHubClients = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setClientHubListState({ status: "loading" });
      const clientListResult = await listClientHubClients({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
        search: clientHubSearch,
        status: clientHubStatusFilter,
        type: clientHubTypeFilter,
      });
      setClientHubListState(clientListResult);
      return clientListResult;
    },
    [clientHubSearch, clientHubStatusFilter, clientHubTypeFilter],
  );

  const refreshCatalogProducts = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setCatalogProductListState({ status: "loading" });
      const productListResult = await getCatalogProducts({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
        search: productSearch,
        categoryId: productCategoryFilter,
        status: productStatusFilter,
      });
      setCatalogProductListState(productListResult);
      return productListResult;
    },
    [productCategoryFilter, productSearch, productStatusFilter],
  );

  const refreshCatalogCategories = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setCatalogCategoryListState({ status: "loading" });
      const categoryListResult = await getCatalogCategories({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
      });
      setCatalogCategoryListState(categoryListResult);
      return categoryListResult;
    },
    [],
  );

  const refreshDocuments = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setDocumentListState({ status: "loading" });
      const result = await getBusinessDocuments({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
        category: documentCategoryFilter === "All" ? undefined : documentCategoryFilter,
      });
      setDocumentListState(result);
      return result;
    },
    [documentCategoryFilter],
  );

  const refreshMoney = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setMoneyTransactionListState({ status: "loading" });
      setMoneySummaryState({ status: "loading" });
      const [transactionsResult, summaryResult] = await Promise.all([
        listMoneyTransactions({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
          search: moneySearch,
          status: moneyStatusFilter,
          type: moneyTypeFilter,
          paymentMethod: moneyPaymentMethodFilter,
        }),
        getMoneySummary({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        }),
      ]);
      setMoneyTransactionListState(transactionsResult);
      setMoneySummaryState(summaryResult);
      return transactionsResult;
    },
    [
      moneyPaymentMethodFilter,
      moneySearch,
      moneyStatusFilter,
      moneyTypeFilter,
    ],
  );

  const refreshStaff = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setStaffListState({ status: "loading" });
      setStaffInviteListState({ status: "loading" });
      setCurrentStaffPermissionsState({ status: "loading" });
      const [permissionsResult, listResult, inviteListResult] = await Promise.all([
        getCurrentStaffPermissions({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        }),
        listStaffMembers({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        }),
        listStaffInvites({
          token: accessToken,
          workspaceId: workspaceIdHint ?? undefined,
        }),
      ]);
      setCurrentStaffPermissionsState(permissionsResult);
      setStaffListState(listResult);
      setStaffInviteListState(inviteListResult);
      return listResult;
    },
    [],
  );

  const refreshAiAssets = useCallback(
    async (accessToken: string, workspaceIdHint: string | null) => {
      setAssetListState({ status: "loading" });
      const result = await listAiAssets({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
        type:
          assetFilter === "all" ||
          assetFilter === "favorites" ||
          assetFilter === "recent" ||
          assetFilter === "today" ||
          assetFilter === "week"
            ? "all"
            : assetFilter,
        favorite: assetFilter === "favorites" ? true : undefined,
        dateFilter:
          assetFilter === "recent" || assetFilter === "today" || assetFilter === "week"
            ? assetFilter
            : undefined,
        search: assetSearch,
        sort: assetSort,
      });
      setAssetListState(result);
      if (result.ok) {
        setSelectedAsset((current) =>
          current
            ? result.data.assets.find((asset) => asset.id === current.id) ?? null
            : result.data.assets[0] ?? null,
        );
      }
      return result;
    },
    [assetFilter, assetSearch, assetSort],
  );

  function startCreateMoneyTransaction(
    type: MoneyTransactionType,
    status: MoneyTransactionStatus = "paid",
  ) {
    const counterpartyType =
      type === "receivable" ? "customer" : type === "payable" ? "supplier" : "";
    const defaultCategory =
      type === "income"
        ? "Chicken supply"
        : type === "expense"
          ? "Stock purchase"
          : type === "payable"
            ? "Supplier bill"
            : "";
    setMoneyForm(
      emptyMoneyForm({
        type,
        status,
        counterparty_type: counterpartyType,
        category: defaultCategory,
      }),
    );
    setEditingMoneyTransaction(null);
    setMoneyFormMode("create");
    setMoneyMutationState({ status: "idle" });
  }

  function startEditMoneyTransaction(transaction: MoneyTransactionSummary) {
    setMoneyForm(moneyTransactionToForm(transaction));
    setEditingMoneyTransaction(transaction);
    setMoneyFormMode("edit");
    setMoneyMutationState({ status: "idle" });
  }

  function cancelMoneyForm() {
    setMoneyForm(emptyMoneyForm());
    setEditingMoneyTransaction(null);
    setMoneyFormMode("closed");
    setMoneyMutationState({ status: "idle" });
  }

  async function submitMoneyForm() {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setMoneyMutationState({
        status: "error",
        message: "Sign in before changing money records.",
      });
      return;
    }

    const payload = moneyFormToPayload(moneyForm);
    if (!payload.amount || Number(payload.amount) < 0 || !payload.transaction_date) {
      setMoneyMutationState({
        status: "error",
        message: "Amount and date are required.",
      });
      return;
    }

    setMoneyMutationState({
      status: "loading",
      message: moneyFormMode === "edit" ? "Saving money record." : "Adding money record.",
    });
    const result =
      moneyFormMode === "edit" && editingMoneyTransaction
        ? await updateMoneyTransaction({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            transactionId: editingMoneyTransaction.id,
            transaction: payload,
          })
        : await createMoneyTransaction({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            transaction: payload,
          });

    if (!result.ok) {
      setMoneyMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setMoneyMutationState({
      status: "success",
      message: moneyFormMode === "edit" ? "Money record saved." : "Money record added.",
    });
    setMoneyForm(emptyMoneyForm());
    setEditingMoneyTransaction(null);
    setMoneyFormMode("closed");
    await refreshMoney(accessToken, workspaceIdHint);
  }

  async function softDeleteMoneyTransaction(transaction: MoneyTransactionSummary) {
    if (!window.confirm(`Delete this ${moneyTypeLabel(transaction.type)}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setMoneyMutationState({
        status: "error",
        message: "Sign in before changing money records.",
      });
      return;
    }

    setMoneyMutationState({ status: "loading", message: "Deleting money record." });
    const result = await deleteMoneyTransaction({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      transactionId: transaction.id,
    });

    if (!result.ok) {
      setMoneyMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setMoneyMutationState({ status: "success", message: "Money record deleted." });
    await refreshMoney(accessToken, workspaceIdHint);
  }

  async function markMoneyPaid(transaction: MoneyTransactionSummary) {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setMoneyMutationState({
        status: "error",
        message: "Sign in before changing money records.",
      });
      return;
    }

    setMoneyMutationState({ status: "loading", message: "Marking as paid." });
    const result = await markMoneyTransactionPaid({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      transactionId: transaction.id,
    });

    if (!result.ok) {
      setMoneyMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setMoneyMutationState({ status: "success", message: "Marked as paid." });
    await refreshMoney(accessToken, workspaceIdHint);
  }

  function startCreateStaff() {
    setStaffForm(emptyStaffForm());
    setEditingStaff(null);
    setStaffFormMode("create");
    setLatestStaffInviteLink(null);
    setStaffMutationState({ status: "idle" });
  }

  function startInviteStaff() {
    setStaffForm(emptyStaffForm({ status: "invited" }));
    setEditingStaff(null);
    setStaffFormMode("invite");
    setLatestStaffInviteLink(null);
    setStaffMutationState({ status: "idle" });
  }

  function startEditStaff(member: StaffMemberSummary) {
    setStaffForm(staffMemberToForm(member));
    setEditingStaff(member);
    setStaffFormMode("edit");
    setLatestStaffInviteLink(null);
    setStaffMutationState({ status: "idle" });
  }

  function cancelStaffForm() {
    setStaffForm(emptyStaffForm());
    setEditingStaff(null);
    setStaffFormMode("closed");
    setLatestStaffInviteLink(null);
    setStaffMutationState({ status: "idle" });
  }

  async function submitStaffForm() {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setStaffMutationState({
        status: "error",
        message: "Sign in before changing staff.",
      });
      return;
    }

    const payload = staffFormToPayload(staffForm);
    if (!payload.name) {
      setStaffMutationState({
        status: "error",
        message: "Staff name is required.",
      });
      return;
    }

    setStaffMutationState({
      status: "loading",
      message:
        staffFormMode === "edit"
          ? "Saving staff."
          : staffFormMode === "invite"
            ? "Creating invite."
            : "Adding staff.",
    });
    const result =
      staffFormMode === "edit" && editingStaff
        ? await updateStaffMember({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            memberId: editingStaff.id,
            member: payload,
          })
        : staffFormMode === "invite"
          ? await createStaffInvite({
              token: accessToken,
              workspaceId: workspaceIdHint ?? undefined,
              invite: {
                name: payload.name,
                email: payload.email,
                phone: payload.phone,
                role: payload.role,
                permissions: payload.permissions,
                expires_in_days: 7,
              },
            })
          : await createStaffMember({
              token: accessToken,
              workspaceId: workspaceIdHint ?? undefined,
              member: payload,
            });

    if (!result.ok) {
      setStaffMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    if (staffFormMode === "invite") {
      const inviteResult = result as ApiResult<StaffInviteCreateResponse>;
      if (inviteResult.ok) {
        setLatestStaffInviteLink({
          inviteId: inviteResult.data.id,
          inviteLink: inviteResult.data.invite_link,
        });
      }
    }

    setStaffMutationState({
      status: "success",
      message:
        staffFormMode === "edit"
          ? "Staff saved."
          : staffFormMode === "invite"
            ? "Invite sent."
            : "Staff added.",
    });
    setStaffForm(emptyStaffForm());
    setEditingStaff(null);
    setStaffFormMode(staffFormMode === "invite" ? "invite" : "closed");
    await refreshStaff(accessToken, workspaceIdHint);
  }

  async function cancelInvite(invite: StaffInviteSummary) {
    if (!window.confirm("Cancel this invite?")) {
      return;
    }
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      setStaffMutationState({
        status: "error",
        message: "Sign in before changing invites.",
      });
      return;
    }
    setStaffMutationState({ status: "loading", message: "Cancelling invite." });
    const result = await cancelStaffInvite({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      inviteId: invite.id,
    });
    if (!result.ok) {
      setStaffMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }
    setStaffMutationState({ status: "success", message: "Invite cancelled." });
    await refreshStaff(accessToken, workspaceIdHint);
  }

  async function resendInvite(invite: StaffInviteSummary) {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      setStaffMutationState({
        status: "error",
        message: "Sign in before changing invites.",
      });
      return;
    }
    setStaffMutationState({ status: "loading", message: "Resending invite." });
    const result = await resendStaffInvite({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      inviteId: invite.id,
    });
    if (!result.ok) {
      setStaffMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }
    setLatestStaffInviteLink({
      inviteId: result.data.id,
      inviteLink: result.data.invite_link,
    });
    setStaffMutationState({ status: "success", message: "Invite sent." });
    await refreshStaff(accessToken, workspaceIdHint);
  }

  function copyStaffInviteLink(link: string) {
    if (typeof navigator === "undefined") {
      return;
    }
    void navigator.clipboard?.writeText(link);
    setStaffMutationState({ status: "success", message: "Invite link copied." });
  }

  async function archiveStaff(member: StaffMemberSummary) {
    if (!window.confirm(`Archive ${member.name}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      setStaffMutationState({
        status: "error",
        message: "Sign in before changing staff.",
      });
      return;
    }

    setStaffMutationState({ status: "loading", message: "Archiving staff." });
    const result = await archiveStaffMember({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      memberId: member.id,
    });
    if (!result.ok) {
      setStaffMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setStaffMutationState({ status: "success", message: "Staff archived." });
    await refreshStaff(accessToken, workspaceIdHint);
  }

  async function restoreStaff(member: StaffMemberSummary) {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      setStaffMutationState({
        status: "error",
        message: "Sign in before changing staff.",
      });
      return;
    }

    setStaffMutationState({ status: "loading", message: "Restoring staff." });
    const result = await restoreStaffMember({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      memberId: member.id,
    });
    if (!result.ok) {
      setStaffMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setStaffMutationState({ status: "success", message: "Staff restored." });
    await refreshStaff(accessToken, workspaceIdHint);
  }

  function startCreateClient() {
    setClientHubForm(emptyClientHubForm);
    setEditingClient(null);
    setClientHubFormMode("create");
    setClientHubMutationState({ status: "idle" });
  }

  function startEditClient(client: ClientHubClient) {
    setClientHubForm(clientToForm(client));
    setEditingClient(client);
    setClientHubFormMode("edit");
    setClientHubMutationState({ status: "idle" });
  }

  function cancelClientForm() {
    setClientHubForm(emptyClientHubForm);
    setEditingClient(null);
    setClientHubFormMode("closed");
    setClientHubMutationState({ status: "idle" });
  }

  async function submitClientForm() {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setClientHubMutationState({
        status: "error",
        message: "Sign in before changing Client Hub records.",
      });
      return;
    }

    const payload = clientFormToPayload(clientHubForm);
    if (!payload.name) {
      setClientHubMutationState({
        status: "error",
        message: "Client name is required.",
      });
      return;
    }

    setClientHubMutationState({
      status: "loading",
      message: clientHubFormMode === "edit" ? "Saving client." : "Adding client.",
    });

    const result =
      clientHubFormMode === "edit" && editingClient
        ? await updateClientHubClient({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            clientId: editingClient.id,
            client: payload,
          })
        : await createClientHubClient({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            client: payload,
          });

    if (!result.ok) {
      setClientHubMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setClientHubMutationState({
      status: "success",
      message: clientHubFormMode === "edit" ? "Client saved." : "Client added.",
    });
    setClientHubForm(emptyClientHubForm);
    setEditingClient(null);
    setClientHubFormMode("closed");
    await refreshClientHubClients(accessToken, workspaceIdHint);
  }

  async function archiveClient(client: ClientHubClient) {
    if (!window.confirm(`Archive ${client.name}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setClientHubMutationState({
        status: "error",
        message: "Sign in before changing Client Hub records.",
      });
      return;
    }

    setClientHubMutationState({ status: "loading", message: "Archiving client." });
    const result = await deleteClientHubClient({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      clientId: client.id,
    });

    if (!result.ok) {
      setClientHubMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setClientHubMutationState({ status: "success", message: "Client archived." });
    await refreshClientHubClients(accessToken, workspaceIdHint);
  }
  function startCreateProduct() {
    setProductForm(emptyProductForm);
    setEditingProduct(null);
    setProductFormMode("create");
    setMutationState({ status: "idle" });
  }

  function startEditProduct(product: CatalogProductSummary) {
    setProductForm(productToForm(product));
    setEditingProduct(product);
    setProductFormMode("edit");
    setMutationState({ status: "idle" });
  }

  function cancelProductForm() {
    setProductForm(emptyProductForm);
    setEditingProduct(null);
    setProductFormMode("closed");
    setMutationState({ status: "idle" });
  }

  function startCreateCategory() {
    setCategoryForm(emptyCategoryForm);
    setEditingCategory(null);
    setCategoryFormMode("create");
    setCategoryMutationState({ status: "idle" });
  }

  function startEditCategory(category: CatalogCategorySummary) {
    setCategoryForm(categoryToForm(category));
    setEditingCategory(category);
    setCategoryFormMode("edit");
    setCategoryMutationState({ status: "idle" });
  }

  function cancelCategoryForm() {
    setCategoryForm(emptyCategoryForm);
    setEditingCategory(null);
    setCategoryFormMode("closed");
    setCategoryMutationState({ status: "idle" });
  }

  async function submitCategoryForm() {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setCategoryMutationState({
        status: "error",
        message: "Sign in before changing categories.",
      });
      return;
    }

    const payload = categoryFormToPayload(categoryForm);
    if (!payload.name || !payload.slug) {
      setCategoryMutationState({
        status: "error",
        message: "Category name and slug are required.",
      });
      return;
    }

    setCategoryMutationState({ status: "loading", message: "Saving category." });
    const result =
      categoryFormMode === "edit" && editingCategory
        ? await updateCatalogCategory({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            categoryId: editingCategory.id,
            category: payload,
          })
        : await createCatalogCategory({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            category: payload,
          });

    if (!result.ok) {
      setCategoryMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setCategoryMutationState({
      status: "success",
      message: categoryFormMode === "edit" ? "Category saved." : "Category created.",
    });
    setCategoryForm(emptyCategoryForm);
    setEditingCategory(null);
    setCategoryFormMode("closed");
    await refreshCatalogCategories(accessToken, workspaceIdHint);
    await refreshCatalogProducts(accessToken, workspaceIdHint);
  }

  async function softDeleteCategory(category: CatalogCategorySummary) {
    if (!window.confirm(`Delete ${category.name}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setCategoryMutationState({
        status: "error",
        message: "Sign in before changing categories.",
      });
      return;
    }

    setCategoryMutationState({ status: "loading", message: "Deleting category." });
    const result = await deleteCatalogCategory({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      categoryId: category.id,
    });

    if (!result.ok) {
      setCategoryMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setCategoryMutationState({ status: "success", message: "Category deleted." });
    await refreshCatalogCategories(accessToken, workspaceIdHint);
    await refreshCatalogProducts(accessToken, workspaceIdHint);
  }

  async function submitProductForm() {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setMutationState({
        status: "error",
        message: "Sign in before changing products.",
      });
      return;
    }

    setMutationState({ status: "loading", message: "Saving product." });
    const payload = formToPayload(productForm);
    const result =
      productFormMode === "edit" && editingProduct
        ? await updateCatalogProduct({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            productId: editingProduct.id,
            product: payload,
          })
        : await createCatalogProduct({
            token: accessToken,
            workspaceId: workspaceIdHint ?? undefined,
            product: payload,
          });

    if (!result.ok) {
      setMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setMutationState({
      status: "success",
      message:
        productFormMode === "edit"
          ? "Product updated."
          : "Product created.",
    });
    setProductForm(emptyProductForm);
    setEditingProduct(null);
    setProductFormMode("closed");
    await refreshCatalogProducts(accessToken, workspaceIdHint);
  }

  async function submitAiBrainMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const message = chatInput.trim();
    if (!message) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setChatState({ status: "error", message: "Sign in before using Ask AI." });
      return;
    }

    setChatInput("");
    setChatMessages((messages) => [...messages, { role: "user", content: message }]);
    setChatState({ status: "loading", message: "Ask AI is thinking." });

    const result = await sendAiBrainChat({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      payload: { message, conversation_id: conversationId },
    });

    if (!result.ok) {
      setChatState({ status: "error", message: compactServiceMessage(result.message) });
      return;
    }

    setChatMessages((messages) => [
      ...messages,
      {
        role: "assistant",
        content: result.data.message,
        actionPreview: result.data.action_preview ?? null,
        actionPreviewState: result.data.action_preview ? "pending" : undefined,
      },
    ]);
    setChatState({ status: "success", message: "AI response ready." });
  }

  function cancelAiBrainAction(messageIndex: number) {
    setChatMessages((messages) =>
      messages.map((message, index) =>
        index === messageIndex
          ? {
              ...message,
              actionPreviewState: "cancelled",
              actionResultMessage: "Action preview cancelled.",
            }
          : message,
      ),
    );
  }

  async function confirmAiBrainPreview(
    messageIndex: number,
    actionPlanId: string,
  ) {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setChatMessages((messages) =>
        messages.map((message, index) =>
          index === messageIndex
            ? {
                ...message,
                actionPreviewState: "error",
                actionResultMessage: "Sign in before confirming this action.",
              }
            : message,
        ),
      );
      return;
    }

    setChatMessages((messages) =>
      messages.map((message, index) =>
        index === messageIndex
          ? { ...message, actionPreviewState: "confirming" }
          : message,
      ),
    );

    const result = await confirmAiBrainAction({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      actionPlanId,
    });

    setChatMessages((messages) =>
      messages.map((message, index) => {
        if (index !== messageIndex) {
          return message;
        }
        if (!result.ok) {
          return {
            ...message,
            actionPreviewState: "error",
            actionResultMessage: "Could not confirm this action. Please try again.",
          };
        }
        return {
          ...message,
          actionPreviewState: "confirmed",
          actionResultMessage: result.data.message,
        };
      }),
    );
  }

  async function generateAiStudioContent(command: string, extraInstruction?: string) {
    const studioCommandText = command.trim();
    if (!studioCommandText) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setStudioMutationState({
        status: "error",
        message: "Sign in before using AI Studio.",
      });
      return;
    }

    const userMessage: StudioChatMessage = {
      content: studioCommandText,
      id: `studio-user-${Date.now()}`,
      role: "user",
    };
    setStudioMessages((messages) => [...messages, userMessage]);
    setStudioCommand("");

    setStudioMutationState({ status: "loading", message: "Creating your content." });
    try {
      const voiceDetails = [
        `Voice type: ${studioForm.voiceAction}`,
        `Voice style: ${studioForm.voiceStyle}`,
        `Speed: ${studioForm.voiceSpeed}`,
        studioForm.voiceDuration ? `Duration: ${studioForm.voiceDuration}` : "",
        studioForm.voiceScriptText ? `Script text: ${studioForm.voiceScriptText}` : "",
      ].filter(Boolean);
      const videoDetails = [
        `Video type: ${studioForm.videoAction}`,
        `Video duration: ${studioForm.videoDuration || "Auto"}`,
        `Visual style: ${studioForm.videoVisualStyle}`,
        `Voiceover needed: ${studioForm.videoVoiceoverNeeded ? "yes" : "no"}`,
        studioForm.videoOnScreenText ? `On-screen text: ${studioForm.videoOnScreenText}` : "",
        studioForm.videoCta ? `CTA ending: ${studioForm.videoCta}` : "",
        studioForm.videoBackgroundMusic
          ? `Background music style: ${studioForm.videoBackgroundMusic}`
          : "",
      ].filter(Boolean);
      const combinedExtraDetails = [
        studioForm.extraInstructions,
        voiceDetails.length > 0 ? voiceDetails.join("\n") : "",
        videoDetails.length > 0 ? videoDetails.join("\n") : "",
      ]
        .filter(Boolean)
        .join("\n\n");
      const result = await requestAiStudioContent({
        token: accessToken,
        workspaceId: workspaceIdHint ?? undefined,
        payload: {
          action: extraInstruction ?? null,
          action_details: extraInstruction ?? null,
          audience_context: studioForm.audience || null,
          brand_voice: {
            brand_style: studioBrandVoice.brandStyle || null,
            business_tone: studioBrandVoice.businessTone || null,
            words_to_avoid: studioBrandVoice.wordsToAvoid || null,
            words_to_use: studioBrandVoice.wordsToUse || null,
          },
          business_context: {
            business_type: businessSetup?.business_type ?? null,
            industry: businessSetup?.industry ?? null,
            location: businessSetup?.location ?? null,
            name: businessSetup?.name ?? null,
          },
          campaign_mode: studioCampaignMode,
          command: studioCommandText,
          content_type: studioSelectedContentType.label,
          extra_details: combinedExtraDetails || null,
          generation_type: studioGenerationType,
          image_action: studioForm.imageAction,
          voice_action: studioForm.voiceAction,
          video_action: studioForm.videoAction,
          image_style: studioForm.imageStyle,
          aspect_ratio: studioForm.aspectRatio,
          text_to_include: studioForm.textToInclude || null,
          background: studioForm.background || null,
          lighting: studioForm.lighting || null,
          camera_look: studioForm.cameraLook || null,
          negative_instructions: studioForm.negativeInstructions || null,
          source_image_provided: studioForm.sourceImageProvided,
          source_image_name: studioForm.sourceImageName || null,
          replacement_background: studioForm.replacementBackground || null,
          language: studioForm.outputLanguage,
          offer_details: studioForm.offerDetails || null,
          platform: studioForm.platform,
          previous_output: studioOutput?.content ?? null,
          product_context: studioSelectedProduct
            ? {
                category: (studioSelectedProduct.category_names ?? []).join(", ") || null,
                description: studioSelectedProduct.description,
                name: studioSelectedProduct.name,
                price: studioSelectedProduct.price,
                stock: studioSelectedProduct.stock_quantity,
              }
            : null,
          product_or_service: studioForm.productOrService || null,
          promotion_goal: studioForm.promoteGoal || null,
          target_customers: studioForm.audience || null,
          template: studioSelectedTemplate,
          tone: studioForm.tone,
        },
      });

      if (!result.ok) {
        setStudioMessages((messages) => [
          ...messages,
          {
            content: "Could not generate content. Please try again.",
            id: `studio-assistant-error-${Date.now()}`,
            role: "assistant",
            status: "failed",
          },
        ]);
        setStudioMutationState({
          status: "error",
          message: "Could not generate content. Please try again.",
        });
        return;
      }

      const studioResponse: AiStudioGenerateResponse = result.data;
      if (process.env.NODE_ENV !== "production") {
        console.debug("AI Studio response shape", Object.keys(studioResponse));
      }
      const responseContent =
        studioResponse.generated_text ||
        studioResponse.media_prompt ||
        studioResponse.prompt_used ||
        studioResponse.script ||
        studioResponse.storyboard ||
        studioResponse.voiceover ||
        studioResponse.provider_message ||
        "Content is ready.";
      const safeGenerationType = studioResponse.generation_type ?? studioGenerationType;
      const safeStatus = studioResponse.status ?? "completed";
      const safeMissingDetails = studioResponse.missing_details ?? [];
      const safeSuggestions = studioResponse.suggestions ?? [];
      const nextOutput: StudioOutput = {
        content: responseContent,
        contentType: studioResponse.content_type || studioSelectedContentType.label,
        createdAt: studioResponse.created_at || new Date().toISOString(),
        downloadUrl: studioResponse.download_url ?? null,
        estimatedWaitMessage: studioResponse.estimated_wait_message ?? null,
        generationTime: studioResponse.generation_time ?? null,
        generationType: safeGenerationType,
        id: studioResponse.id || `${Date.now()}`,
        mediaPrompt: studioResponse.media_prompt ?? null,
        negativePrompt: studioResponse.negative_prompt ?? null,
        imageAction: studioResponse.image_action ?? null,
        imageStyle: studioResponse.image_style ?? null,
        aspectRatio: studioResponse.aspect_ratio ?? null,
        textToInclude: studioResponse.text_to_include ?? null,
        layoutNotes: studioResponse.layout_notes ?? null,
        mediaStatus: studioResponse.media_status ?? null,
        mediaType: studioResponse.media_type ?? null,
        mediaUrl: studioResponse.media_url ?? null,
        missingDetails: safeMissingDetails,
        outputFileUrl: studioResponse.output_file_url ?? null,
        outputPreviewUrl: studioResponse.output_preview_url ?? null,
        previewUrl: studioResponse.preview_url ?? null,
        providerMessage: studioResponse.provider_message ?? null,
        providerName: studioResponse.provider_name ?? null,
        safetyNote: studioResponse.safety_note ?? null,
        status: safeStatus,
        suggestions: safeSuggestions,
      };
      setStudioOutput(nextOutput);
      setStudioMessages((messages) => [
        ...messages,
        {
          content: responseContent,
          downloadUrl: studioResponse.download_url ?? null,
          estimatedWaitMessage: studioResponse.estimated_wait_message ?? null,
          generationTime: studioResponse.generation_time ?? null,
          generationType: safeGenerationType,
          id: `studio-assistant-${Date.now()}`,
          mediaPrompt: studioResponse.media_prompt ?? null,
          negativePrompt: studioResponse.negative_prompt ?? null,
          imageAction: studioResponse.image_action ?? null,
          imageStyle: studioResponse.image_style ?? null,
          aspectRatio: studioResponse.aspect_ratio ?? null,
          textToInclude: studioResponse.text_to_include ?? null,
          layoutNotes: studioResponse.layout_notes ?? null,
          mediaStatus: studioResponse.media_status ?? null,
          mediaType: studioResponse.media_type ?? null,
          mediaUrl: studioResponse.media_url ?? null,
          outputFileUrl: studioResponse.output_file_url ?? null,
          outputPreviewUrl: studioResponse.output_preview_url ?? null,
          previewUrl: studioResponse.preview_url ?? null,
          providerMessage: studioResponse.provider_message ?? null,
          providerName: studioResponse.provider_name ?? null,
          missingDetails: safeMissingDetails,
          role: "assistant",
          safetyNote: studioResponse.safety_note ?? null,
          status: safeStatus,
          suggestions: safeSuggestions,
        },
      ]);
      setStudioRecentOutputs((outputs) => [nextOutput, ...outputs].slice(0, 6));
      setStudioMutationState({ status: "success", message: "Content ready." });
    } catch {
      setStudioMessages((messages) => [
        ...messages,
        {
          content: "Could not generate content. Please try again.",
          id: `studio-assistant-error-${Date.now()}`,
          role: "assistant",
          status: "failed",
        },
      ]);
      setStudioMutationState({
        status: "error",
        message: "Could not generate content. Please try again.",
      });
    }
  }

  function submitAiStudioCommand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void generateAiStudioContent(studioCommand);
  }

  function runAiStudioAction(instruction: string) {
    const readableInstruction = instruction.includes("_")
      ? titleCase(instruction)
      : instruction;
    const actionCommand = studioOutput?.content
      ? `${readableInstruction}\n\n${studioOutput.content}`
      : readableInstruction;
    void generateAiStudioContent(actionCommand, instruction);
  }

  function copyAiStudioOutput() {
    if (!studioOutput?.content || typeof navigator === "undefined") {
      return;
    }
    void navigator.clipboard?.writeText(studioOutput.content);
  }

  async function saveAiStudioOutput(message?: StudioChatMessage) {
    const sourceContent = message?.content ?? studioOutput?.content;
    if (!sourceContent) {
      return;
    }
    const sourceGenerationType = message?.generationType ?? studioOutput?.generationType ?? "text";
    const nextSavedOutput: StudioSavedOutput = {
      content: sourceContent,
      contentType: studioSelectedContentType.label,
      createdAt: new Date().toISOString(),
      downloadUrl: message?.downloadUrl ?? studioOutput?.downloadUrl,
      estimatedWaitMessage: message?.estimatedWaitMessage ?? studioOutput?.estimatedWaitMessage,
      generationTime: message?.generationTime ?? studioOutput?.generationTime,
      generationType: sourceGenerationType,
      id: `studio-saved-${Date.now()}`,
      mediaPrompt: message?.mediaPrompt ?? studioOutput?.mediaPrompt,
      negativePrompt: message?.negativePrompt ?? studioOutput?.negativePrompt,
      imageAction: message?.imageAction ?? studioOutput?.imageAction,
      imageStyle: message?.imageStyle ?? studioOutput?.imageStyle,
      aspectRatio: message?.aspectRatio ?? studioOutput?.aspectRatio,
      textToInclude: message?.textToInclude ?? studioOutput?.textToInclude,
      layoutNotes: message?.layoutNotes ?? studioOutput?.layoutNotes,
      mediaStatus: message?.mediaStatus ?? studioOutput?.mediaStatus,
      mediaType: message?.mediaType ?? studioOutput?.mediaType,
      mediaUrl: message?.mediaUrl ?? studioOutput?.mediaUrl,
      missingDetails: message?.missingDetails ?? studioOutput?.missingDetails,
      outputFileUrl: message?.outputFileUrl ?? studioOutput?.outputFileUrl,
      outputPreviewUrl: message?.outputPreviewUrl ?? studioOutput?.outputPreviewUrl,
      previewUrl: message?.previewUrl ?? studioOutput?.previewUrl,
      providerMessage: message?.providerMessage ?? studioOutput?.providerMessage,
      providerName: message?.providerName ?? studioOutput?.providerName,
      safetyNote: message?.safetyNote ?? studioOutput?.safetyNote,
      status: message?.status ?? studioOutput?.status ?? "completed",
      suggestions: message?.suggestions ?? studioOutput?.suggestions,
      title: `${message?.generationType ?? studioOutput?.generationType ?? "Text"} output`,
    };
    setStudioSavedOutputs((outputs) => [nextSavedOutput, ...outputs].slice(0, 12));
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      return;
    }
    const assetPayload = message
      ? assetFromStudioMessage(message)
      : assetFromStudioMessage({
          content: nextSavedOutput.content,
          downloadUrl: nextSavedOutput.downloadUrl,
          estimatedWaitMessage: nextSavedOutput.estimatedWaitMessage,
          generationTime: nextSavedOutput.generationTime,
          generationType: nextSavedOutput.generationType,
          id: nextSavedOutput.id,
          mediaPrompt: nextSavedOutput.mediaPrompt,
          negativePrompt: nextSavedOutput.negativePrompt,
          imageAction: nextSavedOutput.imageAction,
          imageStyle: nextSavedOutput.imageStyle,
          aspectRatio: nextSavedOutput.aspectRatio,
          textToInclude: nextSavedOutput.textToInclude,
          layoutNotes: nextSavedOutput.layoutNotes,
          mediaStatus: nextSavedOutput.mediaStatus,
          mediaType: nextSavedOutput.mediaType,
          mediaUrl: nextSavedOutput.mediaUrl,
          missingDetails: nextSavedOutput.missingDetails,
          outputFileUrl: nextSavedOutput.outputFileUrl,
          outputPreviewUrl: nextSavedOutput.outputPreviewUrl,
          previewUrl: nextSavedOutput.previewUrl,
          providerMessage: nextSavedOutput.providerMessage,
          providerName: nextSavedOutput.providerName,
          role: "assistant",
          safetyNote: nextSavedOutput.safetyNote,
          status: nextSavedOutput.status,
          suggestions: nextSavedOutput.suggestions,
        });
    setAssetMutationState({ status: "loading", message: "Saving asset." });
    const result = await createAiAsset({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      asset: {
        ...assetPayload,
        name: `${assetPayload.asset_type === "other" ? "Content" : assetTypeLabel(assetPayload.asset_type)} - ${new Date().toLocaleString()}`,
      },
    });
    if (!result.ok) {
      setAssetMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }
    setAssetMutationState({ status: "success", message: "Saved to Asset Library." });
    await refreshAiAssets(accessToken, workspaceIdHint);
  }

  function renameAiStudioSavedOutput(id: string) {
    if (typeof window === "undefined") {
      return;
    }
    const current = studioSavedOutputs.find((output) => output.id === id);
    const nextTitle = window.prompt("Rename saved output", current?.title ?? "");
    if (!nextTitle?.trim()) {
      return;
    }
    setStudioSavedOutputs((outputs) =>
      outputs.map((output) =>
        output.id === id ? { ...output, title: nextTitle.trim() } : output,
      ),
    );
  }

  function deleteAiStudioSavedOutput(id: string) {
    setStudioSavedOutputs((outputs) => outputs.filter((output) => output.id !== id));
  }

  function downloadAiStudioOutput(content: string) {
    downloadTextFile(content, `black-wings-ai-studio-${Date.now()}.txt`);
  }

  function selectAiStudioTemplate(template: string) {
    setStudioSelectedTemplate(template);
    const matchedContentType = studioContentTypes.find(
      (contentType) => contentType.label.toLowerCase() === template.toLowerCase(),
    );
    if (matchedContentType) {
      setStudioSelectedContentType(matchedContentType);
      setStudioActiveCategory(matchedContentType.category);
    }
    setStudioCommand((currentCommand) =>
      currentCommand.trim() ? currentCommand : `Create ${template.toLowerCase()} for my business.`,
    );
  }

  function selectAiStudioAudience(audience: string) {
    setStudioForm((form) => ({
      ...form,
      audience: audience === "Custom" ? form.audience : audience,
    }));
  }

  function selectAiStudioProduct(product: CatalogProductSummary) {
    setStudioSelectedProduct(product);
    setStudioForm((form) => ({
      ...form,
      extraInstructions: product.description || form.extraInstructions,
      productOrService: product.name,
    }));
  }

  async function updateAssetWithMutation(
    action: () => Promise<ApiResult<AiAssetSummary>>,
    successMessage: string,
  ) {
    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();
    if (!accessToken) {
      setAssetMutationState({ status: "error", message: "Sign in before changing assets." });
      return;
    }
    setAssetMutationState({ status: "loading", message: "Updating asset." });
    const result = await action();
    if (!result.ok) {
      setAssetMutationState({ status: "error", message: compactServiceMessage(result.message) });
      return;
    }
    setAssetMutationState({ status: "success", message: successMessage });
    setSelectedAsset(result.data);
    await refreshAiAssets(accessToken, workspaceIdHint);
  }

  function renameAiAsset(asset: AiAssetSummary) {
    if (typeof window === "undefined") {
      return;
    }
    const nextName = window.prompt("Rename asset", asset.name);
    if (!nextName?.trim()) {
      return;
    }
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return updateAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
          asset: { name: nextName.trim() },
        });
      },
      "Asset renamed.",
    );
  }

  function toggleAiAssetFavorite(asset: AiAssetSummary) {
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return updateAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
          asset: { is_favorite: !asset.is_favorite },
        });
      },
      asset.is_favorite ? "Removed from favorites." : "Added to favorites.",
    );
  }

  function duplicateStudioAsset(asset: AiAssetSummary) {
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return duplicateAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
        });
      },
      "Asset duplicated.",
    );
  }

  function archiveStudioAsset(asset: AiAssetSummary) {
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return archiveAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
        });
      },
      "Asset archived.",
    );
  }

  function restoreStudioAsset(asset: AiAssetSummary) {
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return restoreAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
        });
      },
      "Asset restored.",
    );
  }

  function deleteStudioAsset(asset: AiAssetSummary) {
    if (typeof window !== "undefined" && !window.confirm(`Delete ${asset.name}?`)) {
      return;
    }
    void updateAssetWithMutation(
      async () => {
        const token = await getCurrentAccessToken();
        return deleteAiAsset({
          token: token ?? undefined,
          workspaceId: readWorkspacePreference() ?? undefined,
          assetId: asset.id,
        });
      },
      "Asset deleted.",
    );
  }

  function copyAssetPrompt(asset: AiAssetSummary) {
    const text = asset.prompt || asset.content_text || asset.description || "";
    if (text && typeof navigator !== "undefined") {
      void navigator.clipboard?.writeText(text);
    }
  }

  function openAssetInStudio(asset: AiAssetSummary) {
    setStudioCommand(asset.prompt || asset.content_text || `Open ${asset.name} in AI Studio.`);
    setStudioGenerationType(asset.asset_type === "image" || asset.asset_type === "voice" || asset.asset_type === "video" ? asset.asset_type : "auto");
    setStudioToolsOpen(false);
  }

  function regenerateAsset(asset: AiAssetSummary) {
    const command = asset.prompt || asset.content_text || `Regenerate ${asset.name}.`;
    void generateAiStudioContent(command, "Regenerate this asset.");
  }

  function createAssetVariation(asset: AiAssetSummary) {
    const command = asset.prompt || asset.content_text || asset.name;
    setStudioGenerationType(asset.asset_type === "image" || asset.asset_type === "voice" || asset.asset_type === "video" ? asset.asset_type : "auto");
    void generateAiStudioContent(`Create a fresh variation of this asset:\n\n${command}`, "Create variation.");
  }

  async function softDeleteDocument(document: BusinessDocumentSummary) {
    if (!window.confirm(`Delete ${document.file_name}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setDocumentMutationState({
        status: "error",
        message: "Sign in before changing documents.",
      });
      return;
    }

    setDocumentMutationState({ status: "loading", message: "Deleting document." });
    const result = await deleteBusinessDocument({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      documentId: document.id,
    });

    if (!result.ok) {
      setDocumentMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setDocumentMutationState({ status: "success", message: "Document deleted." });
    await refreshDocuments(accessToken, workspaceIdHint);
  }

  async function softDeleteProduct(product: CatalogProductSummary) {
    if (!window.confirm(`Delete ${product.name}?`)) {
      return;
    }

    const accessToken = await getCurrentAccessToken();
    const workspaceIdHint = readWorkspacePreference();

    if (!accessToken) {
      setMutationState({
        status: "error",
        message: "Sign in before changing products.",
      });
      return;
    }

    setMutationState({ status: "loading", message: "Deleting product." });
    const result = await deleteCatalogProduct({
      token: accessToken,
      workspaceId: workspaceIdHint ?? undefined,
      productId: product.id,
    });

    if (!result.ok) {
      setMutationState({
        status: "error",
        message: compactServiceMessage(result.message),
      });
      return;
    }

    setMutationState({ status: "success", message: "Product deleted." });
    await refreshCatalogProducts(accessToken, workspaceIdHint);
  }

  useEffect(() => {
    let isActive = true;

    function reloadIfActive() {
      if (isActive) {
        setCurrentStaffPermissionsState({ status: "loading" });
        if (module.slug === "crm") {
          setCrmState({ status: "loading" });
          setClientHubListState({ status: "loading" });
        }
        if (module.slug === "catalog") {
          setCatalogState({ status: "loading" });
          setCatalogProductListState({ status: "loading" });
          setCatalogCategoryListState({ status: "loading" });
        }
        if (isDocumentsModuleItem(module) || module.slug === "ai-assistant") {
          setDocumentListState({ status: "loading" });
        }
        if (module.slug === "billing-finance") {
          setMoneyTransactionListState({ status: "loading" });
          setMoneySummaryState({ status: "loading" });
        }
        if (module.slug === "ai-studio") {
          setAssetListState({ status: "loading" });
        }
        if (module.slug === "analytics") {
          setClientHubListState({ status: "loading" });
          setCatalogProductListState({ status: "loading" });
          setCatalogCategoryListState({ status: "loading" });
          setDocumentListState({ status: "loading" });
          setMoneyTransactionListState({ status: "loading" });
          setMoneySummaryState({ status: "loading" });
        }
        if (module.slug === "team") {
          setStaffListState({ status: "loading" });
          setStaffInviteListState({ status: "loading" });
        }
        void loadContext();
      }
    }

    void loadContext();

    const unsubscribeAuth = subscribeToAuthSessionChanges(reloadIfActive);

    function handleVisibilityChange() {
      if (document.visibilityState === "visible") {
        reloadIfActive();
      }
    }

    window.addEventListener("focus", reloadIfActive);
    document.addEventListener("visibilitychange", handleVisibilityChange);

    return () => {
      isActive = false;
      unsubscribeAuth();
      window.removeEventListener("focus", reloadIfActive);
      document.removeEventListener("visibilitychange", handleVisibilityChange);
    };
  }, [loadContext, module.slug]);

  const isWorkspaceVerified = workspaceState.status === "workspace_verified";
  const isCrmModule = module.slug === "crm";
  const isCatalogModule = module.slug === "catalog";
  const isDocumentsModule = isDocumentsModuleItem(module);
  const isAiBrainModule = module.slug === "ai-assistant";
  const isAiStudioModule = module.slug === "ai-studio";
  const isMoneyModule = module.slug === "billing-finance";
  const isAnalyticsModule = module.slug === "analytics";
  const isStaffModule = module.slug === "team";
  const isUnauthenticated = userState.status === "unauthenticated";
  const currentPermissions =
    currentStaffPermissionsState.status !== "loading" &&
    currentStaffPermissionsState.ok
      ? currentStaffPermissionsState.data.permissions
      : null;
  const isAccessResolving =
    userState.status === "loading" ||
    setupResolution === "loading" ||
    (!isUnauthenticated && currentStaffPermissionsState.status === "loading");
  const businessSetupComplete = setupResolution === "complete";
  const accessState = getAppAccessState({
    authenticated: !isUnauthenticated,
    businessProfileComplete: businessSetupComplete,
    documentsSetupComplete,
  });
  const appSetupComplete = accessState === "app_ready";
  const foundationDetails = moduleFoundationDetails(module);
  const currentModulePermissionKey = modulePermissionKey(module);
  const moduleAccessDenied =
    appSetupComplete &&
    currentStaffPermissionsState.status !== "loading" &&
    currentStaffPermissionsState.ok &&
    currentModulePermissionKey !== null &&
    !canView(currentPermissions, currentModulePermissionKey);
  const canManageCustomers = canManage(currentPermissions, "customers");
  const canManageProducts = canManage(currentPermissions, "products_stock");
  const canManagePayments = canManage(currentPermissions, "payments_bills");
  const canManageDocuments = canManage(currentPermissions, "documents");
  const canManageStudio = canManage(currentPermissions, "ai_studio");

  if (isAccessResolving) {
    return (
      <AppShell
        mode="app"
        permissions={currentPermissions}
        status={<StatusBadge tone="neutral">Checking access</StatusBadge>}
      >
        <div className="p-4 lg:p-8">
          <ModuleAccessLoading />
        </div>
      </AppShell>
    );
  }

  if (!isUnauthenticated && setupResolution === "error") {
    return (
      <AppShell
        mode="app"
        permissions={currentPermissions}
        status={<StatusBadge tone="error">Workspace unavailable</StatusBadge>}
      >
        <div className="p-4 lg:p-8">
          <Card>
            <SafeMessage
              message="We could not verify your current workspace. Refresh the page and try again."
              title="Workspace could not be loaded"
              tone="error"
            />
          </Card>
        </div>
      </AppShell>
    );
  }

  if (moduleAccessDenied) {
    return (
      <AppShell
        mode="app"
        permissions={currentPermissions}
        status={<StatusBadge tone="warn">Access restricted</StatusBadge>}
      >
        <div className="p-4 lg:p-8">
          <Card>
            <SafeMessage
              message="You do not have access to this area. Ask the business owner to update your access."
              title="Access restricted"
              tone="warn"
            />
            <Link
              className="mt-5 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
              href="/"
            >
              Back to Dashboard
            </Link>
          </Card>
        </div>
      </AppShell>
    );
  }

  return (
    <AppShell
      mode={appSetupComplete ? "app" : "setup"}
      permissions={currentPermissions}
      status={
        <>
          <StatusBadge tone={toneForStatus(workspaceState.status)}>
            {compactWorkspaceLabel(workspaceState.status)}
          </StatusBadge>
          <StatusBadge tone={toneForStatus(userState.status)}>
            {userState.status === "authenticated_with_profile"
              ? "Access ready"
              : userState.status === "unauthenticated"
                ? "Sign in required"
                : "Checking access"}
          </StatusBadge>
        </>
      }
    >
      <div className="p-4 lg:p-8">
        <div className="space-y-5">
        {!isDocumentsModule && !isAiBrainModule && !isAiStudioModule && !isMoneyModule && !isAnalyticsModule && !isStaffModule && (
          <ModuleHero
            module={module}
            subtitle={
              isCrmModule
                ? "A refined Client Hub for contacts, leads, follow-ups, and activity."
                : isCatalogModule
                  ? "A premium Products / Stock page for products, prices, categories, and stock."
                  : "A workspace module reserved for future business capability."
            }
          />
        )}

        {!isUnauthenticated && !isCrmModule && !isDocumentsModule && !isAiBrainModule && !isAiStudioModule && !isMoneyModule && !isAnalyticsModule && !isStaffModule && (
        <Card>
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <p className="text-[10px] font-medium uppercase tracking-[0.24em] text-[#d7b56d]">
                Workspace
              </p>
              <h2 className="mt-2 text-lg font-medium text-[#fff5dc]">
                {isWorkspaceVerified
                  ? "Ready for module work"
                  : "Workspace needs attention"}
              </h2>
              <p className="mt-3 max-w-2xl text-xs leading-5 text-zinc-500">
                Your workspace keeps this module organized and protected.
              </p>
              {isUnauthenticated && (
                <div className="mt-4">
                  <SignInAction />
                </div>
              )}
            </div>
            <Pill tone={toneForStatus(workspaceState.status)}>
              {compactWorkspaceLabel(workspaceState.status)}
            </Pill>
          </div>
        </Card>
        )}

        {isCrmModule && !appSetupComplete ? (
          <ClientHubSetupRequired
            businessSetupComplete={businessSetupComplete}
            documentsSetupComplete={documentsSetupComplete}
            isUnauthenticated={isUnauthenticated}
          />
        ) : isUnauthenticated ? (
          <Card>
            <SafeMessage
              message="Sign in to continue into Black Wings app modules."
              title="Sign in required"
              tone="warn"
            />
            <div className="mt-5">
              <SignInAction />
            </div>
          </Card>
        ) : !businessSetupComplete ? (
          <Card>
            <SafeMessage
              message="Complete the business profile before opening app modules."
              title="Business profile required"
              tone="warn"
            />
            <Link
              className="mt-5 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
              href="/business-profile"
            >
              Complete Business Profile
            </Link>
          </Card>
        ) : !isUnauthenticated && !appSetupComplete ? (
          <Card>
            <SafeMessage
              message="Review the document and knowledge setup step before opening app modules."
              title="Business documents required"
              tone="warn"
            />
            <Link
              className="mt-5 inline-flex rounded-full bg-white px-5 py-3 text-sm font-semibold text-black transition hover:-translate-y-0.5 hover:bg-zinc-200"
              href="/business-documents"
            >
              Continue to Business Documents
            </Link>
          </Card>
        ) : isAiBrainModule ? (
          <AiBrainDashboard
            businessSetup={businessSetup}
            chatInput={chatInput}
            chatMessages={chatMessages}
            chatState={chatState}
            documentListState={documentListState}
            isWorkspaceVerified={isWorkspaceVerified}
            onCancelAction={cancelAiBrainAction}
            onChatInputChange={setChatInput}
            onConfirmAction={confirmAiBrainPreview}
            onSubmitMessage={submitAiBrainMessage}
          />
        ) : isAiStudioModule ? (
          <AiStudioDashboard
            advancedOpen={studioAdvancedOpen}
            activeCategory={studioActiveCategory}
            assetFilter={assetFilter}
            assetListState={assetListState}
            assetMutationState={assetMutationState}
            assetSearch={assetSearch}
            assetSort={assetSort}
            assetViewMode={assetViewMode}
            brandVoice={studioBrandVoice}
            businessSetup={businessSetup}
            campaignMode={studioCampaignMode}
            canManageStudio={canManageStudio}
            command={studioCommand}
            form={studioForm}
            generationType={studioGenerationType}
            messages={studioMessages}
            mutationState={studioMutationState}
            onAudienceSelect={selectAiStudioAudience}
            onAdvancedOpenChange={setStudioAdvancedOpen}
            onArchiveAsset={archiveStudioAsset}
            onAssetSearchChange={setAssetSearch}
            onBrandVoiceChange={setStudioBrandVoice}
            onCampaignModeChange={setStudioCampaignMode}
            onCategoryChange={(category) => {
              setStudioActiveCategory(category);
              const nextContentType = studioContentTypes.find(
                (contentType) => contentType.category === category,
              );
              if (nextContentType) {
                setStudioSelectedContentType(nextContentType);
              }
            }}
            onCommandChange={setStudioCommand}
            onCopyOutput={copyAiStudioOutput}
            onCopyAssetPrompt={copyAssetPrompt}
            onCreateAssetVariation={createAssetVariation}
            onDeleteAsset={deleteStudioAsset}
            onDeleteSavedOutput={deleteAiStudioSavedOutput}
            onDownloadOutput={downloadAiStudioOutput}
            onDuplicateAsset={duplicateStudioAsset}
            onFormChange={setStudioForm}
            onGenerationTypeChange={setStudioGenerationType}
            onGenerateCommand={submitAiStudioCommand}
            onOpenAssetInStudio={openAssetInStudio}
            onProductSelect={selectAiStudioProduct}
            onRegenerateAsset={regenerateAsset}
            onRenameAsset={renameAiAsset}
            onRenameSavedOutput={renameAiStudioSavedOutput}
            onRestoreAsset={restoreStudioAsset}
            onSaveOutput={saveAiStudioOutput}
            onSelectAsset={setSelectedAsset}
            onSelectContentType={setStudioSelectedContentType}
            onSelectTemplate={selectAiStudioTemplate}
            onSetAssetFilter={setAssetFilter}
            onSetAssetSort={setAssetSort}
            onSetAssetViewMode={setAssetViewMode}
            onStudioAction={runAiStudioAction}
            onToggleAssetFavorite={toggleAiAssetFavorite}
            onToolsOpenChange={setStudioToolsOpen}
            productListState={catalogProductListState}
            recentOutputs={studioRecentOutputs}
            savedOutputs={studioSavedOutputs}
            selectedAsset={selectedAsset}
            selectedContentType={studioSelectedContentType}
            selectedTemplate={studioSelectedTemplate}
            toolsOpen={studioToolsOpen}
          />
        ) : isCrmModule ? (
          <ClientHubDashboard
            canManageClients={canManageCustomers}
            clientForm={clientHubForm}
            clientFormMode={clientHubFormMode}
            clientListState={clientHubListState}
            clientMutationState={clientHubMutationState}
            clientSearch={clientHubSearch}
            clientStatusFilter={clientHubStatusFilter}
            clientTypeFilter={clientHubTypeFilter}
            editingClient={editingClient}
            isWorkspaceVerified={isWorkspaceVerified}
            onArchiveClient={archiveClient}
            onCancelClientForm={cancelClientForm}
            onClientFormChange={setClientHubForm}
            onClientSearchChange={(search) => {
              setClientHubSearch(search);
              setClientHubMutationState({ status: "idle" });
            }}
            onClientStatusFilterChange={(status) => {
              setClientHubStatusFilter(status);
              setClientHubMutationState({ status: "idle" });
            }}
            onClientTypeFilterChange={(type) => {
              setClientHubTypeFilter(type);
              setClientHubMutationState({ status: "idle" });
            }}
            onEditClient={startEditClient}
            onStartCreateClient={startCreateClient}
            onSubmitClientForm={submitClientForm}
          />
        ) : isCatalogModule ? (
          <CatalogDashboard
            canManageCatalog={canManageProducts}
            catalogState={catalogState}
            categoryForm={categoryForm}
            categoryFormMode={categoryFormMode}
            categoryListState={catalogCategoryListState}
            categoryMutationState={categoryMutationState}
            editingCategory={editingCategory}
            editingProduct={editingProduct}
            isWorkspaceVerified={isWorkspaceVerified}
            mutationState={mutationState}
            onCancelCategoryForm={cancelCategoryForm}
            onCancelProductForm={cancelProductForm}
            onCategoryFormChange={setCategoryForm}
            onDeleteCategory={softDeleteCategory}
            onDeleteProduct={softDeleteProduct}
            onEditCategory={startEditCategory}
            onEditProduct={startEditProduct}
            onProductCategoryFilterChange={(categoryId) => {
              setProductCategoryFilter(categoryId);
              setMutationState({ status: "idle" });
            }}
            onProductFormChange={setProductForm}
            onProductSearchChange={(search) => {
              setProductSearch(search);
              setMutationState({ status: "idle" });
            }}
            onProductStatusFilterChange={(status) => {
              setProductStatusFilter(status);
              setMutationState({ status: "idle" });
            }}
            onStartCreateCategory={startCreateCategory}
            onStartCreateProduct={startCreateProduct}
            onSubmitCategoryForm={submitCategoryForm}
            onSubmitProductForm={submitProductForm}
            productCategoryFilter={productCategoryFilter}
            productListState={catalogProductListState}
            productForm={productForm}
            productFormMode={productFormMode}
            productSearch={productSearch}
            productStatusFilter={productStatusFilter}
          />
        ) : isDocumentsModule ? (
          <DocumentsDashboard
            canManageDocuments={canManageDocuments}
            documentCategoryFilter={documentCategoryFilter}
            documentListState={documentListState}
            documentMutationState={documentMutationState}
            isWorkspaceVerified={isWorkspaceVerified}
            onCategoryFilterChange={(category) => {
              setDocumentCategoryFilter(category);
              setDocumentMutationState({ status: "idle" });
            }}
            onDeleteDocument={softDeleteDocument}
          />
        ) : isMoneyModule ? (
          <MoneyDashboard
            canManageMoney={canManagePayments}
            editingTransaction={editingMoneyTransaction}
            form={moneyForm}
            formMode={moneyFormMode}
            isWorkspaceVerified={isWorkspaceVerified}
            mutationState={moneyMutationState}
            onCancelForm={cancelMoneyForm}
            onDeleteTransaction={softDeleteMoneyTransaction}
            onEditTransaction={startEditMoneyTransaction}
            onFormChange={setMoneyForm}
            onMarkPaid={markMoneyPaid}
            onPaymentMethodFilterChange={(method) => {
              setMoneyPaymentMethodFilter(method);
              setMoneyMutationState({ status: "idle" });
            }}
            onSearchChange={(searchValue) => {
              setMoneySearch(searchValue);
              setMoneyMutationState({ status: "idle" });
            }}
            onStartCreateTransaction={startCreateMoneyTransaction}
            onStatusFilterChange={(status) => {
              setMoneyStatusFilter(status);
              setMoneyMutationState({ status: "idle" });
            }}
            onSubmitForm={submitMoneyForm}
            onTabChange={setMoneyTab}
            onTypeFilterChange={(type) => {
              setMoneyTypeFilter(type);
              setMoneyMutationState({ status: "idle" });
            }}
            paymentMethodFilter={moneyPaymentMethodFilter}
            search={moneySearch}
            statusFilter={moneyStatusFilter}
            summaryState={moneySummaryState}
            tab={moneyTab}
            transactionListState={moneyTransactionListState}
            typeFilter={moneyTypeFilter}
          />
        ) : isAnalyticsModule ? (
          <ReportsDashboard
            businessSetup={businessSetup}
            clientListState={clientHubListState}
            documentListState={documentListState}
            moneySummaryState={moneySummaryState}
            moneyTransactionListState={moneyTransactionListState}
            onTabChange={setReportTab}
            productListState={catalogProductListState}
            tab={reportTab}
          />
        ) : isStaffModule ? (
          <StaffDashboard
            currentPermissionsState={currentStaffPermissionsState}
            editingStaff={editingStaff}
            form={staffForm}
            formMode={staffFormMode}
            inviteListState={staffInviteListState}
            latestInviteLink={latestStaffInviteLink}
            listState={staffListState}
            mutationState={staffMutationState}
            onArchiveStaff={archiveStaff}
            onCancelForm={cancelStaffForm}
            onCancelInvite={cancelInvite}
            onCopyInviteLink={copyStaffInviteLink}
            onFormChange={setStaffForm}
            onResendInvite={resendInvite}
            onRestoreStaff={restoreStaff}
            onStartCreateStaff={startCreateStaff}
            onStartInviteStaff={startInviteStaff}
            onStartEditStaff={startEditStaff}
            onSubmitForm={submitStaffForm}
          />
        ) : (
          <Card>
            <SafeMessage
              message={foundationDetails.body}
              title={foundationDetails.title}
              tone="neutral"
            />
            <div className="mt-5 grid gap-3 md:grid-cols-2">
              {foundationDetails.capabilities.map((capability) => (
                <div
                  className="rounded-2xl border border-white/10 bg-black/30 p-4 text-sm text-zinc-300"
                  key={capability}
                >
                  {capability}
                </div>
              ))}
            </div>
          </Card>
        )}
        </div>
      </div>
    </AppShell>
  );
}





