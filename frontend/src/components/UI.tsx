import type { ReactNode } from 'react'
import { AlertTriangle, LoaderCircle, RefreshCw } from 'lucide-react'

export function PageHeader({ title, subtitle, action }: { title: string; subtitle: string; action?: ReactNode }) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
      </div>
      {action}
    </div>
  )
}

export function MetricCard({ label, value, description, icon }: { label: string; value: string | number; description: string; icon: ReactNode }) {
  return (
    <article className="metric-card">
      <div className="metric-icon">{icon}</div>
      <div>
        <span className="metric-label">{label}</span>
        <strong className="metric-value">{value}</strong>
        <p>{description}</p>
      </div>
    </article>
  )
}

export function LoadingState({ label = 'Loading data' }: { label?: string }) {
  return (
    <div className="loading-state" role="status">
      <LoaderCircle className="spin" size={20} />
      <span>{label}</span>
    </div>
  )
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="error-state" role="alert">
      <AlertTriangle size={22} />
      <div>
        <strong>Data unavailable</strong>
        <p>{message}</p>
      </div>
      {onRetry && (
        <button className="secondary-button" onClick={onRetry}>
          <RefreshCw size={15} /> Retry
        </button>
      )}
    </div>
  )
}

export function EmptyState({ title, message }: { title: string; message: string }) {
  return (
    <div className="empty-state">
      <strong>{title}</strong>
      <p>{message}</p>
    </div>
  )
}

export function StatusBadge({ value, tone }: { value: string; tone?: 'blue' | 'amber' | 'green' | 'neutral' }) {
  return <span className={`status-badge ${tone || 'neutral'}`}>{value.replaceAll('_', ' ')}</span>
}
