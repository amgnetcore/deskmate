import { useEffect, useRef, useState } from 'react'
import { Send } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { ChatBubble, ChatBubbleAvatar, ChatBubbleMessage } from '@/components/ui/chat-bubble'
import { ChatInput } from '@/components/ui/chat-input'
import { ChatMessageList } from '@/components/ui/chat-message-list'

const ORCHESTRATOR_URL = 'http://localhost:3000'

interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
}

export default function App() {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 0,
      role: 'assistant',
      content: 'Hi! I\'m Deskmate, your IT help-desk assistant. How can I help you today?',
    },
  ])
  const [isLoading, setIsLoading] = useState(false)
  const listRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight
    }
  }, [messages, isLoading])

  // Auto-resize textarea
  const handleInput = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value)
    e.target.style.height = 'auto'
    e.target.style.height = `${Math.min(e.target.scrollHeight, 120)}px`
  }

  const handleSubmit = async () => {
    if (!input.trim() || isLoading) return

    const userMessage: Message = { id: Date.now(), role: 'user', content: input.trim() }
    setMessages((prev) => [...prev, userMessage])
    setInput('')
    if (inputRef.current) {
      inputRef.current.style.height = 'auto'
    }
    setIsLoading(true)

    try {
      const response = await fetch(`${ORCHESTRATOR_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: userMessage.content }),
      })
      const data = await response.json()
      setMessages((prev) => [
        ...prev,
        { id: Date.now(), role: 'assistant', content: data.reply ?? 'Something went wrong.' },
      ])
    } catch {
      setMessages((prev) => [
        ...prev,
        { id: Date.now(), role: 'assistant', content: 'Failed to reach the server. Please try again.' },
      ])
    } finally {
      setIsLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  return (
    <div className="flex h-screen flex-col bg-background">
      {/* Header */}
      <header className="flex items-center gap-3 border-b px-6 py-4">
        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-primary-foreground text-sm font-bold">
          D
        </div>
        <div>
          <h1 className="text-base font-semibold leading-none">Deskmate</h1>
          <p className="mt-1 text-xs text-muted-foreground">IT Help-Desk Assistant</p>
        </div>
        <span className="ml-auto flex items-center gap-1.5 text-xs text-muted-foreground">
          <span className="h-2 w-2 rounded-full bg-green-500" />
          Online
        </span>
      </header>

      {/* Messages */}
      <ChatMessageList ref={listRef} className="flex-1">
        {messages.map((msg) => (
          <ChatBubble key={msg.id} variant={msg.role === 'user' ? 'sent' : 'received'}>
            {msg.role === 'assistant' && <ChatBubbleAvatar fallback="AI" />}
            <ChatBubbleMessage variant={msg.role === 'user' ? 'sent' : 'received'}>
              {msg.content}
            </ChatBubbleMessage>
            {msg.role === 'user' && <ChatBubbleAvatar fallback="You" />}
          </ChatBubble>
        ))}

        {isLoading && (
          <ChatBubble variant="received">
            <ChatBubbleAvatar fallback="AI" />
            <ChatBubbleMessage variant="received" isLoading />
          </ChatBubble>
        )}
      </ChatMessageList>

      {/* Input */}
      <div className="border-t bg-background px-4 py-4">
        <div className="mx-auto flex max-w-3xl items-end gap-2">
          <ChatInput
            ref={inputRef}
            value={input}
            onChange={handleInput}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question or describe an issue… (Enter to send)"
            disabled={isLoading}
            className="flex-1"
          />
          <Button
            size="icon"
            onClick={handleSubmit}
            disabled={!input.trim() || isLoading}
            className="shrink-0"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
        <p className="mt-2 text-center text-xs text-muted-foreground">
          Shift+Enter for new line · Enter to send
        </p>
      </div>
    </div>
  )
}
