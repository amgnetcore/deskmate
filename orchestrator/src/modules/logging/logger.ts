import pino, { Logger } from 'pino'
import { getRequestId } from './requestContext'
import type { Metadata } from './types'

const isDev = process.env.NODE_ENV !== 'production'

const transport = isDev
  ? { target: 'pino-pretty', options: { colorize: true, translateTime: 'SYS:standard', ignore: 'pid,hostname' } }
  : undefined

export const logger: Logger = pino({
  level: process.env.LOG_LEVEL ?? 'info',
  transport,
  base: { service: 'orchestrator' },
  timestamp: pino.stdTimeFunctions.isoTime,
  // Redact sensitive fields from all log output
  redact: {
    paths: ['req.headers.authorization', 'req.headers.cookie', 'metadata.password', 'metadata.token'],
    censor: '[REDACTED]',
  },
})

/**
 * Returns a child logger bound to the current requestId from AsyncLocalStorage.
 * Use this inside route handlers and service functions.
 */
export function getLogger(metadata?: Metadata): Logger {
  const requestId = getRequestId()
  return requestId
    ? logger.child({ requestId, ...metadata })
    : logger.child({ ...metadata })
}

/**
 * Logs an error with stack trace, requestId, and optional metadata.
 */
export function logError(error: unknown, metadata?: Metadata): void {
  const requestId = getRequestId()
  const err = error instanceof Error ? error : new Error(String(error))

  logger.error({
    requestId,
    err: { message: err.message, stack: err.stack, name: err.name },
    metadata,
  }, err.message)
}
