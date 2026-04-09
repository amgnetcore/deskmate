export type LogLevel = 'info' | 'error' | 'warn' | 'debug'

export interface LogEntry {
  timestamp: string
  level: LogLevel
  service: 'orchestrator'
  message: string
  requestId?: string
  route?: string
  method?: string
  statusCode?: number
  durationMs?: number
  metadata?: Metadata
}

export type Metadata = Record<string, unknown>
