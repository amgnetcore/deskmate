import express, { Request, Response, NextFunction } from 'express'
import cors from 'cors'
import chatRouter from './routes/chat.route'
import debugRouter from './routes/debug.route'
import { logger, httpLoggerMiddleware } from './modules/logging'

const app = express()
const PORT = 3000

app.use(cors({ origin: '*' }))
app.use(express.json())
app.use(httpLoggerMiddleware)

app.use('/api/chat', chatRouter)
app.use('/api/debug', debugRouter)

app.get('/health', (_req, res) => {
  res.json({ status: 'ok', service: 'orchestrator' })
})

// Global JSON error handler — must have 4 params for Express to treat it as error middleware
app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  res.status(500).json({ error: err.message ?? 'Internal server error' })
})

app.listen(PORT, () => {
  logger.info({ port: PORT }, 'Orchestrator running')
})

export default app
