export type ApiErrorCode =
  | "unauthenticated"
  | "profile_missing"
  | "workspace_missing"
  | "workspace_selection_required"
  | "workspace_invalid"
  | "forbidden"
  | "not_found"
  | "network_error"
  | "unexpected_error";

export type ApiError = {
  ok: false;
  status: number | null;
  code: ApiErrorCode;
  message: string;
};

export type ApiSuccess<T> = {
  ok: true;
  status: number;
  data: T;
};

export type ApiResult<T> = ApiSuccess<T> | ApiError;

export type HealthResponse = {
  status: string;
  phase: string;
};

export type AuthSummary = {
  authenticated: boolean;
  auth_user_id: string;
};

export type ProfileSummary = {
  id: string;
  status: string;
};

export type MeResponse = {
  auth: AuthSummary;
  profile: ProfileSummary;
};

export type WorkspaceSummary = {
  id: string;
  membership_id: string;
  membership_status: string;
};

export type CurrentWorkspaceResponse = {
  workspace: WorkspaceSummary;
  setup: WorkspaceSetupSummary;
};

export type WorkspaceListItem = {
  id: string;
  name: string;
  slug: string;
};

export type WorkspaceListResponse = {
  workspaces: WorkspaceListItem[];
};

export type WorkspaceSetupPayload = {
  name: string;
  business_type?: string | null;
  industry?: string | null;
  team_size?: string | null;
  location?: string | null;
};

export type WorkspaceSetupResponse = {
  workspace: WorkspaceSetupSummary;
};

export type WorkspaceSetupSummary = {
  name: string;
  business_type: string | null;
  industry: string | null;
  team_size: string | null;
  location: string | null;
  documents_setup_complete?: boolean;
};


export type ClientHubClientType =
  | "customer"
  | "lead"
  | "partner"
  | "vendor"
  | "other";

export type ClientHubClientStatus =
  | "active"
  | "new"
  | "contacted"
  | "qualified"
  | "inactive"
  | "archived";

export type ClientHubFollowUpStatus =
  | "none"
  | "needed"
  | "scheduled"
  | "completed"
  | "blocked";

export type ClientHubClient = {
  id: string;
  name: string;
  type: ClientHubClientType;
  phone: string | null;
  email: string | null;
  company: string | null;
  status: ClientHubClientStatus;
  follow_up_status: ClientHubFollowUpStatus;
  notes: string | null;
};

export type ClientHubClientListResponse = {
  workspace: {
    id: string;
  };
  clients: ClientHubClient[];
};

export type ClientHubClientWritePayload = {
  name: string;
  type: ClientHubClientType;
  phone?: string | null;
  email?: string | null;
  company?: string | null;
  status?: ClientHubClientStatus;
  follow_up_status?: ClientHubFollowUpStatus;
  notes?: string | null;
};
export type CrmFoundationSection = {
  status: string;
  items: Array<Record<string, string>>;
};

export type CrmFoundationResponse = {
  workspace: {
    id: string;
  };
  module: "crm";
  status: "foundation";
  contacts: CrmFoundationSection;
  leads: CrmFoundationSection;
  activity: CrmFoundationSection;
};

export type CatalogFoundationSection = {
  status: string;
  items: Array<Record<string, string>>;
};

export type CatalogFoundationResponse = {
  workspace: {
    id: string;
  };
  module: "catalog";
  status: "foundation";
  products: CatalogFoundationSection;
  categories: CatalogFoundationSection;
  pricing: CatalogFoundationSection;
  inventory: CatalogFoundationSection;
  data_contract: CatalogFoundationSection;
};

export type CatalogProductSummary = {
  id: string;
  name: string;
  slug: string;
  sku: string | null;
  description: string | null;
  type: string;
  status: string;
  unit: string;
  price: string | null;
  currency: string | null;
  stock_quantity: string | null;
  low_stock_threshold: string | null;
  category_ids: string[];
  category_names: string[];
};

export type CatalogProductWritePayload = {
  name: string;
  slug: string;
  sku?: string | null;
  description?: string | null;
  type: string;
  status: string;
  unit: string;
  price?: string | null;
  currency?: string | null;
  stock_quantity?: string | null;
  low_stock_threshold?: string | null;
  category_ids?: string[];
};

