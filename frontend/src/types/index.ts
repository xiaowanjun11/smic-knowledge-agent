export interface ReasoningStep {
  tool: string
  input: string
  output: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  steps?: ReasoningStep[]
  error?: string
  timestamp: Date
}

export interface ChatResponse {
  answer: string
  steps: ReasoningStep[]
  error?: string | null
}

export interface AppSettings {
  apiKey: string
  model: string
  isBailian: boolean
}

export type ToolName = 'knowledge_retrieval' | 'sql_query' | 'text_summarize'
