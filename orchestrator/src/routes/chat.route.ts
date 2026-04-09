import { Router, Request, Response } from 'express'

const router = Router()

const RAG_SERVICE_URL = process.env.RAG_SERVICE_URL ?? 'http://rag-service:8000'

router.post('/', async (_req: Request, res: Response) => {
  // Placeholder: ping RAG service health before responding
  try {
    const ragHealth = await fetch(`${RAG_SERVICE_URL}/health`)
    const ragStatus = await ragHealth.json()
    console.log('RAG service health:', ragStatus)
  } catch (err) {
    console.warn('RAG service unreachable:', err)
  }

  res.json({ reply: 'Placeholder response from orchestrator' })
})

export default router
