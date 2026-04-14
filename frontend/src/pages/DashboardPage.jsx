import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../lib/api'

const S = {
  shell: {
    minHeight: '100vh',
    background: 'var(--bg-base)',
    display: 'flex',
  },
  sidebar: {
    width: '220px',
    minHeight: '100vh',
    background: 'var(--bg-surface)',
    borderRight: '1px solid var(--border)',
    display: 'flex',
    flexDirection: 'column',
    padding: '32px 0',
    flexShrink: 0,
  },
  logo: {
    fontFamily: 'Instrument Serif, serif',
    fontSize: '22px',
    color: 'var(--text-primary)',
    padding: '0 24px',
    marginBottom: '40px',
    letterSpacing: '-0.01em',
  },
  navItem: (active) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '10px',
    padding: '10px 24px',
    fontFamily: 'DM Sans, sans-serif',
    fontSize: '13px',
    color: active ? 'var(--text-primary)' : 'var(--text-muted)',
    background: active ? 'var(--bg-elevated)' : 'transparent',
    borderLeft: active ? '2px solid var(--accent)' : '2px solid transparent',
    cursor: 'pointer',
    transition: 'all 0.15s',
    textDecoration: 'none',
  }),
  main: {
    flex: 1,
    padding: '48px',
    maxWidth: '1100px',
  },
  header: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: '40px',
  },
  pageTitle: {
    fontFamily: 'Instrument Serif, serif',
    fontSize: '28px',
    color: 'var(--text-primary)',
    letterSpacing: '-0.02em',
    marginBottom: '4px',
  },
  pageSubtitle: {
    fontFamily: 'DM Mono, monospace',
    fontSize: '11px',
    color: 'var(--text-muted)',
    letterSpacing: '0.05em',
  },
  btn: {
    background: 'var(--accent)',
    color: '#0a0a0a',
    border: 'none',
    borderRadius: '2px',
    padding: '10px 20px',
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    letterSpacing: '0.15em',
    textTransform: 'uppercase',
    cursor: 'pointer',
  },
  btnGhost: {
    background: 'transparent',
    color: 'var(--text-secondary)',
    border: '1px solid var(--border)',
    borderRadius: '2px',
    padding: '8px 16px',
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    letterSpacing: '0.1em',
    cursor: 'pointer',
  },
  grid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(3, 1fr)',
    gap: '16px',
    marginBottom: '40px',
  },
  statCard: {
    background: 'var(--bg-surface)',
    border: '1px solid var(--border)',
    borderRadius: '2px',
    padding: '24px',
  },
  statLabel: {
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    letterSpacing: '0.15em',
    color: 'var(--text-muted)',
    textTransform: 'uppercase',
    marginBottom: '12px',
  },
  statValue: {
    fontFamily: 'Instrument Serif, serif',
    fontSize: '36px',
    color: 'var(--text-primary)',
    letterSpacing: '-0.02em',
    lineHeight: 1,
  },
  statSub: {
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    color: 'var(--text-muted)',
    marginTop: '8px',
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse',
  },
  th: {
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    letterSpacing: '0.12em',
    color: 'var(--text-muted)',
    textTransform: 'uppercase',
    padding: '10px 16px',
    textAlign: 'left',
    borderBottom: '1px solid var(--border)',
  },
  td: {
    padding: '14px 16px',
    borderBottom: '1px solid var(--border)',
    fontFamily: 'DM Sans, sans-serif',
    fontSize: '13px',
    color: 'var(--text-primary)',
  },
  badge: (status) => {
    const colors = {
      DRAFT: { bg: 'rgba(85,85,80,0.2)', color: '#888880' },
      PROCESSING: { bg: 'rgba(85,136,204,0.15)', color: '#5588cc' },
      REVIEW: { bg: 'rgba(201,168,76,0.15)', color: '#c9a84c' },
      PENDING_APPROVAL: { bg: 'rgba(201,168,76,0.2)', color: '#c9a84c' },
      CLOSED: { bg: 'rgba(76,175,125,0.15)', color: '#4caf7d' },
    }
    const c = colors[status] || colors.DRAFT
    return {
      display: 'inline-block',
      padding: '3px 10px',
      borderRadius: '2px',
      fontFamily: 'DM Mono, monospace',
      fontSize: '10px',
      letterSpacing: '0.1em',
      background: c.bg,
      color: c.color,
    }
  },
  emptyState: {
    textAlign: 'center',
    padding: '64px 0',
    color: 'var(--text-muted)',
    fontFamily: 'DM Mono, monospace',
    fontSize: '11px',
    letterSpacing: '0.1em',
  },
  sectionTitle: {
    fontFamily: 'DM Mono, monospace',
    fontSize: '10px',
    letterSpacing: '0.15em',
    color: 'var(--text-muted)',
    textTransform: 'uppercase',
    marginBottom: '16px',
  },
}

