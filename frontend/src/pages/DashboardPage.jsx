import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { user, logout } = useAuth()
  return (
    <div style={{ padding: '48px', color: 'var(--text-primary)' }}>
      <div style={{ fontFamily: 'Instrument Serif', fontSize: '28px', marginBottom: '8px' }}>
        Dashboard
      </div>
      <div style={{ color: 'var(--text-muted)', fontFamily: 'DM Mono', fontSize: '11px' }}>
        {user?.email}
      </div>
      <button onClick={logout} style={{
        marginTop: '24px',
        background: 'transparent',
        border: '1px solid var(--border)',
        color: 'var(--text-secondary)',
        padding: '8px 16px',
        fontFamily: 'DM Mono',
        fontSize: '10px',
        letterSpacing: '0.1em',
        cursor: 'pointer',
        borderRadius: '2px',
      }}>
        SIGN OUT
      </button>
    </div>
  )
}
