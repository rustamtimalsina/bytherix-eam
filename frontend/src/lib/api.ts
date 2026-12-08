
export interface AuditLogItem {
  id: string;
  organization_id: string;
  actor_id: string | null;
  actor_email: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  severity: "info" | "warning" | "critical";
  details: string;
  ip_address: string;
  created_at: string;
}

export interface AuditLogListResponse {
  items: AuditLogItem[];
  total: number;
  page: number;
  limit: number;
}

export interface AuditStats {
  total_events: number;
  info_count: number;
  warning_count: number;
  critical_count: number;
}

/**
 * Bytherix EAM Enterprise API Client
 * Connects directly to FastAPI backend at /api/v1
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api/v1";

export interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  is_platform_operator: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
  organization_id: string;
  role: string;
}

export interface DocumentItem {
  id: string;
  organization_id: string;
  title: string;
  filename: string;
  file_size_bytes: number;
  mime_type: string;
  checksum: string;
  status: "queued" | "processing" | "indexed" | "failed" | "deleting";
  page_count: number | null;
  version?: number;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface DocumentDownloadUrlResponse {
  document_id: string;
  filename: string;
  download_url: string;
  storage_provider: "minio" | "s3" | "local";
  expires_in_seconds: number;
}

export interface SynthesisExportRequest {
  document_ids: string[];
  title?: string;
  synthesis_text?: string;
  format?: "pdf" | "markdown" | "slides";
}

export interface SynthesisEmailRequest {
  document_ids: string[];
  recipients: string[];
  title?: string;
  synthesis_text?: string;
  notes?: string;
}

export interface SynthesisEmailResponse {
  success: boolean;
  message: string;
  recipients_count: number;
  recipients: string[];
  filename: string;
  dossier_title: string;
  audit_event_id?: string | null;
}

export interface BenchmarkProbeResult {
  probe_id: string;
  category: string;
  question: string;
  answer: string;
  groundedness_score: number;
  context_relevance_score: number;
  answer_relevance_score: number;
  composite_probe_score: number;
  hallucination_risk: string;
  source_chunk_index: number;
  source_page: number;
  latency_ms: number;
  similarity_score: number;
}

export interface DocumentBenchmarkResponse {
  document_id: string;
  document_title: string;
  document_filename: string;
  document_checksum: string;
  total_chunks: number;
  probes_executed: number;
  composite_score: number;
  average_groundedness: number;
  average_context_relevance: number;
  average_answer_relevance: number;
  grade: string;
  hallucination_verdict: string;
  execution_time_ms: number;
  timestamp: string;
  probes: BenchmarkProbeResult[];
  compliance_attestation: string;
}

export interface BulkAuditDocumentSummary {
  document_id: string;
  document_title: string;
  document_filename: string;
  chunks_scanned: number;
  composite_score: number;
  average_groundedness: number;
  grade: string;
  dlp_findings_count: number;
  dlp_categories: string[];
}

export interface BulkAuditResponse {
  organization_id: string;
  organization_name: string;
  audited_at: string;
  audited_by: string;
  total_documents: number;
  total_chunks_scanned: number;
  average_composite_score: number;
  average_groundedness: number;
  overall_grade: string;
  total_dlp_findings: number;
  documents: BulkAuditDocumentSummary[];
  compliance_attestation: string;
  audit_event_id?: string | null;
}

export interface RAGDriftBaselineOut {
  id: string;
  organization_id: string;
  document_id: string;
  document_title: string;
  document_filename: string;
  baseline_composite_score: number;
  baseline_groundedness: number;
  baseline_grade: string;
  latest_composite_score: number;
  latest_groundedness: number;
  latest_grade: string;
  drift_threshold: number;
  drift_delta: number;
  status: "healthy" | "drift_detected";
  last_checked_at?: string | null;
  created_by?: string | null;
}

export interface RAGDriftCheckResponse {
  organization_id: string;
  checked_count: number;
  alerts_triggered: number;
  checked_at: string;
  results: RAGDriftBaselineOut[];
}

export interface CustomRegexTestRequest {
  pattern: string;
  sample_text: string;
  rule_name?: string;
}

export interface CustomRegexTestResponse {
  is_valid_regex: boolean;
  matches_count: number;
  masked_text: string;
  matched_segments: string[];
  error_message: string | null;
}

export interface CustomDLPRuleItem {
  id?: string;
  name: string;
  pattern: string;
  enabled: boolean;
}

export interface WorkspacePolicyResponse {
  id: string;
  organization_id: string;
  system_prompt_override: string;
  citation_strictness: "strict" | "balanced" | "creative";
  min_similarity_threshold: number;
  refusal_message: string;
  blocked_topics: string[];
  custom_dlp_rules: CustomDLPRuleItem[];
  enforce_on_agents: boolean;
  updated_by?: string | null;
}

export interface WorkspacePolicyUpdateRequest {
  system_prompt_override?: string;
  citation_strictness?: "strict" | "balanced" | "creative";
  min_similarity_threshold?: number;
  refusal_message?: string;
  blocked_topics?: string[];
  custom_dlp_rules?: CustomDLPRuleItem[];
  enforce_on_agents?: boolean;
}

export interface SourceCitation {
  document_id: string;
  document_title: string;
  page_number: number;
  chunk_index: number;
  snippet: string;
  similarity_score: number;
}

export interface ChatResponse {
  answer: string;
  sources: SourceCitation[];
  model: string;
  prompt_tokens: number;
  completion_tokens: number;
}

export interface MessageItem {
  id: string;
  sender: "user" | "assistant";
  content: string;
  sources: SourceCitation[];
  model?: string;
  created_at: string;
}

export interface WorkflowDefinition {
  id: string;
  name: string;
  description: string;
  category: string;
  allowed_tools: string[];
  has_approval_gate: boolean;
}

export interface AgentRetrievedChunk {
  document_title: string;
  page_number: number;
  similarity_score: number;
  snippet: string;
}

export interface AgentStepTraceItem {
  id: string;
  step_number: number;
  thought: string | null;
  tool_name: string | null;
  tool_input: string | null;
  tool_output: string | null;
  status: string;
  requires_approval: boolean;
  latency_ms?: number;
  tokens_used?: number;
  guardrail_status?: string;
  retrieved_chunks?: AgentRetrievedChunk[];
  created_at: string;
}

export interface AgentExecutionSummary {
  id: string;
  workflow_name: string;
  status: "running" | "pending_approval" | "completed" | "failed" | "rejected";
  input_prompt: string;
  total_steps: number;
  has_pending_approval: boolean;
  created_at: string;
  updated_at: string;
}

export interface AgentExecutionDetail {
  id: string;
  workflow_name: string;
  status: "running" | "pending_approval" | "completed" | "failed" | "rejected";
  input_prompt: string;
  final_output: string | null;
  total_steps: number;
  pending_tool_name: string | null;
  pending_tool_args: string | null;
  traces: AgentStepTraceItem[];
  created_at: string;
  updated_at: string;
}

export interface SessionSummary {
  id: string;
  title: string;
  message_count: number;
  updated_at: string;
  created_at: string;
}


export interface RegisteredModelSummary {
  id: string;
  name: string;
  description?: string;
  task_type: string;
  active_version_id?: string;
  active_version_name?: string;
  total_versions: number;
  created_at: string;
}

export interface ModelVersionDetail {
  id: string;
  registered_model_id: string;
  version: string;
  lifecycle_stage: string;
  artifact_checksum: string;
  input_schema: string;
  output_schema: string;
  parameters: string;
  training_data_ref?: string;
  accuracy_score?: number;
  latency_p95_ms?: number;
  promoted_by?: string;
  promoted_at?: string;
  created_at: string;
}

export interface RegisteredModelDetail {
  id: string;
  organization_id: string;
  name: string;
  description?: string;
  task_type: string;
  active_version_id?: string;
  created_at: string;
  versions: ModelVersionDetail[];
}

export interface PredictionResult {
  model_name: string;
  version: string;
  prediction: string;
  latency_ms: number;
  tokens_consumed: number;
  lifecycle_stage: string;
}

export interface ModelMonitoringStatus {
  model_id: string;
  model_name: string;
  active_version?: string;
  active_version_id?: string;
  baseline_latency_p95_ms: number;
  current_latency_p95_ms: number;
  latency_drift_percent: number;
  is_drift_detected: boolean;
  alert_severity: "healthy" | "warning" | "critical";
  error_rate_percent: number;
  total_predictions: number;
  rollback_candidate_id?: string;
  rollback_candidate_version?: string;
  recommendation: string;
}

export interface SessionDetail {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: MessageItem[];
}

export interface UsageSummary {
  organization_id: string;
  plan_tier: string;
  token_allowance: number;
  tokens_used: number;
  prompt_tokens: number;
  completion_tokens: number;
  queries_count: number;
  percentage_used: number;
  documents_count: number;
  documents_limit: number;
  is_quota_exceeded: boolean;
  is_quota_warning?: boolean;
  warning_threshold?: number;
  quota_status?: "healthy" | "warning" | "exceeded";
}

export interface QuotaAlertItem {
  alert_type: string;
  severity: "info" | "warning" | "critical";
  title: string;
  message: string;
  current_value: number;
  threshold_value: number;
  unit: string;
  action_required: boolean;
  action_label: string;
}

export interface ModelUsageStat {
  model: string;
  tokens: number;
  prompt_tokens: number;
  completion_tokens: number;
  queries: number;
  estimated_cost_usd: number;
  percentage_of_total: number;
}

export interface UsageLedgerItem {
  id: string;
  created_at: string;
  event_type: string;
  model: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  estimated_cost_usd: number;
}

export interface UsageAnalyticsResponse {
  organization_id: string;
  plan_tier: string;
  token_allowance: number;
  tokens_used: number;
  prompt_tokens: number;
  completion_tokens: number;
  percentage_used: number;
  queries_count: number;
  documents_count: number;
  documents_limit: number;
  quota_status: string;
  estimated_cost_usd: number;
  cost_per_query_usd: number;
  daily_burn_rate: number;
  projected_days_remaining: number;
  models_breakdown: ModelUsageStat[];
  recent_activity: UsageLedgerItem[];
}

export interface MembershipItem {
  id: string;
  user_id: string;
  organization_id: string;
  role: string;
  status: string;
  user_email: string | null;
  user_full_name: string | null;
  invitation_token: string | null;
  created_at: string;
}

export interface ApiKeyItem {
  id: string;
  organization_id: string;
  name: string;
  prefix: string;
  scopes: string;
  is_revoked: boolean;
  expires_at: string | null;
  last_used_at: string | null;
  created_at: string;
  raw_key?: string;
}


export interface DeadLetterJobItem {
  id: string;
  organization_id: string;
  task_name: string;
  task_id?: string;
  resource_type: string;
  resource_id?: string;
  payload?: Record<string, unknown>;
  error_message: string;
  stack_trace?: string;
  retry_count: number;
  status: "failed" | "retrying" | "resolved" | "purged";
  created_at: string;
  updated_at: string;
}

export interface DeadLetterJobListResponse {
  items: DeadLetterJobItem[];
  total: number;
  page: number;
  pages: number;
}

export interface DeadLetterJobActionResponse {
  status: string;
  message: string;
  job_id: string;
}

class ApiClient {
  public getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("bytherix_token");
  }

  public getBaseUrl(): string {
    return API_BASE_URL.replace(/\/api\/v1\/?$/, "");
  }

  public getApiBaseUrl(): string {
    return API_BASE_URL;
  }

  private _getStoredToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("bytherix_token");
  }

  private async request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      ...(options.headers as Record<string, string>),
    };

    if (token && !headers["Authorization"]) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    if (!(options.body instanceof FormData) && !headers["Content-Type"]) {
      headers["Content-Type"] = "application/json";
    }

    const res = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    });

    if (!res.ok) {
      let errorMsg = `Request failed (${res.status})`;
      try {
        const errorData = await res.json();
        errorMsg = errorData.error?.message || errorData.detail || errorMsg;
      } catch {
        // use default error message
      }
      throw new Error(errorMsg);
    }

    return res.json() as Promise<T>;
  }

  // Auth endpoints
  async signup(data: { email: string; password: string; full_name: string; organization_name: string }): Promise<AuthResponse> {
    return this.request<AuthResponse>("/auth/signup", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async login(data: { email: string; password: string; organization_id?: string }): Promise<AuthResponse> {
    return this.request<AuthResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  // Document endpoints
  async listDocuments(): Promise<DocumentItem[]> {
    return this.request<DocumentItem[]>("/documents");
  }

  async seedDemoKnowledge(): Promise<DocumentItem> {
    return this.request<DocumentItem>("/documents/seed-demo", {
      method: "POST",
    });
  }

  async uploadDocument(file: File, title?: string): Promise<DocumentItem> {
    const formData = new FormData();
    formData.append("file", file);
    if (title) formData.append("title", title);

    return this.request<DocumentItem>("/documents", {
      method: "POST",
      body: formData,
    });
  }

  async deleteDocument(documentId: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/documents/${documentId}`, {
      method: "DELETE",
    });
  }

  async getDocumentDownloadUrl(documentId: string): Promise<DocumentDownloadUrlResponse> {
    return this.request<DocumentDownloadUrlResponse>(`/documents/${documentId}/download-url`);
  }

  // Chat / RAG endpoints
  async chatQuery(question: string, topK: number = 3, sessionId?: string, documentIds?: string[]): Promise<ChatResponse> {
    return this.request<ChatResponse>("/chat", {
      method: "POST",
      body: JSON.stringify({
        question,
        top_k: topK,
        session_id: sessionId,
        document_ids: documentIds && documentIds.length > 0 ? documentIds : undefined,
      }),
    });
  }

  async listChatSessions(): Promise<SessionSummary[]> {
    return this.request<SessionSummary[]>("/chat/sessions");
  }

  async getChatSession(sessionId: string): Promise<SessionDetail> {
    return this.request<SessionDetail>(`/chat/sessions/${sessionId}`);
  }

  async deleteChatSession(sessionId: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/chat/sessions/${sessionId}`, {
      method: "DELETE",
    });
  }

  async chatQueryStream(
    question: string,
    topK: number = 3,
    callbacks: {
      onToken: (token: string) => void;
      onCitations: (citations: SourceCitation[]) => void;
      onDone: (metrics: { prompt_tokens: number; completion_tokens: number; total_tokens: number; model: string; session_id?: string }) => void;
      onSession?: (meta: { session_id: string; title: string }) => void;
      onDlpShield?: (dlp: { is_masked: boolean; categories?: string[]; entity_count?: number; summary: string }) => void;
      onEvaluation?: (evalData: RAGEvalData) => void;
      onError?: (error: string) => void;
    },
    sessionId?: string,
    documentIds?: string[]
  ): Promise<void> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
    };
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: "POST",
      headers,
      body: JSON.stringify({
        question,
        top_k: topK,
        session_id: sessionId,
        document_ids: documentIds && documentIds.length > 0 ? documentIds : undefined,
      }),
    });

    if (!res.ok) {
      let errorMsg = `Streaming request failed (${res.status})`;
      try {
        const errorData = await res.json();
        errorMsg = errorData.error?.message || errorData.detail || errorMsg;
      } catch {}
      throw new Error(errorMsg);
    }

    if (!res.body) {
      throw new Error("No response body received from server");
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    try {
      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const parts = buffer.split("\n\n");
        buffer = parts.pop() || "";

        for (const part of parts) {
          const trimmed = part.trim();
          if (!trimmed.startsWith("data: ")) continue;
          const jsonStr = trimmed.slice(6).trim();
          try {
            const parsed = JSON.parse(jsonStr);
            if (parsed.type === "token") {
              callbacks.onToken(parsed.token);
            } else if (parsed.type === "citations") {
              callbacks.onCitations(parsed.data);
            } else if (parsed.type === "session") {
              if (callbacks.onSession) callbacks.onSession(parsed);
            } else if (parsed.type === "dlp_shield") {
              if (callbacks.onDlpShield) callbacks.onDlpShield(parsed);
            } else if (parsed.type === "evaluation") {
              if (callbacks.onEvaluation) callbacks.onEvaluation(parsed.data);
            } else if (parsed.type === "done") {
              callbacks.onDone(parsed);
            } else if (parsed.type === "error") {
              if (callbacks.onError) callbacks.onError(parsed.error);
            }
          } catch (e) {
            console.error("SSE parse error", e, jsonStr);
          }
        }
      }
    } finally {
      reader.releaseLock();
    }
  }

  // Governed Agent Workflows (Section 8.4 & 11)
  async listWorkflows(): Promise<WorkflowDefinition[]> {
    return this.request<WorkflowDefinition[]>("/agents/workflows");
  }

  async startAgentExecution(workflow_name: string, input_prompt: string): Promise<AgentExecutionDetail> {
    return this.request<AgentExecutionDetail>("/agents/executions", {
      method: "POST",
      body: JSON.stringify({ workflow_name, input_prompt }),
    });
  }

  async listAgentExecutions(): Promise<AgentExecutionSummary[]> {
    return this.request<AgentExecutionSummary[]>("/agents/executions");
  }

  async getAgentExecution(executionId: string): Promise<AgentExecutionDetail> {
    return this.request<AgentExecutionDetail>(`/agents/executions/${executionId}`);
  }

  async approveAgentAction(executionId: string, approve: boolean, reason?: string): Promise<AgentExecutionDetail> {
    return this.request<AgentExecutionDetail>(`/agents/executions/${executionId}/approval`, {
      method: "POST",
      body: JSON.stringify({ approve, reason }),
    });
  }

  // API Key endpoints
  async listApiKeys(): Promise<ApiKeyItem[]> {
    return this.request<ApiKeyItem[]>("/api-keys");
  }

  async createApiKey(name: string, scopes: string): Promise<ApiKeyItem> {
    return this.request<ApiKeyItem>("/api-keys", {
      method: "POST",
      body: JSON.stringify({ name, scopes }),
    });
  }

  async revokeApiKey(keyId: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/api-keys/${keyId}`, {
      method: "DELETE",
    });
  }

  // Usage & Quota endpoints (Section 7.4 & 10.2)
  async getUsage(): Promise<UsageSummary> {
    return this.request<UsageSummary>("/usage");
  }

  async getUsageAlerts(): Promise<QuotaAlertItem[]> {
    return this.request<QuotaAlertItem[]>("/usage/alerts");
  }

  async getUsageAnalytics(): Promise<UsageAnalyticsResponse> {
    return this.request<UsageAnalyticsResponse>("/usage/analytics");
  }

  // Member & Organization endpoints (Section 7.1 & 10.2)
  async listMembers(orgId: string): Promise<MembershipItem[]> {
    return this.request<MembershipItem[]>(`/organizations/${orgId}/members`);
  }

  async inviteMember(orgId: string, email: string, role: string): Promise<MembershipItem> {
    return this.request<MembershipItem>(`/organizations/${orgId}/members/invite`, {
      method: "POST",
      body: JSON.stringify({ email, role }),
    });
  }

  async removeMember(orgId: string, membershipId: string): Promise<{ success: boolean }> {
    return this.request<{ success: boolean }>(`/organizations/${orgId}/members/${membershipId}`, {
      method: "DELETE",
    });
  }

  async updateMemberRole(orgId: string, membershipId: string, role: string): Promise<MembershipItem> {
    return this.request<MembershipItem>(`/organizations/${orgId}/members/${membershipId}`, {
      method: "PATCH",
      body: JSON.stringify({ role }),
    });
  }

  async acceptInvite(token: string, password: string, fullName: string): Promise<{ message: string; email: string; organization_id: string }> {
    return this.request<{ message: string; email: string; organization_id: string }>("/organizations/accept-invite", {
      method: "POST",
      body: JSON.stringify({ token, password, full_name: fullName }),
    });
  }

  // MLOps Model Registry & Deployment endpoints (Section 9 & 16.1 #4)
  async listModels(): Promise<RegisteredModelSummary[]> {
    return this.request<RegisteredModelSummary[]>("/models");
  }

  async getModel(modelId: string): Promise<RegisteredModelDetail> {
    return this.request<RegisteredModelDetail>(`/models/${modelId}`);
  }

  async registerModel(name: string, description?: string, task_type: string = "text-generation"): Promise<RegisteredModelDetail> {
    return this.request<RegisteredModelDetail>("/models", {
      method: "POST",
      body: JSON.stringify({ name, description, task_type }),
    });
  }

  async createModelVersion(modelId: string, version: string, parameters?: string, accuracy_score?: number, latency_p95_ms?: number): Promise<ModelVersionDetail> {
    return this.request<ModelVersionDetail>(`/models/${modelId}/versions`, {
      method: "POST",
      body: JSON.stringify({ version, parameters, accuracy_score, latency_p95_ms }),
    });
  }

  async promoteModelVersion(versionId: string, target_stage: string, reason?: string): Promise<ModelVersionDetail> {
    return this.request<ModelVersionDetail>(`/models/versions/${versionId}/promote`, {
      method: "POST",
      body: JSON.stringify({ target_stage, reason }),
    });
  }

  async rollbackModel(modelId: string, targetVersionId: string): Promise<ModelVersionDetail> {
    return this.request<ModelVersionDetail>(`/models/${modelId}/rollback/${targetVersionId}`, {
      method: "POST",
    });
  }

  async predictModel(modelName: string, prompt: string, version?: string): Promise<PredictionResult> {
    return this.request<PredictionResult>(`/models/${modelName}/predict`, {
      method: "POST",
      body: JSON.stringify({ prompt, version }),
    });
  }

  async getModelMonitoring(modelId: string): Promise<ModelMonitoringStatus> {
    return this.request<ModelMonitoringStatus>(`/models/${modelId}/monitoring`);
  }

  // Audit & Compliance Trail (Section 10 & 13)
  async listAuditLogs(params?: {
    action?: string;
    severity?: string;
    resource_type?: string;
    startDate?: string;
    endDate?: string;
    limit?: number;
    offset?: number;
  }): Promise<AuditLogListResponse> {
    const query = new URLSearchParams();
    if (params?.action) query.set("action", params.action);
    if (params?.severity) query.set("severity", params.severity);
    if (params?.resource_type) query.set("resource_type", params.resource_type);
    if (params?.startDate) query.set("start_date", params.startDate);
    if (params?.endDate) query.set("end_date", params.endDate);
    if (params?.limit) query.set("limit", String(params.limit));
    if (params?.offset) query.set("offset", String(params.offset));
    const qs = query.toString();
    return this.request<AuditLogListResponse>(`/audit-logs${qs ? `?${qs}` : ""}`);
  }

  async getAuditStats(): Promise<AuditStats> {
    return this.request<AuditStats>("/audit-logs/stats");
  }

  async exportAuditLogs(params?: {
    format?: "csv" | "json";
    startDate?: string;
    endDate?: string;
    severity?: string;
    action?: string;
  }): Promise<{ blob: Blob; filename: string; checksum: string; recordCount: string }> {
    const token = this.getToken();
    const headers: Record<string, string> = {};
    if (token) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    const query = new URLSearchParams();
    if (params?.format) query.set("format", params.format);
    if (params?.startDate) query.set("start_date", params.startDate);
    if (params?.endDate) query.set("end_date", params.endDate);
    if (params?.severity) query.set("severity", params.severity);
    if (params?.action) query.set("action", params.action);

    const qs = query.toString();
    const res = await fetch(`${API_BASE_URL}/audit-logs/export${qs ? `?${qs}` : ""}`, {
      headers,
    });
    if (!res.ok) {
      throw new Error(`Failed to export audit logs: ${res.statusText}`);
    }

    const disposition = res.headers.get("Content-Disposition") || "";
    const filenameMatch = disposition.match(/filename="?([^";]+)"?/);
    const filename = filenameMatch ? filenameMatch[1] : `bytherix_audit_trail.${params?.format || "csv"}`;
    const checksum = res.headers.get("X-Audit-Checksum-SHA256") || "";
    const recordCount = res.headers.get("X-Audit-Record-Count") || "0";
    const blob = await res.blob();

    return { blob, filename, checksum, recordCount };
  }

  async exportAuditLogsCsv(): Promise<Blob> {
    const res = await this.exportAuditLogs({ format: "csv" });
    return res.blob;
  }

  // Dead-Letter Queue (DLQ) & Poison-Pill Resilience (Section 11.3 & 14)
  async listDeadLetterJobs(params?: {
    status?: string;
    resource_type?: string;
    limit?: number;
    offset?: number;
  }): Promise<DeadLetterJobListResponse> {
    const query = new URLSearchParams();
    if (params?.status) query.set("status", params.status);
    if (params?.resource_type) query.set("resource_type", params.resource_type);
    if (params?.limit !== undefined) query.set("limit", String(params.limit));
    if (params?.offset !== undefined) query.set("offset", String(params.offset));
    const qs = query.toString();
    return this.request<DeadLetterJobListResponse>(`/jobs/dlq${qs ? `?${qs}` : ""}`);
  }

  async retryDeadLetterJob(jobId: string): Promise<DeadLetterJobActionResponse> {
    return this.request<DeadLetterJobActionResponse>(`/jobs/dlq/${jobId}/retry`, {
      method: "POST",
    });
  }

  async purgeDeadLetterJob(jobId: string): Promise<DeadLetterJobActionResponse> {
    return this.request<DeadLetterJobActionResponse>(`/jobs/dlq/${jobId}`, {
      method: "DELETE",
    });
  }


  // Observability & Prometheus Telemetry (Section 13 & 14.3)
  async getObservabilityTelemetry(): Promise<ObservabilityTelemetryResponse> {
    return this.request<ObservabilityTelemetryResponse>("/observability/telemetry");
  }

  // Document Chunk Inspection (Sections 8 & 9)
  async getDocumentChunks(documentId: string): Promise<DocumentChunksResponse> {
    return this.request<DocumentChunksResponse>(`/documents/${documentId}/chunks`);
  }

  // Automated Executive Briefing & Instant Prompt Chips (Upgrade Feature)
  async getDocumentInsights(documentId: string): Promise<DocumentInsightResponse> {
    return this.request<DocumentInsightResponse>(`/documents/${documentId}/insights`);
  }

  // Multi-Document Strategic Intelligence Synthesis Export (PDF / Markdown)
  async exportSynthesisDossier(req: SynthesisExportRequest): Promise<Blob> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };
    const response = await fetch(`${this.getApiBaseUrl()}/documents/synthesis/export`, {
      method: "POST",
      headers,
      body: JSON.stringify(req),
    });
    if (!response.ok) {
      let errMsg = "Failed to export synthesis dossier";
      try {
        const errData = await response.json();
        errMsg = errData?.error?.message || errData?.detail || errMsg;
      } catch {}
      throw new Error(errMsg);
    }
    return await response.blob();
  }

  async emailSynthesisDossier(req: SynthesisEmailRequest): Promise<SynthesisEmailResponse> {
    return this.request<SynthesisEmailResponse>("/documents/synthesis/email", {
      method: "POST",
      body: JSON.stringify(req),
    });
  }

  // Automated RAG Triad Evaluation Benchmark Suite
  async benchmarkDocument(documentId: string): Promise<DocumentBenchmarkResponse> {
    return this.request<DocumentBenchmarkResponse>(`/documents/${documentId}/benchmark`, {
      method: "POST",
    });
  }

  // Bulk Workspace Knowledge Base Audit & SOC-2 Compliance Export
  async runBulkAudit(): Promise<BulkAuditResponse> {
    return this.request<BulkAuditResponse>("/documents/bulk-audit", {
      method: "POST",
    });
  }

  // Scheduled RAG Drift & Regression Alerts
  async pinRagDriftBaseline(documentId: string, driftThreshold = 0.05): Promise<RAGDriftBaselineOut> {
    return this.request<RAGDriftBaselineOut>(`/documents/${documentId}/drift-baseline`, {
      method: "POST",
      body: JSON.stringify({ drift_threshold: driftThreshold }),
    });
  }

  async listRagDriftBaselines(): Promise<RAGDriftBaselineOut[]> {
    return this.request<RAGDriftBaselineOut[]>("/documents/drift/baselines");
  }

  async runRagDriftCheck(documentId?: string): Promise<RAGDriftCheckResponse> {
    return this.request<RAGDriftCheckResponse>("/documents/drift/check", {
      method: "POST",
      body: JSON.stringify(documentId ? { document_id: documentId } : {}),
    });
  }

  async reindexDocument(documentId: string): Promise<DocumentItem> {
    return this.request<DocumentItem>(`/documents/${documentId}/reindex`, {
      method: "POST",
    });
  }

  async exportBulkAuditPdf(): Promise<Blob> {
    const token = this.getToken();
    const headers: Record<string, string> = {
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };
    const response = await fetch(`${this.getApiBaseUrl()}/documents/bulk-audit/export`, {
      method: "POST",
      headers,
    });
    if (!response.ok) {
      let errMsg = "Failed to export bulk compliance audit PDF";
      try {
        const errData = await response.json();
        errMsg = errData?.error?.message || errData?.detail || errMsg;
      } catch {}
      throw new Error(errMsg);
    }
    return await response.blob();
  }

  // Real-time SSE Notification Stream
  getNotificationStreamUrl(): string {
    const token = this.getToken();
    return `${API_BASE_URL}/notifications/stream?token=${encodeURIComponent(token || "")}`;
  }

  // DLP Security Shield (Sections 12 & 15)
  async getDlpRules(): Promise<DLPRulesResponse> {
    return this.request<DLPRulesResponse>("/security/dlp/rules");
  }

  async getDlpStats(): Promise<DLPStatsResponse> {
    return this.request<DLPStatsResponse>("/security/dlp/stats");
  }

  async scanDlp(text: string): Promise<DLPResultResponse> {
    return this.request<DLPResultResponse>("/security/dlp/scan", {
      method: "POST",
      body: JSON.stringify({ text }),
    });
  }

  async testCustomRegexDlp(req: CustomRegexTestRequest): Promise<CustomRegexTestResponse> {
    return this.request<CustomRegexTestResponse>("/security/dlp/test-regex", {
      method: "POST",
      body: JSON.stringify(req),
    });
  }

  async getWorkspacePolicy(): Promise<WorkspacePolicyResponse> {
    return this.request<WorkspacePolicyResponse>("/security/policy");
  }

  async updateWorkspacePolicy(req: WorkspacePolicyUpdateRequest): Promise<WorkspacePolicyResponse> {
    return this.request<WorkspacePolicyResponse>("/security/policy", {
      method: "PUT",
      body: JSON.stringify(req),
    });
  }

  async resetWorkspacePolicy(): Promise<WorkspacePolicyResponse> {
    return this.request<WorkspacePolicyResponse>("/security/policy/reset", {
      method: "POST",
    });
  }

  // Subscription & Billing endpoints (Section 7.3)
  async getBillingPlans(): Promise<BillingPlansResponse> {
    return this.request<BillingPlansResponse>("/billing/plans");
  }

  async getSubscriptionStatus(): Promise<SubscriptionStatusResponse> {
    return this.request<SubscriptionStatusResponse>("/billing/status");
  }

  async createCheckoutSession(
    planTier: string,
    successUrl?: string,
    cancelUrl?: string
  ): Promise<CheckoutSessionResponse> {
    return this.request<CheckoutSessionResponse>("/billing/checkout", {
      method: "POST",
      body: JSON.stringify({
        plan_tier: planTier,
        success_url: successUrl,
        cancel_url: cancelUrl,
      }),
    });
  }

  async upgradePlan(planTier: string, paymentMethodId?: string): Promise<UpgradePlanResponse> {
    return this.request<UpgradePlanResponse>("/billing/upgrade", {
      method: "POST",
      body: JSON.stringify({ plan_tier: planTier, payment_method_id: paymentMethodId }),
    });
  }

  async getInvoices(): Promise<InvoicesListResponse> {
    return this.request<InvoicesListResponse>("/billing/invoices");
  }

  getInvoicePdfUrl(invoiceId: string): string {
    return `${this.getApiBaseUrl()}/billing/invoices/${invoiceId}/download`;
  }

  // Webhooks & Event Subscriptions
  async getWebhooks(): Promise<WebhookItem[]> {
    return this.request<WebhookItem[]>("/webhooks");
  }

  async createWebhook(data: { url: string; events?: string[]; description?: string }): Promise<WebhookCreatedResponse> {
    return this.request<WebhookCreatedResponse>("/webhooks", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  async getWebhook(id: string): Promise<WebhookItem> {
    return this.request<WebhookItem>(`/webhooks/${id}`);
  }

  async updateWebhook(id: string, data: { url?: string; events?: string[]; description?: string; is_active?: boolean }): Promise<WebhookItem> {
    return this.request<WebhookItem>(`/webhooks/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  }

  async deleteWebhook(id: string): Promise<void> {
    await this.request<void>(`/webhooks/${id}`, {
      method: "DELETE",
    });
  }

  async testWebhook(id: string, eventType: string = "ping"): Promise<WebhookTestResponse> {
    return this.request<WebhookTestResponse>(`/webhooks/${id}/test`, {
      method: "POST",
      body: JSON.stringify({ event_type: eventType }),
    });
  }

  async getWebhookDeliveries(id: string): Promise<WebhookDeliveryItem[]> {
    return this.request<WebhookDeliveryItem[]>(`/webhooks/${id}/deliveries`);
  }
}

export interface DocumentChunkItem {
  id: string;
  document_id: string;
  chunk_index: number;
  page_number: number;
  content: string;
  token_count: number;
  metadata_json: string | null;
  has_embedding: boolean;
  created_at: string;
}

export interface DocumentChunksResponse {
  document_id: string;
  document_title: string;
  filename: string;
  total_chunks: number;
  chunks: DocumentChunkItem[];
}

export interface DocumentInsightResponse {
  document_id: string;
  title: string;
  filename: string;
  total_pages: number;
  total_chunks: number;
  executive_summary: string[];
  suggested_questions: string[];
  key_topics: string[];
  reading_time_minutes: number;
  sentiment: string;
  status: string;
}

export interface ObservabilityTelemetryResponse {
  uptime_seconds: number;
  active_requests: number;
  total_requests: number;
  requests_per_minute: number;
  avg_latency_ms: number;
  p50_latency_ms: number;
  p95_latency_ms: number;
  p99_latency_ms: number;
  latency_budget_ms?: number;
  sla_target_ms?: number;
  sla_compliance_percentage?: number;
  is_latency_budget_breached?: boolean;
  latency_budget_status?: "healthy" | "warning" | "breached";
  error_rate_percentage: number;
  status_breakdown: {
    "2xx": number;
    "4xx": number;
    "5xx": number;
    other: number;
  };
  top_endpoints: Array<{
    endpoint: string;
    requests: number;
  }>;
  circuit_breaker?: {
    name?: string;
    state: "CLOSED" | "OPEN" | "HALF_OPEN" | string;
    failure_count: number;
    success_count?: number;
    total_trips?: number;
  };
}

export const api = new ApiClient();


export interface DLPEntityItem {
  category: string;
  masked_placeholder: string;
  redacted_preview: string;
  start_pos: number;
  end_pos: number;
}

export interface DLPResultResponse {
  original_length: number;
  masked_text: string;
  is_masked: boolean;
  entities_detected: DLPEntityItem[];
  categories: string[];
  summary: string;
}

export interface DLPRuleItem {
  id: string;
  name: string;
  description: string;
  severity: "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";
  action: string;
}

export interface DLPRulesResponse {
  shield_active: boolean;
  engine_version: string;
  rules_count: number;
  rules: DLPRuleItem[];
}

export interface DLPStatsResponse {
  total_redaction_events: number;
  shield_status: string;
  active_detectors_count: number;
  recent_categories: Array<{
    category: string;
    name: string;
    severity: string;
  }>;
}


export interface ClaimAnalysisItem {
  claim_text: string;
  is_grounded: boolean;
  confidence_score: number;
  best_matching_source?: string;
}

export interface RAGEvalData {
  faithfulness_score: number;
  context_relevance_score: number;
  answer_relevance_score: number;
  hallucination_risk: "MINIMAL" | "LOW" | "MODERATE" | "HIGH";
  supported_claims: number;
  total_claims: number;
  claims_breakdown: ClaimAnalysisItem[];
  summary_verdict: string;
  compliance_badge: string;
}


export interface PlanDetail {
  id: string;
  name: string;
  price_usd_monthly: number;
  token_allowance: number;
  documents_limit: number;
  rate_limit_per_min: number;
  features: string[];
  is_current: boolean;
}

export interface BillingPlansResponse {
  organization_id: string;
  current_plan: string;
  token_allowance: number;
  tokens_used: number;
  plans: PlanDetail[];
}

export interface UpgradePlanResponse {
  success: boolean;
  message: string;
  organization_id: string;
  previous_plan: string;
  current_plan: string;
  token_allowance: number;
  documents_limit: number;
}

export interface CheckoutSessionResponse {
  checkout_session_id: string;
  checkout_url: string;
  plan_tier: string;
  amount_usd: number;
  currency: string;
  provider: string;
  status: string;
}

export interface SubscriptionStatusResponse {
  organization_id: string;
  plan_tier: string;
  subscription_status: string;
  is_grace_period: boolean;
  grace_period_days_remaining: number;
  token_allowance: number;
  tokens_used: number;
  last_payment_date: string | null;
  next_billing_date: string | null;
}

export interface InvoiceItem {
  id: string;
  invoice_number: string;
  billing_period: string;
  plan_tier: string;
  tokens_consumed: number;
  token_allowance: number;
  amount_usd: number;
  currency: string;
  status: string;
  payment_method: string;
  created_at: string;
  paid_at: string | null;
  pdf_download_url: string;
}

export interface InvoicesListResponse {
  organization_id: string;
  invoices: InvoiceItem[];
}

export interface WebhookItem {
  id: string;
  organization_id: string;
  url: string;
  description: string | null;
  events: string[];
  is_active: boolean;
  created_at: string;
  updated_at: string;
  secret_prefix: string;
}

export interface WebhookCreatedResponse extends WebhookItem {
  secret: string;
}

export interface WebhookDeliveryItem {
  id: string;
  subscription_id: string;
  event_type: string;
  payload: Record<string, unknown>;
  status_code: number | null;
  status: string;
  attempts: number;
  response_body: string | null;
  created_at: string;
}

export interface WebhookTestResponse {
  status: string;
  status_code: number | null;
  delivery_id: string;
  signature_preview: string;
  message: string;
  event_type?: string;
  formatted_card?: Record<string, unknown> | null;
}
