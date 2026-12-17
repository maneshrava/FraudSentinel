import { useState, type FormEvent } from 'react'
import { Navigate, useLocation, useNavigate } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'
import { useAuth } from '../lib/auth'
export function LoginPage() {
  const { login, user, authRequired, loading } = useAuth()
  const location = useLocation()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  if (loading) return <div className="auth-loading">Checking secure session…</div>
  if (!authRequired || user) return <Navigate to="/overview" replace />
  const submit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); setError(''); setSubmitting(true)
    try { await login(email, password); navigate(from, { replace: true }) }
    catch (caught) { setError(caught instanceof Error ? caught.message : 'Unable to sign in.') }
    finally { setSubmitting(false) }
  }
  const from = (location.state as { from?: { pathname?: string } } | null)?.from?.pathname || '/overview'
  return <main className="auth-page"><section className="auth-card"><div className="auth-brand"><span><ShieldCheck size={24} /></span><div><strong>FraudSentinel</strong><small>SECURE ACCESS PORTAL</small></div></div><h1>Welcome back</h1><p>Sign in to access the fraud intelligence workspace.</p><form onSubmit={submit}><label htmlFor="email">Email address</label><input id="email" type="email" autoComplete="username" value={email} onChange={(event) => setEmail(event.target.value)} required /><label htmlFor="password">Password</label><input id="password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} required />{error && <div className="auth-error" role="alert">{error}</div>}<button type="submit" disabled={submitting}>{submitting ? 'Signing in…' : 'Sign in securely'}</button></form><small className="auth-note">Access is managed by your FraudSentinel administrator.</small></section></main>
}
