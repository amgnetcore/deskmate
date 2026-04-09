import { Request, Response, NextFunction } from 'express'
import { Logger } from 'pino'
import { getLogger, logError } from '../modules/logging'
import type { Metadata } from '../modules/logging'

type HandlerFn = (req: Request, res: Response, next: NextFunction, log: Logger) => Promise<void>

/**
 * Wraps an async route handler to:
 *  - inject a child logger already bound to the current requestId
 *  - catch any thrown error, log it, and forward to next(err)
 *
 * Auth and RBAC are NOT handled here — use authenticate/authorize middleware
 * in the route definition instead:
 *
 *   router.post('/admin', authenticate, authorize('admin'), asyncHandler(...))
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
