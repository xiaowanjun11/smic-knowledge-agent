import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import ReasoningSteps from './ReasoningSteps'
import type { Message } from '../types'

interface Props {
  message: Message
  isLatest?: boolean
}

function formatTime(date: Date) {
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

export default function ChatMessage({ message, isLatest }: Props) {
  const isUser = message.role === 'user'

  return (
    <div className={`message-row ${message.role}`}>
      <div className={`message-avatar ${isUser ? 'user-avatar' : 'assistant-avatar'}`}>
        {isUser ? '👤' : '🏭'}
      </div>

      <div className="message-body">
        <div className="message-meta">
          <span className="message-role">
            {isUser ? '你' : 'SMIC Agent'}
          </span>
          <span className="message-time">{formatTime(message.timestamp)}</span>
        </div>

        {message.error ? (
          <div className="message-error">
            <strong>错误：</strong>{message.error}
          </div>
        ) : (
          <div className={`message-text${isUser ? ' user-text' : ''}`}>
            {isUser ? (
              message.content
            ) : (
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown>
            )}
          </div>
        )}

        {!isUser && message.steps && message.steps.length > 0 && (
          <ReasoningSteps steps={message.steps} defaultOpen={isLatest} />
        )}
      </div>
    </div>
  )
}
