import { useSearchParams } from 'react-router-dom'

export function AccessDeniedPage() {
  const [params] = useSearchParams()
  const email = params.get('email')

  return (
    <div className="login-shell">
      <div className="login-card">
        <img
          src="/red_goodboy.png"
          alt="Goodboy Pizza"
          className="login-logo"
        />
        <p className="login-subtitle">Staff Dashboard</p>

        <div className="denied-box">
          <p className="denied-title">Access Denied</p>
          {email && <p className="denied-email">{email}</p>}
          <p className="denied-message">
            Your account is not authorized to access this dashboard.
            Contact your administrator to request access.
          </p>
        </div>

        <a href="/login" className="back-link">
          Back to sign in
        </a>
      </div>
    </div>
  )
}
