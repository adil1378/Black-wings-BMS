import { apiDelete, apiGet, apiPatch, apiPost, apiPostFormData } from "./client";
import type {
  AiBrainActionConfirmResponse,
  AiBrainChatRequest,
  AiBrainChatResponse,
  AiAssetListResponse,
  AiAssetStatus,
  AiAssetSummary,
  AiAssetType,
  AiAssetUpdatePayload,
  AiAssetWritePayload,
  AiStudioGenerateRequest,
  AiStudioGenerateResponse,
  ApiResult,
  BusinessDocumentCategory,
  BusinessDocumentListResponse,
  BusinessDocumentSetupCompleteResponse,
  BusinessDocumentSummary,
  CatalogFoundationResponse,
  CatalogCategoryListResponse,
  CatalogCategorySummary,
  CatalogCategoryWritePayload,
  CatalogProductListResponse,
  CatalogProductSummary,
  CatalogProductWritePayload,
  ClientHubClient,
  ClientHubClientListResponse,
  ClientHubClientStatus,
  ClientHubClientType,
  ClientHubClientWritePayload,
  CrmFoundationResponse,
  CurrentStaffPermissionsResponse,
  CreateStaffInviteRequest,
  CurrentWorkspaceResponse,
  HealthResponse,
  MeResponse,
  MoneyPaymentMethod,
  MoneySummaryResponse,
  MoneyTransactionSummary,
  MoneyTransactionListResponse,
  MoneyTransactionStatus,
  MoneyTransactionType,
  MoneyTransactionWritePayload,
  StaffInviteAcceptResponse,
  StaffInviteCreateResponse,
  StaffInviteListResponse,
  StaffInvitePreview,
  StaffInviteSummary,
  StaffMemberListResponse,
  StaffMemberSummary,
  StaffMemberWritePayload,
  SettingsPreferences,
  UpdateSettingsPreferencesRequest,
  WorkspaceSetupPayload,
  WorkspaceSetupResponse,
  WorkspaceListResponse,
} from "./types";


export function sendAiBrainChat(options: {
  token?: string;
  workspaceId?: string;
  payload: AiBrainChatRequest;
}): Promise<ApiResult<AiBrainChatResponse>> {
  return apiPost<AiBrainChatResponse>("/api/v1/ai/brain/chat", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.payload,
  });
}

export function confirmAiBrainAction(options: {
  token?: string;
  workspaceId?: string;
  actionPlanId: string;
}): Promise<ApiResult<AiBrainActionConfirmResponse>> {
  return apiPost<AiBrainActionConfirmResponse>(
    "/api/v1/ai/brain/actions/confirm",
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: { action_plan_id: options.actionPlanId },
    },
  );
}

export function generateAiStudioContent(options: {
  token?: string;
  workspaceId?: string;
  payload: AiStudioGenerateRequest;
}): Promise<ApiResult<AiStudioGenerateResponse>> {
  return apiPost<AiStudioGenerateResponse>("/api/v1/ai/studio/generate", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.payload,
  });
}

