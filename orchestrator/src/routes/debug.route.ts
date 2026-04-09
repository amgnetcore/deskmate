import { Router, Request, Response } from 'express'

const router = Router()

router.post('/', (_req: Request, res: Response) => {
  res.json({ debug: true, message: 'Placeholder debug response' })
})

export default router