export type CatalogProductListResponse = {
  workspace: {
    id: string;
  };
  products: CatalogProductSummary[];
};

export type CatalogCategorySummary = {
  id: string;
  parent_category_id: string | null;
  name: string;
  slug: string;
  description: string | null;
  status: string;
};

export type CatalogCategoryWritePayload = {
  name: string;
  slug: string;
  description?: string | null;
  parent_category_id?: string | null;
  status: string;
};

export type CatalogCategoryListResponse = {
  workspace: {
    id: string;
  };
  categories: CatalogCategorySummary[];
};

export type BusinessDocumentCategory =
  | "Business Documents"
  | "Product Lists"
  | "Customer Files"
  | "Invoices and Bills"
  | "Policies and SOPs"
  | "FAQs and Support Knowledge"
  | "Sales and Marketing Material"
  | "Other";

export type BusinessDocumentSummary = {
  id: string;
  title: string | null;
  category: BusinessDocumentCategory;
  file_name: string;
  content_type: string | null;
  size_bytes: number | null;
  status: string;
  created_at: string;
};

export type BusinessDocumentListResponse = {
  workspace: {
    id: string;
  };
  documents: BusinessDocumentSummary[];
  setup_complete: boolean;
};

export type BusinessDocumentSetupCompleteResponse = {
  workspace: {
    id: string;
  };
  setup_complete: boolean;
};

export type MoneyTransactionType =
  | "income"
  | "expense"
  | "receivable"
  | "payable";

export type MoneyTransactionStatus =
  | "paid"
  | "pending"
  | "failed"
  | "cancelled";

export type MoneyPaymentMethod =
  | "cash"
  | "upi"
  | "bank"
  | "credit"
  | "other";

export type MoneyCounterpartyType = "customer" | "supplier" | "other";

export type MoneyTransactionSummary = {
  id: string;
  type: MoneyTransactionType;
  status: MoneyTransactionStatus;
  amount: string;
  currency: string;
  payment_method: MoneyPaymentMethod;
  counterparty_name: string | null;
  counterparty_type: MoneyCounterpartyType | null;
  category: string | null;
  note: string | null;
  transaction_date: string;
  due_date: string | null;
  paid_at: string | null;
};

export type MoneyTransactionWritePayload = {
  type: MoneyTransactionType;
  status: MoneyTransactionStatus;
  amount: string;
  currency?: string;
  payment_method: MoneyPaymentMethod;
  counterparty_name?: string | null;
  counterparty_type?: MoneyCounterpartyType | null;
  category?: string | null;
  note?: string | null;
  transaction_date: string;
  due_date?: string | null;
};

export type MoneyTransactionListResponse = {
  workspace: {
    id: string;
  };
  transactions: MoneyTransactionSummary[];
};

export type MoneySummaryResponse = {
  workspace: {
    id: string;
  };
  today_collection: string;
  today_expenses: string;
  pending_from_customers: string;
  supplier_dues: string;
  month_collection: string;
};

export type StaffPermissionKey =
  | "customers"
  | "products_stock"
  | "payments_bills"
  | "documents"
  | "reports"
  | "ask_ai"
  | "ai_studio"
  | "staff_management"
  | "settings";

export type StaffPermissionValue = {
  view: boolean;
  manage: boolean;
};

export type StaffPermissionMap = Record<
  StaffPermissionKey,
  StaffPermissionValue
>;

export type StaffMemberRole = "owner" | "manager" | "staff" | "cashier";

export type StaffMemberStatus = "active" | "invited" | "archived";
export type StaffInviteStatus =
  | "pending"
  | "accepted"
  | "cancelled"
  | "expired";

export type StaffMemberSummary = {
  id: string;
  name: string;
  email: string | null;
  phone: string | null;
  role: StaffMemberRole;
  status: StaffMemberStatus;
  permissions: StaffPermissionMap;
  created_at: string;
  updated_at: string;
  archived_at?: string | null;
};

export type StaffMemberWritePayload = {
  name: string;
  email?: string | null;
  phone?: string | null;
  role: StaffMemberRole;
  status: StaffMemberStatus;
  permissions: StaffPermissionMap;
};

