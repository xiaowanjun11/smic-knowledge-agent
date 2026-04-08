export default function ThinkingIndicator() {
  return (
    <div className="thinking">
      <div className="message-avatar assistant-avatar">🏭</div>
      <div className="thinking-content">
        <div className="thinking-row">
          <span className="message-role" style={{ fontSize: 13, fontWeight: 600 }}>SMIC Agent</span>
        </div>
        <div className="thinking-row">
          <div className="thinking-dots">
            <span /><span /><span />
          </div>
          <span className="thinking-label">正在思考...</span>
          <span className="thinking-cursor" />
        </div>
        <div className="thinking-tools">
          <span className="tool-badge retrieval">RAG</span>
          <span className="tool-badge sql">SQL</span>
          <span className="tool-badge summarize">SUM</span>
        </div>
      </div>
    </div>
  )
}
