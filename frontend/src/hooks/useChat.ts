import { useState, useCallback } from 'react'
import { sendChat } from '../lib/api'
import type { Message, AppSettings } from '../types'

function uid() {
  return Math.random().toString(36).slice(2)
}

export function useChat(settings: AppSettings) {
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const submit = useCallback(
    async (question: string) => {
      if (!question.trim() || isLoading) return

      const userMsg: Message = {
        id: uid(),
        role: 'user',
        content: question.trim(),
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, userMsg])
      setIsLoading(true)
      setError(null)

      try {
        const result = await sendChat(question.trim(), settings.apiKey, settings.model)

        const assistantMsg: Message = {
          id: uid(),
          role: 'assistant',
          content: result.error ? `执行出错：${result.error}` : result.answer,
          steps: result.steps,
          error: result.error ?? undefined,
          timestamp: new Date(),
        }

        setMessages((prev) => [...prev, assistantMsg])
      } catch (err) {
        const msg = err instanceof Error ? err.message : '请求失败'
        setError(msg)

        setMessages((prev) => [
          ...prev,
          {
            id: uid(),
            role: 'assistant',
            content: '',
            error: msg,
            timestamp: new Date(),
          },
        ])
      } finally {
        setIsLoading(false)
      }
    },
    [isLoading, settings],
  )

  const clearHistory = useCallback(() => {
    setMessages([])
    setError(null)
  }, [])

  return { messages, isLoading, error, submit, clearHistory }
}