export function listAiAssets(options: {
  token?: string;
  workspaceId?: string;
  type?: AiAssetType | "all";
  status?: AiAssetStatus;
  search?: string;
  favorite?: boolean;
  folder?: string;
  tag?: string;
  dateFilter?: "today" | "week" | "recent";
  sort?: "newest" | "oldest" | "az" | "type" | "size";
}): Promise<ApiResult<AiAssetListResponse>> {
  const params = new URLSearchParams();
  if (options.type && options.type !== "all") {
    params.set("type", options.type);
  }
  if (options.status) {
    params.set("status", options.status);
  }
  if (options.search?.trim()) {
    params.set("search", options.search.trim());
  }
  if (typeof options.favorite === "boolean") {
    params.set("favorite", String(options.favorite));
  }
  if (options.folder?.trim()) {
    params.set("folder", options.folder.trim());
  }
  if (options.tag?.trim()) {
    params.set("tag", options.tag.trim());
  }
  if (options.dateFilter) {
    params.set("date_filter", options.dateFilter);
  }
  if (options.sort) {
    params.set("sort", options.sort);
  }
  const query = params.toString();
  return apiGet<AiAssetListResponse>(
    `/api/v1/ai/assets${query ? `?${query}` : ""}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function createAiAsset(options: {
  token?: string;
  workspaceId?: string;
  asset: AiAssetWritePayload;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiPost<AiAssetSummary>("/api/v1/ai/assets", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.asset,
  });
}

export function updateAiAsset(options: {
  token?: string;
  workspaceId?: string;
  assetId: string;
  asset: AiAssetUpdatePayload;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiPatch<AiAssetSummary>(`/api/v1/ai/assets/${options.assetId}`, {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.asset,
  });
}

export function duplicateAiAsset(options: {
  token?: string;
  workspaceId?: string;
  assetId: string;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiPost<AiAssetSummary>(
    `/api/v1/ai/assets/${options.assetId}/duplicate`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}

export function archiveAiAsset(options: {
  token?: string;
  workspaceId?: string;
  assetId: string;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiPatch<AiAssetSummary>(
    `/api/v1/ai/assets/${options.assetId}/archive`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}

export function restoreAiAsset(options: {
  token?: string;
  workspaceId?: string;
  assetId: string;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiPatch<AiAssetSummary>(
    `/api/v1/ai/assets/${options.assetId}/restore`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}

export function deleteAiAsset(options: {
  token?: string;
  workspaceId?: string;
  assetId: string;
}): Promise<ApiResult<AiAssetSummary>> {
  return apiDelete<AiAssetSummary>(`/api/v1/ai/assets/${options.assetId}`, {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function getHealth(): Promise<ApiResult<HealthResponse>> {
  return apiGet<HealthResponse>("/health");
}

export function getCurrentUserContext(
  token?: string,
): Promise<ApiResult<MeResponse>> {
  return apiGet<MeResponse>("/api/v1/me", { token });
}

export function getCurrentWorkspaceContext(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<CurrentWorkspaceResponse>> {
  return apiGet<CurrentWorkspaceResponse>("/api/v1/workspaces/current", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function getWorkspaceList(
  token?: string,
): Promise<ApiResult<WorkspaceListResponse>> {
  return apiGet<WorkspaceListResponse>("/api/v1/workspaces", { token });
}

export function updateCurrentWorkspaceSetup(options: {
  token?: string;
  workspaceId?: string;
  setup: WorkspaceSetupPayload;
}): Promise<ApiResult<WorkspaceSetupResponse>> {
  return apiPatch<WorkspaceSetupResponse>("/api/v1/workspaces/current/setup", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.setup,
  });
}


export function listClientHubClients(options: {
  token?: string;
  workspaceId?: string;
  status?: ClientHubClientStatus | "all";
  type?: ClientHubClientType | "all";
  search?: string;
}): Promise<ApiResult<ClientHubClientListResponse>> {
  const params = new URLSearchParams();
  if (options.status && options.status !== "all") {
    params.set("status", options.status);
  }
  if (options.type && options.type !== "all") {
    params.set("type", options.type);
  }
  if (options.search?.trim()) {
    params.set("search", options.search.trim());
  }
  const query = params.toString();
  return apiGet<ClientHubClientListResponse>(
    `/api/v1/client-hub/clients${query ? `?${query}` : ""}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function createClientHubClient(options: {
  token?: string;
  workspaceId?: string;
  client: ClientHubClientWritePayload;
}): Promise<ApiResult<ClientHubClient>> {
  return apiPost<ClientHubClient>("/api/v1/client-hub/clients", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.client,
  });
}

export function updateClientHubClient(options: {
  token?: string;
  workspaceId?: string;
  clientId: string;
  client: ClientHubClientWritePayload;
}): Promise<ApiResult<ClientHubClient>> {
  return apiPatch<ClientHubClient>(
    `/api/v1/client-hub/clients/${options.clientId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: options.client,
    },
  );
}

export function deleteClientHubClient(options: {
  token?: string;
  workspaceId?: string;
  clientId: string;
}): Promise<ApiResult<ClientHubClient>> {
  return apiDelete<ClientHubClient>(
    `/api/v1/client-hub/clients/${options.clientId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}
export function getCrmFoundation(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<CrmFoundationResponse>> {
  return apiGet<CrmFoundationResponse>("/api/v1/crm/foundation", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function getCatalogFoundation(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<CatalogFoundationResponse>> {
  return apiGet<CatalogFoundationResponse>("/api/v1/catalog/foundation", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function getCatalogProducts(options: {
  token?: string;
  workspaceId?: string;
  search?: string;
  categoryId?: string;
  status?: string;
}): Promise<ApiResult<CatalogProductListResponse>> {
  const params = new URLSearchParams();
  if (options.search?.trim()) {
    params.set("search", options.search.trim());
  }
  if (options.categoryId && options.categoryId !== "all") {
    params.set("category_id", options.categoryId);
  }
  if (options.status && options.status !== "all") {
    params.set("status", options.status);
  }
  const query = params.toString();
  return apiGet<CatalogProductListResponse>(
    `/api/v1/catalog/products${query ? `?${query}` : ""}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function getCatalogCategories(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<CatalogCategoryListResponse>> {
  return apiGet<CatalogCategoryListResponse>("/api/v1/catalog/categories", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}


export function createCatalogCategory(options: {
  token?: string;
  workspaceId?: string;
  category: CatalogCategoryWritePayload;
}): Promise<ApiResult<CatalogCategorySummary>> {
  return apiPost<CatalogCategorySummary>("/api/v1/catalog/categories", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.category,
  });
}

export function updateCatalogCategory(options: {
  token?: string;
  workspaceId?: string;
  categoryId: string;
  category: CatalogCategoryWritePayload;
}): Promise<ApiResult<CatalogCategorySummary>> {
  return apiPatch<CatalogCategorySummary>(
    `/api/v1/catalog/categories/${options.categoryId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: options.category,
    },
  );
}

export function deleteCatalogCategory(options: {
  token?: string;
  workspaceId?: string;
  categoryId: string;
}): Promise<ApiResult<CatalogCategorySummary>> {
  return apiDelete<CatalogCategorySummary>(
    `/api/v1/catalog/categories/${options.categoryId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}
export function createCatalogProduct(options: {
  token?: string;
  workspaceId?: string;
  product: CatalogProductWritePayload;
}): Promise<ApiResult<CatalogProductSummary>> {
  return apiPost<CatalogProductSummary>("/api/v1/catalog/products", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.product,
  });
}

export function updateCatalogProduct(options: {
  token?: string;
  workspaceId?: string;
  productId: string;
  product: CatalogProductWritePayload;
}): Promise<ApiResult<CatalogProductSummary>> {
  return apiPatch<CatalogProductSummary>(
    `/api/v1/catalog/products/${options.productId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: options.product,
    },
  );
}

export function deleteCatalogProduct(options: {
  token?: string;
  workspaceId?: string;
  productId: string;
}): Promise<ApiResult<CatalogProductSummary>> {
  return apiDelete<CatalogProductSummary>(
    `/api/v1/catalog/products/${options.productId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function getBusinessDocuments(options: {
  token?: string;
  workspaceId?: string;
  category?: BusinessDocumentCategory;
}): Promise<ApiResult<BusinessDocumentListResponse>> {
  const path = options.category
    ? `/api/v1/documents?category=${encodeURIComponent(options.category)}`
    : "/api/v1/documents";
  return apiGet<BusinessDocumentListResponse>(path, {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function uploadBusinessDocument(options: {
  token?: string;
  workspaceId?: string;
  formData: FormData;
}): Promise<ApiResult<BusinessDocumentSummary>> {
  return apiPostFormData<BusinessDocumentSummary>(
    "/api/v1/documents/upload",
    options.formData,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function deleteBusinessDocument(options: {
  token?: string;
  workspaceId?: string;
  documentId: string;
}): Promise<ApiResult<BusinessDocumentSummary>> {
  return apiDelete<BusinessDocumentSummary>(
    `/api/v1/documents/${options.documentId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function markBusinessDocumentsSetupComplete(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<BusinessDocumentSetupCompleteResponse>> {
  return apiPatch<BusinessDocumentSetupCompleteResponse>(
    "/api/v1/documents/setup-complete",
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function listMoneyTransactions(options: {
  token?: string;
  workspaceId?: string;
  type?: MoneyTransactionType | "all";
  status?: MoneyTransactionStatus | "all";
  paymentMethod?: MoneyPaymentMethod | "all";
  dateFrom?: string;
  dateTo?: string;
  search?: string;
}): Promise<ApiResult<MoneyTransactionListResponse>> {
  const params = new URLSearchParams();
  if (options.type && options.type !== "all") {
    params.set("type", options.type);
  }
  if (options.status && options.status !== "all") {
    params.set("status", options.status);
  }
  if (options.paymentMethod && options.paymentMethod !== "all") {
    params.set("payment_method", options.paymentMethod);
  }
  if (options.dateFrom) {
    params.set("date_from", options.dateFrom);
  }
  if (options.dateTo) {
    params.set("date_to", options.dateTo);
  }
  if (options.search?.trim()) {
    params.set("search", options.search.trim());
  }
  const query = params.toString();
  return apiGet<MoneyTransactionListResponse>(
    `/api/v1/money/transactions${query ? `?${query}` : ""}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function createMoneyTransaction(options: {
  token?: string;
  workspaceId?: string;
  transaction: MoneyTransactionWritePayload;
}): Promise<ApiResult<MoneyTransactionSummary>> {
  return apiPost<MoneyTransactionSummary>("/api/v1/money/transactions", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.transaction,
  });
}

export function updateMoneyTransaction(options: {
  token?: string;
  workspaceId?: string;
  transactionId: string;
  transaction: Partial<MoneyTransactionWritePayload>;
}): Promise<ApiResult<MoneyTransactionSummary>> {
  return apiPatch<MoneyTransactionSummary>(
    `/api/v1/money/transactions/${options.transactionId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: options.transaction,
    },
  );
}

export function deleteMoneyTransaction(options: {
  token?: string;
  workspaceId?: string;
  transactionId: string;
}): Promise<ApiResult<MoneyTransactionSummary>> {
  return apiDelete<MoneyTransactionSummary>(
    `/api/v1/money/transactions/${options.transactionId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function markMoneyTransactionPaid(options: {
  token?: string;
  workspaceId?: string;
  transactionId: string;
}): Promise<ApiResult<MoneyTransactionSummary>> {
  return apiPatch<MoneyTransactionSummary>(
    `/api/v1/money/transactions/${options.transactionId}/mark-paid`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function getMoneySummary(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<MoneySummaryResponse>> {
  return apiGet<MoneySummaryResponse>("/api/v1/money/summary", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function getCurrentStaffPermissions(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<CurrentStaffPermissionsResponse>> {
  return apiGet<CurrentStaffPermissionsResponse>(
    "/api/v1/staff/permissions/current",
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function getSettingsPreferences(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<SettingsPreferences>> {
  return apiGet<SettingsPreferences>("/api/v1/settings/preferences", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function updateSettingsPreferences(options: {
  token?: string;
  workspaceId?: string;
  preferences: UpdateSettingsPreferencesRequest;
}): Promise<ApiResult<SettingsPreferences>> {
  return apiPatch<SettingsPreferences>("/api/v1/settings/preferences", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.preferences,
  });
}

export function listStaffMembers(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<StaffMemberListResponse>> {
  return apiGet<StaffMemberListResponse>("/api/v1/staff/members", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function listStaffInvites(options: {
  token?: string;
  workspaceId?: string;
}): Promise<ApiResult<StaffInviteListResponse>> {
  return apiGet<StaffInviteListResponse>("/api/v1/staff/invites", {
    token: options.token,
    workspaceId: options.workspaceId,
  });
}

export function createStaffInvite(options: {
  token?: string;
  workspaceId?: string;
  invite: CreateStaffInviteRequest;
}): Promise<ApiResult<StaffInviteCreateResponse>> {
  return apiPost<StaffInviteCreateResponse>("/api/v1/staff/invites", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.invite,
  });
}

export function cancelStaffInvite(options: {
  token?: string;
  workspaceId?: string;
  inviteId: string;
}): Promise<ApiResult<StaffInviteSummary>> {
  return apiPost<StaffInviteSummary>(
    `/api/v1/staff/invites/${options.inviteId}/cancel`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}

export function resendStaffInvite(options: {
  token?: string;
  workspaceId?: string;
  inviteId: string;
}): Promise<ApiResult<StaffInviteCreateResponse>> {
  return apiPost<StaffInviteCreateResponse>(
    `/api/v1/staff/invites/${options.inviteId}/resend`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}

export function previewStaffInvite(options: {
  token: string;
}): Promise<ApiResult<StaffInvitePreview>> {
  return apiGet<StaffInvitePreview>(
    `/api/v1/staff/invites/accept?token=${encodeURIComponent(options.token)}`,
  );
}

export function acceptStaffInvite(options: {
  token?: string;
  inviteToken: string;
}): Promise<ApiResult<StaffInviteAcceptResponse>> {
  return apiPost<StaffInviteAcceptResponse>("/api/v1/staff/invites/accept", {
    token: options.token,
    body: { token: options.inviteToken },
  });
}

export function createStaffMember(options: {
  token?: string;
  workspaceId?: string;
  member: StaffMemberWritePayload;
}): Promise<ApiResult<StaffMemberSummary>> {
  return apiPost<StaffMemberSummary>("/api/v1/staff/members", {
    token: options.token,
    workspaceId: options.workspaceId,
    body: options.member,
  });
}

export function updateStaffMember(options: {
  token?: string;
  workspaceId?: string;
  memberId: string;
  member: StaffMemberWritePayload;
}): Promise<ApiResult<StaffMemberSummary>> {
  return apiPatch<StaffMemberSummary>(
    `/api/v1/staff/members/${options.memberId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: options.member,
    },
  );
}

export function archiveStaffMember(options: {
  token?: string;
  workspaceId?: string;
  memberId: string;
}): Promise<ApiResult<StaffMemberSummary>> {
  return apiDelete<StaffMemberSummary>(
    `/api/v1/staff/members/${options.memberId}`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
    },
  );
}

export function restoreStaffMember(options: {
  token?: string;
  workspaceId?: string;
  memberId: string;
}): Promise<ApiResult<StaffMemberSummary>> {
  return apiPatch<StaffMemberSummary>(
    `/api/v1/staff/members/${options.memberId}/restore`,
    {
      token: options.token,
      workspaceId: options.workspaceId,
      body: {},
    },
  );
}



