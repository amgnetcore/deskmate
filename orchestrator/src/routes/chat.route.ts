import { Router } from 'express'
import { asyncHandler } from '../utils/asyncHandler'

const router = Router()

const RAG_SERVICE_URL = process.env.RAG_SERVICE_URL ?? 'http://rag-service:8000'

router.post('/', asyncHandler(async (_req, res, _next, log) => {
  const ragHealth = await fetch(`${RAG_SERVICE_URL}/health`)
  const ragStatus = await ragHealth.json()
  log.debug({ metadata: { ragStatus } }, 'RAG service health check')

  res.json({ reply: 'Placeholder response from orchestrator' })
}))

export default router