export type StaffMemberListResponse = {
  workspace: {
    id: string;
  };
  members: StaffMemberSummary[];
};

export type StaffInviteSummary = {
  id: string;
  staff_member_id: string;
  email: string | null;
  phone: string | null;
  status: StaffInviteStatus;
  expires_at: string;
  created_at: string;
  updated_at: string;
  cancelled_at?: string | null;
  last_sent_at?: string | null;
};

export type StaffInviteListResponse = {
  workspace: {
    id: string;
  };
  invites: StaffInviteSummary[];
};

export type CreateStaffInviteRequest = {
  name: string;
  email?: string | null;
  phone?: string | null;
  role: StaffMemberRole;
  permissions: StaffPermissionMap;
  expires_in_days?: number;
};

export type StaffInviteCreateResponse = StaffInviteSummary & {
  invite_token: string;
  invite_link: string;
};

export type StaffInvitePreview = {
  workspace_id: string;
  workspace_name?: string | null;
  staff_member_name: string;
  role: StaffMemberRole;
  email: string | null;
  phone: string | null;
  expires_at: string;
  status: StaffInviteStatus;
};

export type StaffInviteAcceptResponse = {
  workspace_id: string;
  staff_member_id: string;
  role: StaffMemberRole;
  permissions: StaffPermissionMap;
  status: "active";
};

export type CurrentStaffPermissionsResponse = {
  workspace: {
    id: string;
  };
  role: StaffMemberRole;
  status: StaffMemberStatus;
  permissions: StaffPermissionMap;
  source: string;
};

export type UserAppPreferences = {
  language: "english" | "hinglish" | "hindi" | "urdu";
  theme: "dark";
  date_format: "dd_mmm_yyyy" | "dd_mm_yyyy" | "mm_dd_yyyy" | "yyyy_mm_dd";
  default_dashboard_view: "overview" | "modules" | "reports";
};

export type WorkspaceAppPreferences = {
  currency: "INR" | "USD" | "AED" | "SAR" | string;
};

export type SettingsPreferences = {
  user: UserAppPreferences;
  workspace: WorkspaceAppPreferences;
};

export type UpdateSettingsPreferencesRequest = {
  user?: Partial<UserAppPreferences>;
  workspace?: Partial<WorkspaceAppPreferences>;
};


export type AiBrainChatRequest = {
  message: string;
  conversation_id?: string | null;
};

export type AiBrainActionPreview = {
  id: string;
  action_type: string;
  summary: string;
  payload: Record<string, unknown>;
  missing_details: string[];
  permission_key: StaffPermissionKey;
  permission_action: "view" | "manage";
  confirmation_level: "none" | "normal" | "strong";
  status: string;
  expires_at: string;
};

export type AiBrainChatResponse = {
  message: string;
  conversation_id: string | null;
  workspace: {
    name: string;
    business_type: string | null;
    industry: string | null;
    team_size: string | null;
    location: string | null;
  };
  documents: Array<{
    title: string | null;
    category: BusinessDocumentCategory;
    file_name: string;
    status: string;
  }>;
  capabilities: string[];
  limitations: string[];
  action_preview?: AiBrainActionPreview | null;
};

export type AiBrainActionConfirmRequest = {
  action_plan_id: string;
};

export type AiBrainActionConfirmResponse = {
  message: string;
  action_plan_id: string;
  action_type: string;
  status: string;
  execution_enabled: boolean;
};

export type AiStudioGenerateRequest = {
  action?: string | null;
  action_details?: string | null;
  audience_context?: string | null;
  brand_voice?: {
    brand_style?: string | null;
    business_tone?: string | null;
    words_to_avoid?: string | null;
    words_to_use?: string | null;
  } | null;
  business_context?: {
    business_type?: string | null;
    industry?: string | null;
    location?: string | null;
    name?: string | null;
  } | null;
  campaign_mode?: boolean;
  command: string;
  content_type?: string | null;
  extra_details?: string | null;
  generation_type?: "auto" | "text" | "image" | "voice" | "video" | null;
  image_action?: string | null;
  voice_action?: string | null;
  video_action?: string | null;
  image_style?: string | null;
  aspect_ratio?: string | null;
  text_to_include?: string | null;
  background?: string | null;
  lighting?: string | null;
  camera_look?: string | null;
  negative_instructions?: string | null;
  source_image_provided?: boolean;
  source_image_name?: string | null;
  replacement_background?: string | null;
  language?: string | null;
  offer_details?: string | null;
  platform?: string | null;
  previous_output?: string | null;
  product_context?: {
    category?: string | null;
    description?: string | null;
    name?: string | null;
    price?: string | null;
    stock?: string | null;
  } | null;
  product_or_service?: string | null;
  promotion_goal?: string | null;
  target_customers?: string | null;
  template?: string | null;
  tone?: string | null;
};

