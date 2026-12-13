import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, Pause, Play, RotateCcw, Square } from 'lucide-react'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { api } from '../lib/api'
import { formatCurrency, formatDate, formatPercent } from '../lib/format'
import type { DemoSession, PaginatedPredictions, PaginatedTransactions, PredictionRow } from '../types'
import { EmptyState, ErrorState, LoadingState, MetricCard, PageHeader, StatusBadge } from '../components/UI'

type PredictionDetail = PredictionRow & {
  transaction: {
    id: string
    transaction_reference: string
    created_at: string
    source: string
    feature_payload?: Record<string, number>
  }
}

export function LivePage() {
  const [session, setSession] = useState<DemoSession | null>(null)
  const [sessionId, setSessionId] = useState<string | null>(() =>
    window.sessionStorage.getItem('fraud-sentinel-demo-session'),
  )
  const [predictions, setPredictions] = useState<PaginatedPredictions | null>(null)
  const [transactions, setTransactions] = useState<PaginatedTransactions | null>(null)
  const [selected, setSelected] = useState<PredictionDetail | null>(null)
  const [rate, setRate] = useState(12)
  const [batchSize, setBatchSize] = useState(4)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const refresh = useCallback(async () => {
    setError('')
    try {
      if (sessionId) {
        const [status, predictionData, transactionData] = await Promise.all([
          api.demoStatus(sessionId),
          api.predictions(1, 50, undefined, undefined, sessionId),
          api.transactions(1, 50, 'DEMO', sessionId),
        ])
        setSession(status)
        setPredictions(predictionData)
        setTransactions(transactionData)
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load live demo state.')
    } finally {
      setLoading(false)
    }
  }, [sessionId])

  useEffect(() => {
    let active = true
    const load = async () => {
      if (!sessionId) {
        setLoading(false)
        return
      }
      try {
        const [status, predictionData, transactionData] = await Promise.all([
          api.demoStatus(sessionId),
          api.predictions(1, 50, undefined, undefined, sessionId),
          api.transactions(1, 50, 'DEMO', sessionId),
        ])
        if (!active) return
        setSession(status)
        setPredictions(predictionData)
        setTransactions(transactionData)
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load live demo state.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void load()
    const interval = window.setInterval(() => { void load() }, 1500)
    return () => {
      active = false
      window.clearInterval(interval)
    }
  }, [sessionId])

  const start = async () => {
    setLoading(true)
    try {
      const result = await api.startDemo(rate, batchSize)
      window.sessionStorage.setItem('fraud-sentinel-demo-session', result.id)
      setSessionId(result.id)
      setSession(result)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to start demo.')
    } finally {
      setLoading(false)
    }
  }

  const runControl = async (action: 'pause' | 'resume' | 'stop' | 'reset') => {
    if (!sessionId) return
    setLoading(true)
    try {
      let result: DemoSession
      if (action === 'pause') result = await api.pauseDemo(sessionId)
      else if (action === 'resume') result = await api.resumeDemo(sessionId)
      else if (action === 'stop') result = await api.stopDemo(sessionId)
      else result = await api.resetDemo(sessionId)
      setSession(result)
      await refresh()
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : `Unable to ${action} demo.`)
    } finally {
      setLoading(false)
    }
  }

  const openPrediction = async (id: string) => {
    try {
      setSelected(await api.prediction(id) as PredictionDetail)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load prediction details.')
    }
  }

  const feed = useMemo(() => {
    const transactionMap = new Map(
      (transactions?.items || []).map((transaction) => [transaction.id, transaction]),
    )
    return (predictions?.items || []).map((prediction) => ({
      ...prediction,
      transaction: transactionMap.get(prediction.transaction_id),
    }))
  }, [predictions, transactions])

  const chartData = useMemo(() =>
    (predictions?.items || []).slice(0, 30).reverse().map((prediction, index) => ({
      sequence: index + 1,
      risk: prediction.risk_percentage,
    })),
  [predictions])

  const transactionCount = session?.generated_count || 0
  const status = session?.status || 'STOPPED'

  return (
    <>
      <PageHeader
        title="Live Fraud Intelligence"
        subtitle="SIMULATED DATA — genuine saved-model inference with resampled dataset features"
        action={<StatusBadge value={status} tone={status === 'RUNNING' ? 'blue' : status === 'PAUSED' ? 'amber' : 'neutral'} />}
      />
      {error && <ErrorState message={error} onRetry={() => void refresh()} />}

      <article className="demo-control-card">
        <div className="demo-control-copy">
          <span>Demo control</span>
          <strong>{session ? `Session ${session.id.slice(0, 8)}` : 'No active session'}</strong>
          <p>Transactions are synthetic resamples of the 284,807-row research dataset. No fraud label or real customer identity is added.</p>
        </div>
        <label className="field-label">Transactions / minute
          <input type="number" min={1} max={60} value={rate} onChange={(event) => setRate(Number(event.target.value))} disabled={status === 'RUNNING'} />
        </label>
        <label className="field-label">Batch size
          <input type="number" min={1} max={32} value={batchSize} onChange={(event) => setBatchSize(Number(event.target.value))} disabled={status === 'RUNNING'} />
        </label>
        <div className="demo-controls">
          {!sessionId && <button className="primary-button" onClick={() => void start()}><Play size={15} /> Start</button>}
          {status === 'RUNNING' && <button className="secondary-button" onClick={() => void runControl('pause')}><Pause size={15} /> Pause</button>}
          {status === 'PAUSED' && <button className="primary-button" onClick={() => void runControl('resume')}><Play size={15} /> Resume</button>}
          {(status === 'RUNNING' || status === 'PAUSED') && <button className="secondary-button" onClick={() => void runControl('stop')}><Square size={15} /> Stop</button>}
          {status === 'STOPPED' && sessionId && <button className="secondary-button" onClick={() => void runControl('reset')}><RotateCcw size={15} /> Reset</button>}
        </div>
      </article>

      {loading && <LoadingState label="Loading live demo" />}
      {!loading && (
        <>
          <div className="metric-grid">
            <MetricCard label="Transactions generated" value={transactionCount} description="SIMULATED TRANSACTION records" icon={<Activity size={18} />} />
            <MetricCard label="Predictions completed" value={session?.successful_count || 0} description="Actual saved-model predictions" icon={<Activity size={18} />} />
            <MetricCard label="Prediction failures" value={session?.failed_count || 0} description="No replacement probability is fabricated" icon={<Activity size={18} />} />
            <MetricCard label="Average inference" value={session?.average_inference_duration_ms == null ? '—' : `${session.average_inference_duration_ms.toFixed(2)} ms`} description={session?.p95_inference_duration_ms == null ? 'No measured sample yet' : `p95 ${session.p95_inference_duration_ms.toFixed(2)} ms`} icon={<Activity size={18} />} />
          </div>

          <div className="dashboard-grid">
            <article className="chart-card">
              <div className="card-heading"><div><span>Live model risk</span><strong>Latest predicted risk scores</strong></div><StatusBadge value="SIMULATED" tone="blue" /></div>
              {chartData.length ? (
                <div className="chart-height">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={chartData} margin={{ top: 8, right: 8, left: -18, bottom: 0 }}>
                      <defs><linearGradient id="riskGradient" x1="0" y1="0" x2="0" y2="1"><stop offset="5%" stopColor="#42a5f5" stopOpacity={0.38}/><stop offset="95%" stopColor="#42a5f5" stopOpacity={0}/></linearGradient></defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="#26334a" />
                      <XAxis dataKey="sequence" stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                      <YAxis domain={[0, 100]} stroke="#7f8da6" tick={{ fill: '#9aa7bd', fontSize: 12 }} />
                      <Tooltip contentStyle={{ background: '#111827', border: '1px solid #26334a', borderRadius: 10 }} />
                      <Area type="monotone" dataKey="risk" stroke="#42a5f5" fill="url(#riskGradient)" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              ) : <EmptyState title="No live predictions" message="Start the demo to generate genuine model scores." />}
            </article>

            <article className="data-card">
              <div className="card-heading"><div><span>Incoming stream</span><strong>SIMULATED TRANSACTION feed</strong></div></div>
              {!feed.length ? <EmptyState title="No incoming records" message="The stream will populate after the first genuine batch completes." /> : (
                <div className="live-feed">
                  {feed.slice(0, 8).map((prediction) => (
                    <button className="live-feed-row" key={prediction.id} onClick={() => void openPrediction(prediction.id)}>
                      <div><strong>{prediction.transaction?.transaction_reference || `SIM-${prediction.id.slice(0, 8)}`}</strong><span>SIMULATED TRANSACTION</span></div>
                      <div><strong>{formatPercent(prediction.risk_percentage)}</strong><span>{formatDate(prediction.created_at)}</span></div>
                    </button>
                  ))}
                </div>
              )}
            </article>
          </div>

          {selected && (
            <article className="data-card investigation-card">
              <div className="card-heading"><div><span>Investigation</span><strong>{selected.transaction.transaction_reference}</strong></div><button className="table-action" onClick={() => setSelected(null)}>Close</button></div>
              <div className="detail-grid">
                <div><dt>Record origin</dt><dd>SIMULATED TRANSACTION</dd></div>
                <div><dt>Model risk</dt><dd>{formatPercent(selected.risk_percentage)}</dd></div>
                <div><dt>Decision state</dt><dd>{selected.decision_status}</dd></div>
                <div><dt>Threshold</dt><dd>{selected.threshold_status}</dd></div>
                <div><dt>Model</dt><dd>{selected.model_version}</dd></div>
                <div><dt>Inference duration</dt><dd>{selected.inference_duration_ms == null ? '—' : `${selected.inference_duration_ms.toFixed(2)} ms`}</dd></div>
                <div><dt>Amount</dt><dd>{formatCurrency(selected.transaction.feature_payload?.Amount ?? null)}</dd></div>
                <div><dt>Time</dt><dd>{selected.transaction.feature_payload?.Time ?? '—'}</dd></div>
              </div>
            </article>
          )}
        </>
      )}
    </>
  )
}
