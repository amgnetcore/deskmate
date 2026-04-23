import { Router } from 'express'
import { asyncHandler } from '../utils/asyncHandler'
import { runAgent } from '../modules/agent'
import { getRequestId } from '../modules/logging/requestContext'

const router = Router()

router.post('/', asyncHandler(async (req, res, _next, log) => {
  const { message } = req.body as { message?: string }

  if (!message || typeof message !== 'string' || !message.trim()) {
    res.status(400).json({ error: 'message is required and must be a non-empty string' })
    return
  }

  const traceId = getRequestId() ?? 'no-trace'
  log.info({ metadata: { message: message.slice(0, 100) } }, 'Agent invocation start')

  const { reply } = await runAgent(message.trim(), traceId)

  log.info({ metadata: { replyLength: reply.length } }, 'Agent invocation complete')
  res.json({ reply })
}))

export default router
