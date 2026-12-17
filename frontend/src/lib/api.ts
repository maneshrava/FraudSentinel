import type {
  AlertRow,
  AnalyticsSummary,
  Health,
  ModelInfo,
  PaginatedAlerts,
  PaginatedPredictions,
  PaginatedTransactions,
  PredictionRow,
  TransactionRow,
  DemoSession,
} from '../types'

const configuredBaseUrl = import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? 'http://127.0.0.1:8000' : '')
const baseUrl = configuredBaseUrl.replace(/\/$/, '')

export class ApiError extends Error {
  status?: number

  constructor(message: string, status?: number) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  if (!baseUrl) {
    throw new ApiError('The backend API URL is not configured for this deployment.')
  }
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), 12_000)

  try {
    const response = await fetch(`${baseUrl}${path}`, {
      ...init,
      headers: {
        'Content-Type': 'application/json',
        ...(sessionStorage.getItem('fraud_access_token') ? { Authorization: `Bearer ${sessionStorage.getItem('fraud_access_token')}` } : {}),
        ...init?.headers,
      },
      signal: controller.signal,
    })
    if (!response.ok) {
      if (response.status === 401 && path !== '/api/v1/auth/login' && path !== '/api/v1/auth/me') {
        sessionStorage.removeItem('fraud_access_token')
        window.dispatchEvent(new Event('fraud-auth-expired'))
      }
      let message = `Request failed (${response.status})`
      try {
        const body = await response.json() as { detail?: string; error?: { message?: string } }
        message = body.error?.message || (typeof body.detail === 'string' ? body.detail : message)
      } catch {
        // Preserve the generic status message.
      }
      throw new ApiError(message, response.status)
    }
    return await response.json() as T
  } catch (error) {
    if (error instanceof ApiError) throw error
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new ApiError('The request timed out.')
    }
    throw new ApiError('Unable to reach the backend.')
  } finally {
    window.clearTimeout(timeout)
  }
}

export const api = {
  authMe: () => request<{ authenticated: boolean; auth_required: boolean; user?: { id: string; email: string; role: string } }>('/api/v1/auth/me'),
  login: (email: string, password: string) => request<{ access_token: string; token_type: string; expires_in: number; user: { id: string; email: string; role: string } }>('/api/v1/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) }),
  health: () => request<Health>('/api/v1/health'),
  model: () => request<ModelInfo>('/api/v1/model'),
  analytics: () => request<AnalyticsSummary>('/api/v1/analytics/summary'),
  transactions: (page = 1, pageSize = 10, source?: string, demoSessionId?: string) =>
    request<PaginatedTransactions>(`/api/v1/transactions?page=${page}&page_size=${pageSize}${source ? `&source=${encodeURIComponent(source)}` : ''}${demoSessionId ? `&demo_session_id=${encodeURIComponent(demoSessionId)}` : ''}`),
  transaction: (id: string) => request<TransactionRow & { predictions: PredictionRow[] }>(`/api/v1/transactions/${id}`),
  predictions: (page = 1, pageSize = 10, modelVersion?: string, decisionStatus?: string, demoSessionId?: string) =>
    request<PaginatedPredictions>(`/api/v1/predictions?page=${page}&page_size=${pageSize}${modelVersion ? `&model_version=${encodeURIComponent(modelVersion)}` : ''}${decisionStatus ? `&decision_status=${encodeURIComponent(decisionStatus)}` : ''}${demoSessionId ? `&demo_session_id=${encodeURIComponent(demoSessionId)}` : ''}`),
  prediction: (id: string) => request<PredictionRow & { transaction: { id: string; transaction_reference: string; created_at: string; source: string; feature_payload?: Record<string, number> } }>(`/api/v1/predictions/${id}`),
  alerts: (page = 1, pageSize = 10) =>
    request<PaginatedAlerts>(`/api/v1/alerts?page=${page}&page_size=${pageSize}`),
  reviewAlert: (id: string, reviewStatus: string, reviewNotes?: string) =>
    request<AlertRow>(
      `/api/v1/alerts/${id}/review?review_status=${encodeURIComponent(reviewStatus)}${reviewNotes ? `&review_notes=${encodeURIComponent(reviewNotes)}` : ''}`,
      { method: 'PATCH' },
    ),
  startDemo: (transactionsPerMinute: number, batchSize: number) =>
    request<DemoSession>('/api/v1/demo/sessions/start', {
      method: 'POST',
      body: JSON.stringify({
        transactions_per_minute: transactionsPerMinute,
        batch_size: batchSize,
      }),
    }),
  pauseDemo: (id: string) =>
    request<DemoSession>(`/api/v1/demo/sessions/${id}/pause`, { method: 'POST', body: '{}' }),
  resumeDemo: (id: string) =>
    request<DemoSession>(`/api/v1/demo/sessions/${id}/resume`, { method: 'POST', body: '{}' }),
  stopDemo: (id: string) =>
    request<DemoSession>(`/api/v1/demo/sessions/${id}/stop`, { method: 'POST', body: '{}' }),
  resetDemo: (id: string) =>
    request<DemoSession>(`/api/v1/demo/sessions/${id}/reset`, { method: 'POST', body: '{}' }),
  demoStatus: (id: string) =>
    request<DemoSession>(`/api/v1/demo/sessions/${id}`),
}
