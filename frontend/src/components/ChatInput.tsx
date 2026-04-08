import { useState, useRef, useCallback, KeyboardEvent } from 'react'

interface Props {
  onSubmit: (value: string) => void
  disabled?: boolean
  initialValue?: string
}

const SEND_ICON = (
  <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
    <path d="M2 9h14M9 2l7 7-7 7" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
  </svg>
)

export default function ChatInput({ onSubmit, disabled, initialValue = '' }: Props) {
  const [value, setValue] = useState(initialValue)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  const autoResize = useCallback(() => {
    const el = textareaRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`
  }, [])

  const handleSubmit = useCallback(() => {
    const trimmed = value.trim()
    if (!trimmed || disabled) return
    onSubmit(trimmed)
    setValue('')
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto'
    }
  }, [value, disabled, onSubmit])

  const handleKey = useCallback(
    (e: KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        handleSubmit()
      }
    },
    [handleSubmit],
  )

  return (
    <div className="input-area">
      <div className="input-wrap">
        <textarea
          ref={textareaRef}
          className="chat-input"
          value={value}
          onChange={(e) => {
            setValue(e.target.value)
            autoResize()
          }}
          onKeyDown={handleKey}
          placeholder="请输入问题，例如：中芯国际2024年Q3的营收和毛利率是多少？"
          disabled={disabled}
          rows={1}
          aria-label="Chat input"
        />
        <button
          className="send-btn"
          onClick={handleSubmit}
          disabled={disabled || !value.trim()}
          aria-label="Send"
          title="Send (Enter)"
        >
          {SEND_ICON}
        </button>
      </div>
      <div className="input-hint">
        <kbd>Enter</kbd> 发送 &nbsp;·&nbsp; <kbd>Shift + Enter</kbd> 换行
        {disabled && (
          <span style={{ color: 'var(--amber)', marginLeft: 'auto' }}>
            Agent 处理中...
          </span>
        )}
      </div>
    </div>
  )
}
