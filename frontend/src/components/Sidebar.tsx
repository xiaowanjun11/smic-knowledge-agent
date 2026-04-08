import { useState, useEffect } from 'react'
import { healthCheck, rebuildIndex } from '../lib/api'
import type { AppSettings } from '../types'

interface Props {
  settings: AppSettings
  onSettingsChange: (s: AppSettings) => void
  onExampleSelect: (q: string) => void
  onClearHistory: () => void
}

const BAILIAN_MODELS = ['qwen-plus', 'qwen-turbo', 'qwen-max', 'qwen-long']
const OPENAI_MODELS  = ['gpt-4o-mini', 'gpt-4o', 'gpt-3.5-turbo']

const EXAMPLE_QUESTIONS = [
  '中芯国际2024年全年营收是多少？',
  '分析中芯国际近几个季度的毛利率变化趋势',
  '中芯国际各地区收入占比如何？',
  '28nm及以下先进制程的收入占比变化？',
  '分析中芯国际的产能利用率趋势',
  '消费电子市场对中芯国际的收入贡献如何？',
  '综合分析中芯国际2024年的经营状况',
]

const TOOLS = [
  { cls: 'retrieval', label: 'RAG',  name: 'knowledge_retrieval', desc: '语义检索研报 & 年报 PDF' },
  { cls: 'sql',       label: 'SQL',  name: 'sql_query',           desc: '查询财务结构化数据库' },
  { cls: 'summarize', label: 'SUM',  name: 'text_summarize',      desc: '对长文本进行摘要提取' },
]

type ServerStatus = 'online' | 'offline' | 'checking'

export default function Sidebar({ settings, onSettingsChange, onExampleSelect, onClearHistory }: Props) {
  const [serverStatus, setServerStatus] = useState<ServerStatus>('checking')
  const [rebuilding, setRebuilding] = useState(false)
  const [rebuildMsg, setRebuildMsg] = useState('')

  const models = settings.isBailian ? BAILIAN_MODELS : OPENAI_MODELS

  useEffect(() => {
    let cancelled = false
    const check = async () => {
      try {
        await healthCheck()
        if (!cancelled) setServerStatus('online')
      } catch {
        if (!cancelled) setServerStatus('offline')
      }
    }
    check()
    const t = setInterval(check, 15_000)
    return () => { cancelled = true; clearInterval(t) }
  }, [])

  function update<K extends keyof AppSettings>(key: K, value: AppSettings[K]) {
    const next = { ...settings, [key]: value }
    // Reset model when backend type changes
    if (key === 'isBailian') {
      next.model = (value as boolean) ? BAILIAN_MODELS[0] : OPENAI_MODELS[0]
    }
    onSettingsChange(next)
  }

  async function handleRebuild() {
    setRebuilding(true)
    setRebuildMsg('')
    try {
      const res = await rebuildIndex(settings.apiKey)
      setRebuildMsg(res.message)
    } catch (e) {
      setRebuildMsg(e instanceof Error ? e.message : '重建失败')
    } finally {
      setRebuilding(false)
    }
  }

  return (
    <aside className="sidebar">
      {/* ── Logo / header ── */}
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <div className="logo-mark">🏭</div>
          <div>
            <div className="logo-text">SMIC Agent</div>
            <div className="logo-sub">中芯国际知识库</div>
          </div>
        </div>
        <div className="status-row" style={{ marginTop: 10 }}>
          <span className={`status-dot${serverStatus === 'offline' ? ' offline' : serverStatus === 'checking' ? ' checking' : ''}`} />
          <span>
            {serverStatus === 'online'
              ? 'API SERVER ONLINE'
              : serverStatus === 'offline'
              ? 'API SERVER OFFLINE'
              : 'CONNECTING...'}
          </span>
        </div>
      </div>

      <div className="sidebar-body">
        {/* ── API config ── */}
        <div className="sidebar-section">
          <div className="section-label">⚙️ 配置</div>

          <div className="field-group">
            <label className="field-label">API Key</label>
            <input
              type="password"
              className="field-input"
              value={settings.apiKey}
              onChange={(e) => update('apiKey', e.target.value)}
              placeholder="sk-... 或 百炼 API Key"
              spellCheck={false}
              autoComplete="off"
            />
          </div>

          <div className="field-group">
            <label className="field-label">API 类型</label>
            <div style={{ display: 'flex', gap: 6 }}>
              {[
                { label: '阿里云百炼', val: true },
                { label: 'OpenAI',    val: false },
              ].map(({ label, val }) => (
                <button
                  key={String(val)}
                  className="action-btn secondary"
                  style={
                    settings.isBailian === val
                      ? { borderColor: 'rgba(245,160,51,0.5)', color: 'var(--orange-2)', background: 'rgba(245,160,51,0.12)', flex: 1, fontWeight: 600 }
                      : { flex: 1 }
                  }
                  onClick={() => update('isBailian', val)}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          <div className="field-group">
            <label className="field-label">对话模型</label>
            <select
              className="field-input field-select"
              value={settings.model}
              onChange={(e) => update('model', e.target.value)}
            >
              {models.map((m) => (
                <option key={m} value={m}>{m}</option>
              ))}
            </select>
          </div>
        </div>

        {/* ── Tools ── */}
        <div className="sidebar-section">
          <div className="section-label">🔧 可用工具</div>
          <div className="tool-list">
            {TOOLS.map(({ cls, label, name, desc }) => (
              <div className="tool-item" key={name}>
                <span className={`tool-badge ${cls}`}>{label}</span>
                <div>
                  <div style={{ fontSize: 11, color: 'var(--text)', marginBottom: 2, fontWeight: 500 }}>
                    {name}
                  </div>
                  <div className="tool-desc">{desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* ── Example questions ── */}
        <div className="sidebar-section" style={{ borderBottom: 'none' }}>
          <div className="section-label">💡 示例问题</div>
          <div className="example-list">
            {EXAMPLE_QUESTIONS.map((q) => (
              <button
                key={q}
                className="example-btn"
                onClick={() => onExampleSelect(q)}
              >
                {q}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* ── Footer actions ── */}
      <div className="sidebar-footer">
        {rebuildMsg && (
          <div
            style={{
              fontSize: 11,
              color: rebuildMsg.includes('失败') || rebuildMsg.includes('Error')
                ? 'var(--red)'
                : 'var(--green)',
              padding: '4px 0',
              letterSpacing: '0.3px',
            }}
          >
            {rebuildMsg}
          </div>
        )}
        <button
          className="action-btn secondary"
          onClick={handleRebuild}
          disabled={rebuilding}
          title="重新从 PDF 构建 FAISS 向量索引"
        >
          {rebuilding ? <span className="spinner" /> : (
            <svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true">
              <path d="M12 7A5 5 0 1 1 7 2M7 2l3 3M7 2V0" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          )}
          {rebuilding ? '重建中...' : '重建向量索引'}
        </button>

        <button
          className="action-btn danger"
          onClick={onClearHistory}
          title="清空当前对话历史"
        >
          <svg width="13" height="13" viewBox="0 0 14 14" fill="none" aria-hidden="true">
            <path d="M2 4h10M5 4V2h4v2M11 4l-1 8H4L3 4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
          </svg>
          清空对话历史
        </button>
      </div>
    </aside>
  )
}
