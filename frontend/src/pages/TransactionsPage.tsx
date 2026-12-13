import { useCallback, useEffect, useState } from 'react'
import { RefreshCw } from 'lucide-react'
import { api } from '../lib/api'
import { formatCurrency, formatDate } from '../lib/format'
import type { PaginatedTransactions } from '../types'
import { EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from '../components/UI'

export function TransactionsPage() {
  const [page, setPage] = useState(1)
  const [data, setData] = useState<PaginatedTransactions | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [detail, setDetail] = useState<(Awaited<ReturnType<typeof api.transaction>>) | null>(null)
  const [source, setSource] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setData(await api.transactions(page, 25, source || undefined))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load transactions.')
    } finally {
      setLoading(false)
    }
  }, [page, source])

  useEffect(() => {
    let active = true
    const loadInitially = async () => {
      try {
        const result = await api.transactions(page, 25, source || undefined)
        if (active) setData(result)
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load transactions.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadInitially()
    return () => { active = false }
  }, [page, source])

  const openDetail = async (id: string) => {
    setSelected(id)
    try {
      setDetail(await api.transaction(id))
    } catch {
      setDetail(null)
    }
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1

  return (
    <>
      <PageHeader title="Transaction Monitoring" subtitle="Persisted research-schema transaction activity" action={
        <button className="secondary-button" onClick={() => void load()}><RefreshCw size={15} /> Refresh</button>
      } />
      <div className="filter-bar">
        <label className="field-label">Source
          <select value={source} onChange={(event) => { setPage(1); setSource(event.target.value) }}>
            <option value="">All sources</option>
            <option value="API">API</option>
            <option value="DEMO">DEMO</option>
          </select>
        </label>
      </div>
      {loading && <LoadingState label="Loading transactions" />}
      {!loading && error && <ErrorState message={error} onRetry={() => void load()} />}
      {!loading && !error && (
        <article className="data-card full-card">
          {!data?.items.length ? <EmptyState title="No transactions" message="The database has no stored transaction records." /> : (
            <div className="table-wrap">
              <table>
                <thead><tr><th>Reference</th><th>Amount</th><th>Source</th><th>Status</th><th>Created</th><th /></tr></thead>
                <tbody>
                  {data.items.map((row) => (
                    <tr key={row.id}>
                      <td><strong>{row.transaction_reference}</strong></td>
                      <td>{formatCurrency(row.amount)}</td>
                      <td>{row.source}</td>
                      <td><StatusBadge value={row.status} tone="blue" /></td>
                      <td>{formatDate(row.created_at)}</td>
                      <td><button className="table-action" onClick={() => void openDetail(row.id)}>View</button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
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
      {selected && (
        <div className="modal-backdrop" onMouseDown={() => setSelected(null)}>
          <div className="detail-modal" onMouseDown={(event) => event.stopPropagation()} role="dialog" aria-modal="true">
            <div className="card-heading"><div><span>Transaction</span><strong>{detail?.transaction_reference || selected}</strong></div><button className="table-action" onClick={() => setSelected(null)}>Close</button></div>
            {detail ? (
              <dl className="detail-grid">
                <div><dt>Amount</dt><dd>{formatCurrency(detail.amount)}</dd></div>
                <div><dt>Source</dt><dd>{detail.source}</dd></div>
                <div><dt>Status</dt><dd>{detail.status}</dd></div>
                <div><dt>Created</dt><dd>{formatDate(detail.created_at)}</dd></div>
                <div><dt>Associated predictions</dt><dd>{detail.predictions?.length || 0}</dd></div>
              </dl>
            ) : <LoadingState label="Loading transaction" />}
          </div>
        </div>
      )}
    </>
  )
}
