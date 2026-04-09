import { Request, Response, NextFunction } from 'express'
import { v4 as uuidv4 } from 'uuid'
import { setRequestContext } from './requestContext'
import { logger } from './logger'

export function httpLoggerMiddleware(req: Request, res: Response, next: NextFunction): void {
  const requestId = uuidv4()
  const startTime = Date.now()

  // Expose requestId to the caller
  res.setHeader('x-request-id', requestId)

  // Run the rest of the request inside the AsyncLocalStorage context
  setRequestContext(requestId, () => {
    const reqLogger = logger.child({ requestId })

    reqLogger.info({
      method: req.method,
      route: req.originalUrl,
      metadata: { userAgent: req.headers['user-agent'] },
    }, 'incoming request')

    res.on('finish', () => {
      const durationMs = Date.now() - startTime

      reqLogger.info({
        method: req.method,
        route: req.originalUrl,
        statusCode: res.statusCode,
        durationMs,
      }, 'request completed')
    })

    next()
  })
}
