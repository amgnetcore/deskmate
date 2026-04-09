import { Router, Request, Response } from 'express'
import { getLogger, logError } from '../modules/logging'

const router = Router()

const RAG_SERVICE_URL = process.env.RAG_SERVICE_URL ?? 'http://rag-service:8000'

router.post('/', async (_req: Request, res: Response) => {
  const log = getLogger({ route: '/api/chat' })

  try {
    const ragHealth = await fetch(`${RAG_SERVICE_URL}/health`)
    const ragStatus = await ragHealth.json()
    log.debug({ metadata: { ragStatus } }, 'RAG service health check')
  } catch (err) {
    logError(err, { context: 'RAG health check', url: RAG_SERVICE_URL })
  }

  res.json({ reply: 'Placeholder response from orchestrator' })
})

export default router