export type AiStudioGenerateResponse = {
  asset_id?: string | null;
  id?: string | null;
  content_type: string;
  created_at?: string | null;
  download_url?: string | null;
  estimated_wait_message?: string | null;
  generation_time?: number | null;
  generated_text?: string | null;
  generation_type: "text" | "image" | "voice" | "video";
  language: string;
  media_prompt?: string | null;
  negative_prompt?: string | null;
  image_action?: string | null;
  image_style?: string | null;
  aspect_ratio?: string | null;
  job_id?: string | null;
  text_to_include?: string | null;
  layout_notes?: string | null;
  generation_metadata?: Record<string, unknown>;
  media_status?: string | null;
  media_type?: string | null;
  media_url?: string | null;
  missing_details: string[];
  on_screen_text?: string[];
  output_file_url?: string | null;
  output_preview_url?: string | null;
  preview_url?: string | null;
  prompt_used?: string | null;
  provider_name?: string | null;
  provider_status?: string | null;
  provider_message?: string | null;
  safety_note?: string | null;
  scenes?: string[];
  script?: string | null;
  status: "completed" | "failed" | "needs_input" | "provider_unavailable";
  storyboard?: string | null;
  suggestions: string[];
  voiceover?: string | null;
};

export type AiAssetType =
  | "image"
  | "voice"
  | "video"
  | "document"
  | "campaign"
  | "other";

export type AiAssetStatus =
  | "active"
  | "archived"
  | "deleted"
  | "processing"
  | "failed";

export type AiAssetSummary = {
  id: string;
  workspace_id: string;
  created_by: string | null;
  source_asset_id: string | null;
  source_generation_id: string | null;
  asset_type: AiAssetType;
  name: string;
  prompt: string | null;
  content_text: string | null;
  description: string | null;
  folder: string | null;
  tags: string[];
  is_favorite: boolean;
  status: AiAssetStatus;
  engine: string | null;
  provider: string | null;
  model: string | null;
  platform: string | null;
  aspect_ratio: string | null;
  duration_seconds: number | null;
  size_bytes: number | null;
  mime_type: string | null;
  media_url: string | null;
  preview_url: string | null;
  download_url: string | null;
  storage_bucket: string | null;
  storage_path: string | null;
  generation_time_seconds: number | null;
  metadata: Record<string, unknown>;
  created_at: string;
  updated_at: string;
  archived_at: string | null;
  restored_at: string | null;
  deleted_at: string | null;
};

export type AiAssetListResponse = {
  workspace: {
    id: string;
  };
  assets: AiAssetSummary[];
};

export type AiAssetWritePayload = {
  asset_type: AiAssetType;
  name: string;
  prompt?: string | null;
  content_text?: string | null;
  description?: string | null;
  folder?: string | null;
  tags?: string[];
  status?: AiAssetStatus;
  engine?: string | null;
  provider?: string | null;
  model?: string | null;
  platform?: string | null;
  aspect_ratio?: string | null;
  duration_seconds?: number | null;
  size_bytes?: number | null;
  mime_type?: string | null;
  media_url?: string | null;
  preview_url?: string | null;
  download_url?: string | null;
  storage_bucket?: string | null;
  storage_path?: string | null;
  generation_time_seconds?: number | null;
  source_generation_id?: string | null;
  source_asset_id?: string | null;
  metadata?: Record<string, unknown>;
};

export type AiAssetUpdatePayload = {
  name?: string;
  prompt?: string | null;
  content_text?: string | null;
  description?: string | null;
  folder?: string | null;
  tags?: string[];
  is_favorite?: boolean;
  platform?: string | null;
  metadata?: Record<string, unknown>;
};


