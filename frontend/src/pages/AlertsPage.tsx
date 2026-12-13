import { useCallback, useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import { api } from '../lib/api'
import { formatDate } from '../lib/format'
import type { PaginatedAlerts } from '../types'
import { EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../components/UI'

export function AlertsPage() {
  const [page, setPage] = useState(1)
  const [data, setData] = useState<PaginatedAlerts | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [reviewStatus, setReviewStatus] = useState('UNDER_REVIEW')
  const [reviewNotes, setReviewNotes] = useState('')
  const [saving, setSaving] = useState(false)

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setData(await api.alerts(page, 25))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load alerts.')
    } finally {
      setLoading(false)
    }
  }, [page])

  useEffect(() => {
    let active = true
    const loadInitially = async () => {
      try {
        const result = await api.alerts(page, 25)
        if (active) setData(result)
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load alerts.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadInitially()
    return () => { active = false }
  }, [page])

  const submitReview = async () => {
    if (!selected) return
    setSaving(true)
    try {
      await api.reviewAlert(selected, reviewStatus, reviewNotes)
      setSelected(null)
      setReviewNotes('')
      await load()
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to update alert.')
    } finally {
      setSaving(false)
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1

  return (
    <>
      <PageHeader title="Fraud Alerts" subtitle="Explicit review workflow; model risk is not confirmed fraud" action={
        <button className="secondary-button" onClick={() => void load()}><RefreshCw size={15} /> Refresh</button>
      } />
      {loading && <LoadingState label="Loading alerts" />}
      {!loading && error && <ErrorState message={error} onRetry={() => void load()} />}
      {!loading && !error && (
        <article className="data-card full-card">
          {!data?.items.length ? <EmptyState title="No review alerts" message="No alert was explicitly created. The system does not auto-create confirmed-fraud alerts." /> : (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Alert</th><th>Prediction</th><th>Review state</th><th>Created</th><th>Reviewer</th><th /></tr></thead>
                <tbody>
                  {data.items.map((row) => (
                    <tr key={row.id}>
                      <td><strong>{row.id.slice(0, 8)}</strong></td>
                      <td>{row.prediction_id.slice(0, 8)}</td>
                      <td><StatusBadge value={row.review_status} tone={row.review_status === 'PENDING_REVIEW' ? 'amber' : 'neutral'} /></td>
                      <td>{formatDate(row.created_at)}</td>
                      <td>{row.reviewer_reference || '—'}</td>
                      <td>
                        {row.review_status === 'PENDING_REVIEW' || row.review_status === 'UNDER_REVIEW'
                          ? <button className="table-action" onClick={() => setSelected(row.id)}>Review</button>
                          : <StatusBadge value="Closed" tone="green" />}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {data && data.total > 0 && (
            <div className="pagination">
              <span>{data.total} alerts</span>
              <button disabled={page <= 1} onClick={() => setPage((value) => value - 1)}>Previous</button>
              <strong>{page} / {totalPages}</strong>
              <button disabled={page >= totalPages} onClick={() => setPage((value) => value + 1)}>Next</button>
            </div>
          )}
        </article>
      )}
      {selected && (
        <div className="modal-backdrop" onMouseDown={() => setSelected(null)}>
          <div className="detail-modal" onMouseDown={(event) => event.stopPropagation()} role="dialog" aria-modal="true">
            <div className="card-heading"><div><span>Manual review</span><strong>{selected.slice(0, 8)}</strong></div><button className="table-action" onClick={() => setSelected(null)}>Close</button></div>
            <label className="field-label">Review status
              <select value={reviewStatus} onChange={(event) => setReviewStatus(event.target.value)}>
                <option value="UNDER_REVIEW">Under review</option>
                <option value="CONFIRMED_FRAUD">Confirmed fraud</option>
                <option value="FALSE_POSITIVE">False positive</option>
                <option value="CLOSED">Closed</option>
              </select>
            </label>
            <label className="field-label">Review notes
              <textarea value={reviewNotes} onChange={(event) => setReviewNotes(event.target.value)} rows={4} placeholder="Optional review notes" />
            </label>
            <div className="modal-actions"><button className="secondary-button" onClick={() => setSelected(null)}>Cancel</button><button className="primary-button" disabled={saving} onClick={() => void submitReview()}>{saving ? 'Saving' : 'Save review'}</button></div>
          </div>
        </div>
      )}
    </>
  )
}
