import { useState, useCallback } from 'react'
import Sidebar from './components/Sidebar'
import ChatArea from './components/ChatArea'
import ChatInput from './components/ChatInput'
import { useChat } from './hooks/useChat'
import type { AppSettings } from './types'

const DEFAULT_SETTINGS: AppSettings = {
  apiKey:    '',
  model:     'qwen-plus',
  isBailian: true,
}

export default function App() {
  const [settings, setSettings] = useState<AppSettings>(DEFAULT_SETTINGS)
  const [pendingQuestion, setPendingQuestion] = useState('')
  const { messages, isLoading, submit, clearHistory } = useChat(settings)

  const handleExampleSelect = useCallback((q: string) => {
    setPendingQuestion(q)
  }, [])

  const handleSubmit = useCallback(
    (question: string) => {
      setPendingQuestion('')
      submit(question)
    },
    [submit],
  )

  return (
    <div className="layout">
      <Sidebar
        settings={settings}
        onSettingsChange={setSettings}
        onExampleSelect={handleExampleSelect}
        onClearHistory={clearHistory}
      />

      <div className="main">
        {/* Header */}
        <header className="header">
          <span className="header-title">中芯国际 · 企业知识库</span>
          <span className="header-sep" />
          <span className="header-sub">RAG + ReAct Agent</span>
          <div className="header-right">
            <span className="tag amber">{settings.model || '未配置'}</span>
            <span className="tag green">FAISS</span>
            <span className="tag blue">SQLite</span>
          </div>
        </header>

        {/* Messages */}
        <ChatArea messages={messages} isLoading={isLoading} />

        {/* Input */}
        <ChatInput
          key={pendingQuestion}
          onSubmit={handleSubmit}
          disabled={isLoading}
          initialValue={pendingQuestion}
        />
      </div>
    </div>
  )
}
