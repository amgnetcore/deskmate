import express from 'express'
import chatRouter from './routes/chat.route'
import debugRouter from './routes/debug.route'
import { logger, httpLoggerMiddleware } from './modules/logging'

const app = express()
const PORT = 3000

app.use(express.json())
app.use(httpLoggerMiddleware)

app.use('/api/chat', chatRouter)
app.use('/api/debug', debugRouter)

app.get('/health', (_req, res) => {
  res.json({ status: 'ok', service: 'orchestrator' })
})

app.listen(PORT, () => {
  logger.info({ port: PORT }, 'Orchestrator running')
})

export default app
