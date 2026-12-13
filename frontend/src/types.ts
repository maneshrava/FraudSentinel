export interface Health {
  api_status: string
  model_loading_status: string
  model_available: boolean
  database_available: boolean
  api_version: string
}

export interface ModelInfo {
  model_name: string
  model_version: string
  model_family: string
  calibration_method: string
  feature_count: number
  threshold_configuration_status: string
  artifact_available: boolean
}

export interface DemoSession {
  id: string
  status: 'RUNNING' | 'PAUSED' | 'STOPPED'
  transactions_per_minute: number
  batch_size: number
  generated_count: number
  successful_count: number
  failed_count: number
  average_inference_duration_ms: number | null
  p95_inference_duration_ms: number | null
  last_error: string | null
  started_at: string | null
  paused_at: string | null
  stopped_at: string | null
}

export interface AnalyticsSummary {
  total_transactions: number
  total_predictions: number
  average_fraud_probability: number
  prediction_counts_by_status: Record<string, number>
  model_version_distribution: Record<string, number>
  pending_review_alerts: number
}

export interface TransactionRow {
  id: string
  transaction_reference: string
  created_at: string
  transaction_time: number | null
  amount: number | null
  source: string
  status: string
}

export interface PaginatedTransactions {
  page: number
  page_size: number
  total: number
  items: TransactionRow[]
}

export interface PredictionRow {
  id: string
  transaction_id: string
  model_version: string
  fraud_probability: number
  risk_percentage: number
  decision_status: string
  threshold_status: string
  created_at: string
  demo_session_id?: string | null
  inference_duration_ms?: number | null
}

export interface PaginatedPredictions {
  page: number
  page_size: number
  total: number
  items: PredictionRow[]
}

export interface AlertRow {
  id: string
  transaction_id: string
  prediction_id: string
  alert_status: string
  review_status: string
  created_at: string
  reviewed_at: string | null
  reviewer_reference: string | null
  review_notes: string | null
}

export interface PaginatedAlerts {
  page: number
  page_size: number
  total: number
  items: AlertRow[]
}
