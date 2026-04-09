import { useState } from 'react'

const ORCHESTRATOR_URL = 'http://localhost:3000'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

export default function App() {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim()) return

    const userMessage: Message = { role: 'user', content: input }
    setMessages((prev) => [...prev, userMessage])
    setInput('')

    // Placeholder API call — no real logic yet
    const response = await fetch(`${ORCHESTRATOR_URL}/api/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: input }),
    })

    const data = await response.json()
    const assistantMessage: Message = { role: 'assistant', content: data.reply ?? '[no reply]' }
    setMessages((prev) => [...prev, assistantMessage])
  }

  return (
    <div>
      <h1>Deskmate</h1>

      <ul>
        {messages.map((msg, i) => (
          <li key={i}>
            <strong>{msg.role}:</strong> {msg.content}
          </li>
        ))}
      </ul>

      <form onSubmit={handleSubmit}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a message..."
        />
        <button type="submit">Send</button>
      </form>
    </div>
  )
}
