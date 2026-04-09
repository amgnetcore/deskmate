import { Request, Response, NextFunction } from 'express'
import { Logger } from 'pino'
import { getLogger, logError } from './logger'
import type { Metadata } from './types'

type HandlerFn = (req: Request, res: Response, next: NextFunction, log: Logger) => Promise<void>

/**
 * Wraps an async route handler to:
 *  - inject a child logger already bound to the current requestId
 *  - catch any thrown error, log it with logError, and forward to next(err)
 *
 * Usage:
 *   router.post('/', asyncHandler(async (req, res, _next, log) => {
 *     log.info('handling request')
 *     res.json({ ok: true })
 *   }))
 */
export function asyncHandler(fn: HandlerFn, metadata?: Metadata) {
  return (req: Request, res: Response, next: NextFunction): void => {
    const log = getLogger(metadata)
    Promise.resolve(fn(req, res, next, log)).catch((err: unknown) => {
      logError(err, { method: req.method, route: req.originalUrl, ...metadata })
      next(err)
    })
  }
}
