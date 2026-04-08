import type { ChatResponse } from '../types'

const BASE = 'http://localhost:8000'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body.detail ?? `HTTP ${res.status}`)
  }
  return res.json() as Promise<T>
}

export async function sendChat(
  question: string,
  apiKey: string,
  model: string,
): Promise<ChatResponse> {
  return request<ChatResponse>('/chat', {
    method: 'POST',
    body: JSON.stringify({ question, api_key: apiKey || undefined, model: model || undefined }),
  })
}

export async function rebuildIndex(apiKey: string): Promise<{ message: string }> {
  return request<{ message: string }>('/rebuild-index', {
    method: 'POST',
    body: JSON.stringify({ api_key: apiKey || undefined }),
  })
}

export async function healthCheck(): Promise<{ status: string }> {
  return request<{ status: string }>('/health')
}
