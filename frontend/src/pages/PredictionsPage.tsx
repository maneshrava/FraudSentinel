import { useCallback, useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import { api } from '../lib/api'
import { formatDate, formatPercent } from '../lib/format'
import type { PaginatedPredictions } from '../types'
import { EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../components/UI'

export function PredictionsPage() {
  const [page, setPage] = useState(1)
  const [data, setData] = useState<PaginatedPredictions | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [modelVersion, setModelVersion] = useState('')
  const [decisionStatus, setDecisionStatus] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [detail, setDetail] = useState<(Awaited<ReturnType<typeof api.prediction>>) | null>(null)

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setData(await api.predictions(page, 25, modelVersion || undefined, decisionStatus || undefined))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load predictions.')
    } finally {
      setLoading(false)
    }
  }, [page, modelVersion, decisionStatus])

  useEffect(() => {
    let active = true
    const loadInitially = async () => {
      try {
        const result = await api.predictions(page, 25, modelVersion || undefined, decisionStatus || undefined)
        if (active) setData(result)
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load predictions.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadInitially()
    return () => { active = false }
  }, [page, modelVersion, decisionStatus])

  const openDetail = async (id: string) => {
    setSelected(id)
    try {
      setDetail(await api.prediction(id))
    } catch {
      setDetail(null)
    }
  }
  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1

  return (
    <>
      <PageHeader title="Prediction History" subtitle="Calibrated model risk scores stored by the backend" action={
        <button className="secondary-button" onClick={() => void load()}><RefreshCw size={15} /> Refresh</button>
      } />
      <div className="filter-bar">
        <label className="field-label">Model
          <input value={modelVersion} onChange={(event) => { setPage(1); setModelVersion(event.target.value) }} placeholder="All model versions" />
        </label>
        <label className="field-label">Decision state
          <select value={decisionStatus} onChange={(event) => { setPage(1); setDecisionStatus(event.target.value) }}>
            <option value="">All states</option>
            <option value="THRESHOLD_PENDING">Threshold pending</option>
          </select>
        </label>
      </div>
      {loading && <LoadingState label="Loading predictions" />}
      {!loading && error && <ErrorState message={error} onRetry={() => void load()} />}
      {!loading && !error && (
        <article className="data-card full-card">
          {!data?.items.length ? <EmptyState title="No predictions" message="The model has not stored any prediction records." /> : (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Prediction</th><th>Model risk</th><th>Decision state</th><th>Threshold</th><th>Model</th><th>Created</th><th /></tr></thead>
                <tbody>
                  {data.items.map((row) => (
                    <tr key={row.id}>
                      <td><strong>{row.id.slice(0, 8)}</strong></td>
                      <td>
                        <div className="risk-cell">
                          <div className="risk-track"><span style={{ width: `${Math.max(0, Math.min(100, row.risk_percentage))}%` }} /></div>
                          <strong>{formatPercent(row.risk_percentage)}</strong>
                        </div>
                      </td>
                      <td><StatusBadge value={row.decision_status} tone="blue" /></td>
                      <td><StatusBadge value={row.threshold_status} tone="amber" /></td>
                      <td>{row.model_version}</td>
                      <td>{formatDate(row.created_at)}</td>
                      <td><button className="table-action" onClick={() => void openDetail(row.id)}>View</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          {selected && (
            <div className="modal-backdrop" onMouseDown={() => setSelected(null)}>
              <div className="detail-modal" onMouseDown={(event) => event.stopPropagation()} role="dialog" aria-modal="true">
                <div className="card-heading"><div><span>Prediction</span><strong>{detail?.id.slice(0, 8) || selected}</strong></div><button className="table-action" onClick={() => setSelected(null)}>Close</button></div>
                {detail ? (
                  <dl className="detail-grid">
                    <div><dt>Model risk</dt><dd>{formatPercent(detail.risk_percentage)}</dd></div>
                    <div><dt>Decision state</dt><dd>{detail.decision_status}</dd></div>
                    <div><dt>Threshold</dt><dd>{detail.threshold_status}</dd></div>
                    <div><dt>Model</dt><dd>{detail.model_version}</dd></div>
                    <div><dt>Transaction</dt><dd>{detail.transaction.transaction_reference}</dd></div>
                    <div><dt>Created</dt><dd>{formatDate(detail.created_at)}</dd></div>
                  </dl>
                ) : <LoadingState label="Loading prediction" />}
              </div>
            </div>
          )}
          {data && data.total > 0 && (
            <div className="pagination">
              <span>{data.total} records</span>
              <button disabled={page <= 1} onClick={() => setPage((value) => value - 1)}>Previous</button>
              <strong>{page} / {totalPages}</strong>
              <button disabled={page >= totalPages} onClick={() => setPage((value) => value + 1)}>Next</button>
            </div>
          )}
        </article>
      )}
    </>
  )
}
