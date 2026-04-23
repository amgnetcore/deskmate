import { HumanMessage } from '@langchain/core/messages'
import { CallbackHandler } from 'langfuse-langchain'
import { buildAgent } from './graph'

const LANGFUSE_ENABLED =
  !!process.env.LANGFUSE_PUBLIC_KEY && !!process.env.LANGFUSE_SECRET_KEY

function createLangfuseHandler(traceId: string): CallbackHandler | null {
  if (!LANGFUSE_ENABLED) return null
  return new CallbackHandler({
    publicKey: process.env.LANGFUSE_PUBLIC_KEY!,
    secretKey: process.env.LANGFUSE_SECRET_KEY!,
    baseUrl: process.env.LANGFUSE_BASE_URL ?? process.env.LANGFUSE_HOST ?? 'https://cloud.langfuse.com',
    sessionId: traceId,
    // Tag every trace with the service name so it's easy to filter in the UI
    tags: ['deskmate', 'orchestrator'],
  })
}

export async function runAgent(
  message: string,
  traceId: string,
): Promise<{ reply: string }> {
  const agent = buildAgent(traceId)
  const langfuse = createLangfuseHandler(traceId)

  const result = await agent.invoke(
    { messages: [new HumanMessage(message)] },
    langfuse ? { callbacks: [langfuse] } : undefined,
  )

  // Flush Langfuse events before returning so traces are not lost on short-lived requests
  if (langfuse) await langfuse.flushAsync()

  const messages = result.messages
  const lastMessage = messages[messages.length - 1]
  const reply =
    typeof lastMessage.content === 'string'
      ? lastMessage.content
      : JSON.stringify(lastMessage.content)

  return { reply }
}
