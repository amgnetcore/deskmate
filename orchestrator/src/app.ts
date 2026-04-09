import express from 'express'
import chatRouter from './routes/chat.route'
import debugRouter from './routes/debug.route'

const app = express()
const PORT = 3000

app.use(express.json())

app.use('/api/chat', chatRouter)
app.use('/api/debug', debugRouter)

app.get('/health', (_req, res) => {
  res.json({ status: 'ok', service: 'orchestrator' })
})

app.listen(PORT, () => {
  console.log(`Orchestrator running on port ${PORT}`)
})

export default app
