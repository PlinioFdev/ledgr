import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function PrivateRoute({ children }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  console.log('PrivateRoute state:', { user: !!user, loading, path: window.location.pathname })

  if (loading) return (
    <div style={{
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      height: '100vh', color: 'var(--text-muted)',
      fontFamily: 'DM Mono, monospace', fontSize: '12px', letterSpacing: '0.1em'
    }}>
      LOADING...
    </div>
  )

  return user
    ? children
    : <Navigate to="/login" replace state={{ from: location }} />
}
