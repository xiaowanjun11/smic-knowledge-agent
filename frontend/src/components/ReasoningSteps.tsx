import { useState } from 'react'
import type { ReasoningStep } from '../types'

interface Props {
  steps: ReasoningStep[]
  defaultOpen?: boolean
}

const TOOL_META: Record<string, { label: string; cls: string }> = {
  knowledge_retrieval: { label: 'RAG', cls: 'retrieval' },
  sql_query:           { label: 'SQL', cls: 'sql' },
  text_summarize:      { label: 'SUM', cls: 'summarize' },
}

function toolMeta(name: string) {
  return TOOL_META[name] ?? { label: name.slice(0, 4).toUpperCase(), cls: 'retrieval' }
}

const ChevronDown = () => (
  <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
    <path d="M3 5l4 4 4-4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
)

const SearchIcon = () => (
  <svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true" style={{ flexShrink: 0 }}>
    <circle cx="6" cy="6" r="4.5" stroke="currentColor" strokeWidth="1.5" />
    <path d="M9.5 9.5L12 12" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" />
  </svg>
)

export default function ReasoningSteps({ steps, defaultOpen = false }: Props) {
  const [open, setOpen] = useState(defaultOpen)

  if (!steps || steps.length === 0) return null

  return (
    <div className="reasoning-wrap">
      <button
        className={`reasoning-toggle${open ? ' open' : ''}`}
        onClick={() => setOpen((v) => !v)}
        aria-expanded={open}
      >
        <SearchIcon />
        <span>查看 Agent 推理过程（共 {steps.length} 步）</span>
        <span style={{ display: 'flex', gap: 4, marginLeft: 8 }}>
          {steps.map((s, i) => {
            const { label, cls } = toolMeta(s.tool)
            return <span key={i} className={`tool-badge ${cls}`}>{label}</span>
          })}
        </span>
        <span className="chevron"><ChevronDown /></span>
      </button>

      <div className={`reasoning-steps${open ? ' open' : ''}`} aria-hidden={!open}>
        <div className="step-list">
          {steps.map((step, i) => {
            const { label, cls } = toolMeta(step.tool)
            const inputStr =
              typeof step.input === 'object'
                ? JSON.stringify(step.input, null, 2)
                : String(step.input)
            return (
              <div className="step-card" key={i}>
                <div className="step-header">
                  <span className="step-num">#{i + 1}</span>
                  <span className={`tool-badge ${cls}`}>{label}</span>
                  <span style={{ fontSize: 12, color: 'var(--text-2)', fontFamily: 'var(--mono)' }}>
                    {step.tool}
                  </span>
                </div>
                <div className="step-body">
                  <div className="step-field">
                    <span className="step-key">Input</span>
                    <div className="step-val">{inputStr}</div>
                  </div>
                  <div className="step-field">
                    <span className="step-key">Output</span>
                    <div className="step-val output">{String(step.output)}</div>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
