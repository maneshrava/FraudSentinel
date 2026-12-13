import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, Bell, CircleDollarSign, Database, RefreshCw } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../lib/api'
import { formatCurrency, formatDate, formatPercent } from '../lib/format'
import type { AnalyticsSummary, PaginatedAlerts, PaginatedPredictions, PaginatedTransactions } from '../types'
import { EmptyState, ErrorState, LoadingState, MetricCard, PageHeader, StatusBadge } from '../components/UI'

export function OverviewPage() {
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null)
  const [transactions, setTransactions] = useState<PaginatedTransactions | null>(null)
  const [predictions, setPredictions] = useState<PaginatedPredictions | null>(null)
  const [alerts, setAlerts] = useState<PaginatedAlerts | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [refreshedAt, setRefreshedAt] = useState<Date | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const [analyticsResult, transactionResult, predictionResult, alertResult] = await Promise.all([
        api.analytics(),
        api.transactions(1, 6),
        api.predictions(1, 200),
        api.alerts(1, 6),
      ])
      setAnalytics(analyticsResult)
      setTransactions(transactionResult)
      setPredictions(predictionResult)
      setAlerts(alertResult)
      setRefreshedAt(new Date())
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load dashboard data.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true
    const loadInitially = async () => {
      try {
        const [analyticsResult, transactionResult, predictionResult, alertResult] = await Promise.all([
          api.analytics(),
          api.transactions(1, 6),
          api.predictions(1, 200),
          api.alerts(1, 6),
        ])
        if (!active) return
        setAnalytics(analyticsResult)
        setTransactions(transactionResult)
        setPredictions(predictionResult)
        setAlerts(alertResult)
        setRefreshedAt(new Date())
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load dashboard data.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadInitially()
    return () => { active = false }
  }, [])

  const riskDistribution = useMemo(() => {
    const buckets = [
      { label: '0–10%', min: 0, max: 10, count: 0 },
      { label: '10–25%', min: 10, max: 25, count: 0 },
      { label: '25–50%', min: 25, max: 50, count: 0 },
      { label: '50–75%', min: 50, max: 75, count: 0 },
      { label: '75–100%', min: 75, max: 100, count: 0 },
    ]
    predictions?.items.forEach((prediction) => {
      const risk = prediction.risk_percentage
      const bucket = buckets.find((candidate) => risk >= candidate.min && (risk < candidate.max || candidate.max === 100 && risk <= 100))
      if (bucket) bucket.count += 1
    })
    return buckets.map(({ label, count }) => ({ label, count }))
  }, [predictions])

  const statusDistribution = useMemo(() =>
    analytics
      ? Object.entries(analytics.prediction_counts_by_status).map(([status, count]) => ({ label: status.replaceAll('_', ' '), count }))
      : [],
  [analytics])

  if (loading) return <><PageHeader title="Fraud Intelligence Overview" subtitle="Stored transaction and prediction activity" /><LoadingState label="Loading dashboard" /></>
  if (error) return <><PageHeader title="Fraud Intelligence Overview" subtitle="Stored transaction and prediction activity" /><ErrorState message={error} onRetry={() => void load()} /></>

  return (
    <>
      <PageHeader
        title="Fraud Intelligence Overview"
        subtitle="Stored transaction and model-risk activity"
        action={
          <button className="secondary-button" onClick={() => void load()}>
            <RefreshCw size={15} /> Refresh
          </button>
        }
      />
      <div className="refresh-line">
        <span>Last refresh</span>
        <strong>{refreshedAt ? formatDate(refreshedAt.toISOString()) : '—'}</strong>
      </div>

      {analytics && (
        <div className="metric-grid">
          <MetricCard label="Total Transactions" value={analytics.total_transactions} description="Stored transaction records" icon={<Database size={18} />} />
          <MetricCard label="Total Predictions" value={analytics.total_predictions} description="Generated model scores" icon={<Activity size={18} />} />
          <MetricCard label="Average Risk Score" value={formatPercent(analytics.average_fraud_probability * 100)} description="Model-estimated risk" icon={<CircleDollarSign size={18} />} />
          <MetricCard label="Pending Review Alerts" value={analytics.pending_review_alerts} description="Alerts awaiting review" icon={<Bell size={18} />} />
        </div>
      )}

      <div className="dashboard-grid">
        <article className="chart-card">
          <div className="card-heading">
            <div><span>Model risk</span><strong>Risk score distribution</strong></div>
            <StatusBadge value="Stored records" tone="blue" />
          </div>
          {riskDistribution.some((bucket) => bucket.count > 0) ? (
            <div className="chart-height">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={riskDistribution} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#26334a" />
                  <XAxis dataKey="label" stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                  <YAxis allowDecimals={false} stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid #26334a', borderRadius: 10 }} />
                  <Bar dataKey="count" fill="#42a5f5" radius={[5, 5, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : <EmptyState title="No stored risk scores" message="Prediction activity will appear here after records are persisted." />}
        </article>

        <article className="chart-card">
          <div className="card-heading">
            <div><span>Prediction status</span><strong>Stored decision states</strong></div>
            <StatusBadge value="No classification" tone="neutral" />
          </div>
          {statusDistribution.length > 0 ? (
            <div className="chart-height">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={statusDistribution} layout="vertical" margin={{ top: 8, right: 12, left: 8, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#26334a" />
                  <XAxis type="number" allowDecimals={false} stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                  <YAxis type="category" dataKey="label" width={120} stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                  <Tooltip contentStyle={{ background: '#111827', border: '1px solid #26334a', borderRadius: 10 }} />
                  <Bar dataKey="count" fill="#63d3c2" radius={[0, 5, 5, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : <EmptyState title="No prediction statuses" message="The backend has not returned stored prediction records." />}
        </article>
      </div>

      <div className="table-grid">
        <article className="data-card">
          <div className="card-heading">
            <div><span>Recent activity</span><strong>Transactions</strong></div>
            <a className="text-link" href="/transactions">View all</a>
          </div>
          {!transactions?.items.length ? <EmptyState title="No transactions" message="Stored transactions will appear here." /> : (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Reference</th><th>Amount</th><th>Status</th><th>Created</th></tr></thead>
                <tbody>
                  {transactions.items.map((row) => (
                    <tr key={row.id}>
                      <td><strong>{row.transaction_reference}</strong></td>
                      <td>{formatCurrency(row.amount)}</td>
                      <td><StatusBadge value={row.status} tone="blue" /></td>
                      <td>{formatDate(row.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </article>

        <article className="data-card">
          <div className="card-heading">
            <div><span>Review queue</span><strong>Recent alerts</strong></div>
            <a className="text-link" href="/alerts">View all</a>
          </div>
          {!alerts?.items.length ? <EmptyState title="No review alerts" message="Alerts are only shown after an explicit alert action." /> : (
            <div className="alert-list">
              {alerts.items.map((alert) => (
                <div className="alert-list-row" key={alert.id}>
                  <div><strong>{alert.id.slice(0, 8)}</strong><span>{formatDate(alert.created_at)}</span></div>
                  <StatusBadge value={alert.review_status} tone={alert.review_status === 'PENDING_REVIEW' ? 'amber' : 'neutral'} />
                </div>
              ))}
            </div>
          )}
        </article>
      </div>
    </>
  )
}
