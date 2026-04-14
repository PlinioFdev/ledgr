import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '../lib/api'
import { useAuth } from '../context/AuthContext'

const ORG = 'acme'

const S = {
  shell: { minHeight: '100vh', background: 'var(--bg-base)', display: 'flex' },
  sidebar: {
    width: '220px', minHeight: '100vh', background: 'var(--bg-surface)',
    borderRight: '1px solid var(--border)', display: 'flex', flexDirection: 'column',
    padding: '32px 0', flexShrink: 0,
  },
  logo: { fontFamily: 'Instrument Serif, serif', fontSize: '22px', color: 'var(--text-primary)', padding: '0 24px', marginBottom: '40px' },
  main: { flex: 1, padding: '48px', maxWidth: '1100px' },
  back: { fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.1em', color: 'var(--text-muted)', cursor: 'pointer', marginBottom: '24px', display: 'inline-block', textTransform: 'uppercase' },
  title: { fontFamily: 'Instrument Serif, serif', fontSize: '28px', color: 'var(--text-primary)', letterSpacing: '-0.02em', marginBottom: '4px' },
  subtitle: { fontFamily: 'DM Mono, monospace', fontSize: '11px', color: 'var(--text-muted)', marginBottom: '40px' },
  grid: { display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '40px' },
  card: { background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: '2px', padding: '20px 24px' },
  cardLabel: { fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.15em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '10px' },
  cardValue: { fontFamily: 'Instrument Serif, serif', fontSize: '32px', color: 'var(--text-primary)', letterSpacing: '-0.02em', lineHeight: 1 },
  sectionTitle: { fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.15em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '16px' },
  table: { width: '100%', borderCollapse: 'collapse' },
  th: { fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.12em', color: 'var(--text-muted)', textTransform: 'uppercase', padding: '10px 16px', textAlign: 'left', borderBottom: '1px solid var(--border)' },
  td: { padding: '14px 16px', borderBottom: '1px solid var(--border)', fontFamily: 'DM Sans, sans-serif', fontSize: '13px', color: 'var(--text-primary)' },
  tdMono: { padding: '14px 16px', borderBottom: '1px solid var(--border)', fontFamily: 'DM Mono, monospace', fontSize: '11px', color: 'var(--text-secondary)' },
  badge: (status) => {
    const map = {
      MATCHED: { bg: 'rgba(76,175,125,0.15)', color: '#4caf7d' },
      AUTO_MATCHED: { bg: 'rgba(76,175,125,0.15)', color: '#4caf7d' },
      MANUALLY_MATCHED: { bg: 'rgba(85,136,204,0.15)', color: '#5588cc' },
      PENDING_REVIEW: { bg: 'rgba(201,168,76,0.15)', color: '#c9a84c' },
      UNMATCHED: { bg: 'rgba(224,85,85,0.12)', color: '#e05555' },
      EXCEPTION: { bg: 'rgba(85,85,80,0.2)', color: '#888880' },
    }
    const c = map[status] || map.UNMATCHED
    return { display: 'inline-block', padding: '3px 10px', borderRadius: '2px', fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.1em', background: c.bg, color: c.color }
  },
  btnGhost: { background: 'transparent', color: 'var(--text-secondary)', border: '1px solid var(--border)', borderRadius: '2px', padding: '8px 16px', fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.1em', cursor: 'pointer' },
  emptyState: { textAlign: 'center', padding: '64px 0', color: 'var(--text-muted)', fontFamily: 'DM Mono, monospace', fontSize: '11px', letterSpacing: '0.1em' },
}

export default function SessionDetailPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const { logout, user } = useAuth()
  const queryClient = useQueryClient()

  const { data: session } = useQuery({
    queryKey: ['session', sessionId],
    queryFn: () => api.get(`/organizations/${ORG}/sessions/${sessionId}/`).then(r => r.data),
  })

  const { data: stats } = useQuery({
    queryKey: ['session-stats', sessionId],
    queryFn: () => api.get(`/organizations/${ORG}/sessions/${sessionId}/stats/`).then(r => r.data),
    refetchInterval: 3000,
  })

  const { data: transactions = [] } = useQuery({
    queryKey: ['transactions', sessionId],
    queryFn: () => api.get(`/organizations/${ORG}/sessions/${sessionId}/transactions/`).then(r => Array.isArray(r.data) ? r.data : r.data.results || []),
  })

  const startMatching = useMutation({
    mutationFn: () => api.post(`/organizations/${ORG}/sessions/${sessionId}/start/`),
    onSuccess: () => {
      queryClient.invalidateQueries(['session-stats', sessionId])
      queryClient.invalidateQueries(['transactions', sessionId])
    },
  })

  const bankTxs = transactions.filter(t => t.side === 'BANK')

  return (
    <div style={S.shell}>
      <div style={S.sidebar}>
        <div style={S.logo}>LEDGR</div>
        <div style={{ flex: 1 }} />
        <div style={{ padding: '0 24px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px', fontFamily: 'DM Sans' }}>{user?.email}</div>
          <button style={S.btnGhost} onClick={logout}>Sign out</button>
        </div>
      </div>

      <div style={S.main}>
        <div style={S.back} onClick={() => navigate('/dashboard')}>← Back to sessions</div>

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '40px' }}>
          <div>
            <div style={S.title}>{session?.name || '...'}</div>
            <div style={S.subtitle}>
              {session?.period_start} → {session?.period_end} · {session?.status}
            </div>
          </div>
          <button
            style={{
              background: startMatching.isPending ? 'var(--bg-subtle)' : 'var(--accent)',
              color: startMatching.isPending ? 'var(--text-muted)' : '#0a0a0a',
              border: 'none', borderRadius: '2px', padding: '10px 20px',
              fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.15em',
              textTransform: 'uppercase', cursor: 'pointer',
            }}
            onClick={() => startMatching.mutate()}
            disabled={startMatching.isPending}
          >
            {startMatching.isPending ? 'Processing...' : 'Run Matching'}
          </button>
          <button
            style={{ ...S.btnGhost, marginLeft: '8px' }}
            onClick={() => navigate(`/sessions/${sessionId}/review`)}
          >
            REVIEW MATCHES
          </button>
        </div>

        <div style={S.grid}>
          <div style={S.card}>
            <div style={S.cardLabel}>Match Rate</div>
            <div style={{ ...S.cardValue, color: 'var(--accent)' }}>
              {stats?.match_rate ?? '—'}%
            </div>
            <div style={{ height: '3px', background: 'var(--bg-elevated)', borderRadius: '2px', marginTop: '12px', overflow: 'hidden' }}>
              <div style={{ height: '100%', width: `${stats?.match_rate || 0}%`, background: 'var(--accent)', borderRadius: '2px', transition: 'width 0.6s ease' }} />
            </div>
          </div>
          <div style={S.card}>
            <div style={S.cardLabel}>Matched</div>
            <div style={{ ...S.cardValue, color: 'var(--green)' }}>{stats?.matched ?? '—'}</div>
          </div>
          <div style={S.card}>
            <div style={S.cardLabel}>Pending Review</div>
            <div style={{ ...S.cardValue, color: stats?.pending_review > 0 ? 'var(--accent)' : 'var(--text-muted)' }}>
              {stats?.pending_review ?? '—'}
            </div>
          </div>
          <div style={S.card}>
            <div style={S.cardLabel}>Unmatched</div>
            <div style={{ ...S.cardValue, color: stats?.unmatched > 0 ? 'var(--red)' : 'var(--text-muted)' }}>
              {stats?.unmatched ?? '—'}
            </div>
          </div>
        </div>

        <div style={S.sectionTitle}>Bank Transactions</div>
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: '2px', marginBottom: '32px' }}>
          {bankTxs.length === 0 ? (
            <div style={S.emptyState}>No transactions. Upload a CSV to get started.</div>
          ) : (
            <table style={S.table}>
              <thead>
                <tr>
                  <th style={S.th}>Date</th>
                  <th style={S.th}>Description</th>
                  <th style={S.th}>Amount</th>
                  <th style={S.th}>Status</th>
                </tr>
              </thead>
              <tbody>
                {bankTxs.map(tx => (
                  <tr key={tx.id}>
                    <td style={S.tdMono}>{tx.date}</td>
                    <td style={S.td}>{tx.description}</td>
                    <td style={{ ...S.tdMono, color: 'var(--text-primary)' }}>
                      R$ {parseFloat(tx.amount).toLocaleString('pt-BR', { minimumFractionDigits: 2 })}
                    </td>
                    <td style={S.td}><span style={S.badge(tx.status)}>{tx.status}</span></td>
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
