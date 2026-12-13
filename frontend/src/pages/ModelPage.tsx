import { useCallback, useEffect, useState } from 'react'
import { RefreshCw, ShieldCheck } from 'lucide-react'
import { api } from '../lib/api'
import type { ModelInfo } from '../types'
import { ErrorState, LoadingState, PageHeader, StatusBadge } from '../components/UI'

export function ModelPage() {
  const [model, setModel] = useState<ModelInfo | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setModel(await api.model())
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'Unable to load model information.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    let active = true
    const loadInitially = async () => {
      try {
        const result = await api.model()
        if (active) setModel(result)
      } catch (caught) {
        if (active) setError(caught instanceof Error ? caught.message : 'Unable to load model information.')
      } finally {
        if (active) setLoading(false)
      }
    }
    void loadInitially()
    return () => { active = false }
  }, [])

  return (
    <>
      <PageHeader title="Model Insights" subtitle="Artifact metadata from the registered Phase 16 model" action={
        <button className="secondary-button" onClick={() => void load()}><RefreshCw size={15} /> Refresh</button>
      } />
      {loading && <LoadingState label="Loading model metadata" />}
      {!loading && error && <ErrorState message={error} onRetry={() => void load()} />}
      {!loading && model && (
        <>
          <article className="model-hero">
            <div className="model-icon"><ShieldCheck size={24} /></div>
            <div>
              <span>Registered model</span>
              <strong>{model.model_name}</strong>
              <p>Version {model.model_version}</p>
            </div>
            <StatusBadge value={model.threshold_configuration_status} tone="amber" />
          </article>
          <div className="detail-grid model-grid">
            <div><dt>Model family</dt><dd>{model.model_family}</dd></div>
            <div><dt>Calibration</dt><dd>{model.calibration_method}</dd></div>
            <div><dt>Feature count</dt><dd>{model.feature_count}</dd></div>
            <div><dt>Artifact availability</dt><dd>{model.artifact_available ? 'Available' : 'Unavailable'}</dd></div>
          </div>
          <article className="notice-card">
            <strong>Operational threshold pending</strong>
            <p>A model risk score is not a confirmed fraud finding. This interface does not classify transactions as legitimate or fraudulent until a validated threshold is configured.</p>
          </article>
        </>
      )}
    </>
  )
}
