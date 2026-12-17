import { lazy, Suspense } from 'react'
import { Navigate, Route, Routes } from 'react-router-dom'
import { AppShell } from './components/AppShell'
import { AuthGate } from './components/AuthGate'
import { LoginPage } from './pages/LoginPage'

const OverviewPage = lazy(() => import('./pages/OverviewPage').then((module) => ({ default: module.OverviewPage })))
const TransactionsPage = lazy(() => import('./pages/TransactionsPage').then((module) => ({ default: module.TransactionsPage })))
const PredictionsPage = lazy(() => import('./pages/PredictionsPage').then((module) => ({ default: module.PredictionsPage })))
const AlertsPage = lazy(() => import('./pages/AlertsPage').then((module) => ({ default: module.AlertsPage })))
const ModelPage = lazy(() => import('./pages/ModelPage').then((module) => ({ default: module.ModelPage })))
const LivePage = lazy(() => import('./pages/LivePage').then((module) => ({ default: module.LivePage })))

function RouteLoading() {
  return <div className="loading-state" role="status">Loading page</div>
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route element={<AuthGate />}>
      <Route element={<AppShell />}>
        <Route path="/" element={<Navigate to="/overview" replace />} />
        <Route path="/overview" element={<Suspense fallback={<RouteLoading />}><OverviewPage /></Suspense>} />
        <Route path="/transactions" element={<Suspense fallback={<RouteLoading />}><TransactionsPage /></Suspense>} />
        <Route path="/predictions" element={<Suspense fallback={<RouteLoading />}><PredictionsPage /></Suspense>} />
        <Route path="/alerts" element={<Suspense fallback={<RouteLoading />}><AlertsPage /></Suspense>} />
        <Route path="/model" element={<Suspense fallback={<RouteLoading />}><ModelPage /></Suspense>} />
        <Route path="/live" element={<Suspense fallback={<RouteLoading />}><LivePage /></Suspense>} />
        <Route path="*" element={<Navigate to="/overview" replace />} />
      </Route>
      </Route>
    </Routes>
  )
}
