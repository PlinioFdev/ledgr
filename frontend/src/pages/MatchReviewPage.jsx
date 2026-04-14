import { useParams, useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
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
  sectionTitle: { fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.15em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '16px' },
  matchCard: (selected) => ({
    background: selected ? 'var(--bg-elevated)' : 'var(--bg-surface)',
    border: `1px solid ${selected ? 'var(--accent)' : 'var(--border)'}`,
    borderRadius: '2px',
    padding: '20px 24px',
    marginBottom: '12px',
    cursor: 'pointer',
    transition: 'all 0.15s',
  }),
  matchGrid: {
    display: 'grid',
    gridTemplateColumns: '1fr auto 1fr',
    gap: '16px',
    alignItems: 'center',
  },
  txBox: {
    background: 'var(--bg-base)',
    border: '1px solid var(--border)',
    borderRadius: '2px',
    padding: '16px',
  },
  txLabel: { fontFamily: 'DM Mono, monospace', fontSize: '9px', letterSpacing: '0.15em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '8px' },
  txAmount: { fontFamily: 'Instrument Serif, serif', fontSize: '22px', color: 'var(--text-primary)', marginBottom: '4px' },
  txDesc: { fontFamily: 'DM Sans, sans-serif', fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '4px' },
  txDate: { fontFamily: 'DM Mono, monospace', fontSize: '10px', color: 'var(--text-muted)' },
  connector: { textAlign: 'center' },
  score: (val) => ({
    fontFamily: 'Instrument Serif, serif',
    fontSize: '28px',
    color: val >= 80 ? '#4caf7d' : val >= 60 ? '#c9a84c' : '#e05555',
    lineHeight: 1,
  }),
  scoreLabel: { fontFamily: 'DM Mono, monospace', fontSize: '9px', letterSpacing: '0.1em', color: 'var(--text-muted)', textTransform: 'uppercase', marginTop: '4px' },
  explainPanel: {
    background: 'var(--bg-base)',
    border: '1px solid var(--border)',
    borderRadius: '2px',
    padding: '16px',
    marginTop: '12px',
  },
  explainTitle: { fontFamily: 'DM Mono, monospace', fontSize: '9px', letterSpacing: '0.15em', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '12px' },
  explainRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' },
  explainKey: { fontFamily: 'DM Mono, monospace', fontSize: '11px', color: 'var(--text-secondary)' },
  explainVal: { fontFamily: 'DM Mono, monospace', fontSize: '11px', color: 'var(--accent)' },
  actionRow: { display: 'flex', gap: '8px', marginTop: '16px' },
  btnGhost: {
    background: 'transparent', color: 'var(--text-secondary)', border: '1px solid var(--border)',
    borderRadius: '2px', padding: '9px 16px', fontFamily: 'DM Mono, monospace',
    fontSize: '10px', letterSpacing: '0.1em', cursor: 'pointer',
  },
  emptyState: { textAlign: 'center', padding: '80px 0', color: 'var(--text-muted)', fontFamily: 'DM Mono, monospace', fontSize: '11px', letterSpacing: '0.1em' },
  badge: (status) => {
    const map = {
      AUTO_MATCHED: { bg: 'rgba(76,175,125,0.15)', color: '#4caf7d' },
      MANUALLY_MATCHED: { bg: 'rgba(85,136,204,0.15)', color: '#5588cc' },
      PENDING_REVIEW: { bg: 'rgba(201,168,76,0.15)', color: '#c9a84c' },
      REJECTED: { bg: 'rgba(224,85,85,0.12)', color: '#e05555' },
    }
    const c = map[status] || map.PENDING_REVIEW
    return { display: 'inline-block', padding: '3px 10px', borderRadius: '2px', fontFamily: 'DM Mono, monospace', fontSize: '10px', letterSpacing: '0.1em', background: c.bg, color: c.color }
  },
}

function formatAmount(val) {
  return `R$ ${parseFloat(val).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
}

function ExplainPanel({ matchId }) {
  const { data } = useQuery({
    queryKey: ['explain', matchId],
    queryFn: () => api.get(`/organizations/${ORG}/matches/${matchId}/explain/`).then(r => r.data),
  })
  if (!data) return null
  const scoreKeys = Object.entries(data.score_detail || {}).filter(([k]) => k !== 'raw_similarity')
  return (
    <div style={S.explainPanel}>
      <div style={S.explainTitle}>Why LEDGR suggested this match</div>
      {scoreKeys.map(([key, val]) => (
        <div key={key} style={S.explainRow}>
          <span style={S.explainKey}>{key.replace(/_/g, ' ')}</span>
          <span style={S.explainVal}>+{val} pts</span>
        </div>
      ))}
      {data.score_detail?.raw_similarity !== undefined && (
        <div style={S.explainRow}>
          <span style={S.explainKey}>description similarity</span>
          <span style={{ ...S.explainVal, color: 'var(--text-secondary)' }}>
            {Math.round(data.score_detail.raw_similarity)}%
          </span>
        </div>
      )}
      <div style={{ borderTop: '1px solid var(--border)', marginTop: '8px', paddingTop: '8px', ...S.explainRow }}>
        <span style={{ ...S.explainKey, color: 'var(--text-primary)' }}>total confidence</span>
        <span style={{ fontFamily: 'Instrument Serif', fontSize: '18px', color: 'var(--accent)' }}>
          {data.confidence}
        </span>
      </div>
    </div>
  )
}

export default function MatchReviewPage() {
  const { sessionId } = useParams()
  const navigate = useNavigate()
  const { logout, user } = useAuth()
  const [selected, setSelected] = useState(null)
  const [showExplain, setShowExplain] = useState({})

  const { data: session } = useQuery({
    queryKey: ['session', sessionId],
    queryFn: () => api.get(`/organizations/${ORG}/sessions/${sessionId}/`).then(r => r.data),
  })

  const { data: matches = [] } = useQuery({
    queryKey: ['matches', sessionId],
    queryFn: () => api.get(`/organizations/${ORG}/sessions/${sessionId}/matches/`).then(r => Array.isArray(r.data) ? r.data : r.data.results || []),
  })

  const toggleExplain = (id) => setShowExplain(p => ({ ...p, [id]: !p[id] }))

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
        <div style={S.back} onClick={() => navigate(`/sessions/${sessionId}`)}>← Back to session</div>
        <div style={S.title}>Match Review</div>
        <div style={S.subtitle}>{session?.name} · {matches.length} matches</div>

        {matches.length === 0 ? (
          <div style={S.emptyState}>No matches yet. Run matching from the session page first.</div>
        ) : (
          <>
            <div style={S.sectionTitle}>Matched Pairs</div>
            {matches.map(match => (
              <div
                key={match.id}
                style={S.matchCard(selected === match.id)}
                onClick={() => setSelected(selected === match.id ? null : match.id)}
              >
                <div style={S.matchGrid}>
                  <div style={S.txBox}>
                    <div style={S.txLabel}>Bank</div>
                    <div style={S.txAmount}>{formatAmount(match.bank_tx?.amount)}</div>
                    <div style={S.txDesc}>{match.bank_tx?.description}</div>
                    <div style={S.txDate}>{match.bank_tx?.date}</div>
                  </div>
                  <div style={S.connector}>
                    <div style={S.score(parseFloat(match.confidence))}>
                      {Math.round(parseFloat(match.confidence))}
                    </div>
                    <div style={S.scoreLabel}>confidence</div>
                    <div style={{ marginTop: '8px' }}>
                      <span style={S.badge(match.status)}>{match.status}</span>
                    </div>
                  </div>
                  <div style={S.txBox}>
                    <div style={S.txLabel}>Book</div>
                    <div style={S.txAmount}>{formatAmount(match.book_tx?.amount)}</div>
                    <div style={S.txDesc}>{match.book_tx?.description}</div>
                    <div style={S.txDate}>{match.book_tx?.date}</div>
                  </div>
                </div>
                {selected === match.id && (
                  <div>
                    <div style={S.actionRow}>
                      <button
                        style={S.btnGhost}
                        onClick={(e) => { e.stopPropagation(); toggleExplain(match.id) }}
                      >
                        {showExplain[match.id] ? 'Hide explanation' : 'Why this match?'}
                      </button>
                    </div>
                    {showExplain[match.id] && <ExplainPanel matchId={match.id} />}
                  </div>
                )}
              </div>
            ))}
          </>
        )}
      </div>
    </div>
  )
}
