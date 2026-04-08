import { useEffect, useRef } from 'react'
import ChatMessage from './ChatMessage'
import ThinkingIndicator from './ThinkingIndicator'
import type { Message } from '../types'

interface Props {
  messages: Message[]
  isLoading: boolean
}

function WelcomeScreen() {
  return (
    <div className="welcome">
      <div className="welcome-title">
        <span>🏭</span>
        <span>中芯国际企业知识库 Agent</span>
      </div>
      <div className="welcome-sub">
        基于 RAG + LangChain ReAct | 支持研报检索 · 财务查询 · 文本总结
      </div>
      <div className="welcome-features">
        {[
          { dot: 'var(--green)',  label: 'FAISS 向量检索' },
          { dot: 'var(--blue)',   label: 'SQLite 财务数据' },
          { dot: 'var(--purple)', label: 'ReAct 推理链' },
          { dot: 'var(--orange)', label: '9份研报 + 年报' },
        ].map(({ dot, label }) => (
          <div className="feature-chip" key={label}>
            <span className="dot" style={{ background: dot }} />
            {label}
          </div>
        ))}
      </div>
    </div>
  )
}

export default function ChatArea({ messages, isLoading }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  return (
    <div className="chat-area">
      <WelcomeScreen />
      {messages.map((msg, i) => (
        <ChatMessage
          key={msg.id}
          message={msg}
          isLatest={i === messages.length - 1}
        />
      ))}
      {isLoading && <ThinkingIndicator />}
      <div ref={bottomRef} />
    </div>
  )
}