function Sidebar({ user, onLogout }) {
  return (
    <div style={S.sidebar}>
      <div style={S.logo}>LEDGR</div>
      <a style={S.navItem(true)}>Sessions</a>
      <a style={S.navItem(false)}>Audit Log</a>
      <div style={{ flex: 1 }} />
      <div style={{ padding: '0 24px' }}>
        <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px', fontFamily: 'DM Sans' }}>
          {user?.email}
        </div>
        <button style={S.btnGhost} onClick={onLogout}>Sign out</button>
      </div>
    </div>
  )
}

function StatCard({ label, value, sub, accent }) {
  return (
    <div style={S.statCard}>
      <div style={S.statLabel}>{label}</div>
      <div style={{ ...S.statValue, color: accent || 'var(--text-primary)' }}>{value}</div>
      {sub && <div style={S.statSub}>{sub}</div>}
    </div>
  )
}

export default function DashboardPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [org] = useState('acme')

  const { data: sessions = [], isLoading } = useQuery({
    queryKey: ['sessions', org],
    queryFn: () => api.get(`/organizations/${org}/sessions/`).then(r => Array.isArray(r.data) ? r.data : r.data.results || []),
  })

  const total = sessions.length
  const closed = sessions.filter(s => s.status === 'CLOSED').length
  const inReview = sessions.filter(s => s.status === 'REVIEW').length

  return (
    <div style={S.shell}>
      <Sidebar user={user} onLogout={logout} />
      <div style={S.main}>
        <div style={S.header}>
          <div>
            <div style={S.pageTitle}>Sessions</div>
            <div style={S.pageSubtitle}>Reconciliation periods · {org}</div>
          </div>
          <button style={S.btn} onClick={() => navigate('/sessions/new')}>
            + New Session
          </button>
        </div>

        <div style={S.grid}>
          <StatCard label="Total Sessions" value={total} sub="all time" />
          <StatCard label="In Review" value={inReview} accent="var(--accent)" sub="awaiting action" />
          <StatCard label="Closed" value={closed} accent="var(--green)" sub="reconciled" />
        </div>

        <div style={S.sectionTitle}>All Sessions</div>
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: '2px' }}>
          {isLoading ? (
            <div style={S.emptyState}>Loading...</div>
          ) : sessions.length === 0 ? (
            <div style={S.emptyState}>No sessions yet. Create your first one.</div>
          ) : (
            <table style={S.table}>
              <thead>
                <tr>
                  <th style={S.th}>Name</th>
                  <th style={S.th}>Period</th>
                  <th style={S.th}>Status</th>
                  <th style={S.th}>Created</th>
                </tr>
              </thead>
              <tbody>
                {sessions.map(s => (
                  <tr
                    key={s.id}
                    style={{ cursor: 'pointer' }}
                    onClick={() => navigate(`/sessions/${s.id}`)}
                    onMouseEnter={e => e.currentTarget.style.background = 'var(--bg-elevated)'}
                    onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
                  >
                    <td style={S.td}>{s.name}</td>
                    <td style={{ ...S.td, fontFamily: 'DM Mono, monospace', fontSize: '12px', color: 'var(--text-secondary)' }}>
                      {s.period_start} → {s.period_end}
                    </td>
                    <td style={S.td}><span style={S.badge(s.status)}>{s.status}</span></td>
                    <td style={{ ...S.td, fontFamily: 'DM Mono, monospace', fontSize: '11px', color: 'var(--text-muted)' }}>
                      {new Date(s.created_at).toLocaleDateString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </div>
  )
}