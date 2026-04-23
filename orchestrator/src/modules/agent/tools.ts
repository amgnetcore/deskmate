import { DynamicStructuredTool } from '@langchain/core/tools'
import { z } from 'zod'
import { queryRAG } from '../rag-client'
import { createTicket, findSimilarTicket } from '../ticket-client'

export function buildTools(traceId: string) {
  const searchKnowledgeBase = new DynamicStructuredTool({
    name: 'search_knowledge_base',
    description:
      'Search the IT knowledge base for articles, guides, and solutions. ' +
      'Always call this first before considering any ticket operations.',
    schema: z.object({
      query: z.string().describe('The user question or problem description to search for'),
    }),
    func: async ({ query }) => {
      const results = await queryRAG(query, traceId)
      if (results.length === 0) {
        return 'No knowledge base articles found for this query.'
      }
      return results
        .map((r, i) => `[${i + 1}] ${r.title} (score: ${r.score})\n${r.content}`)
        .join('\n\n---\n\n')
    },
  })

  const searchOpenTickets = new DynamicStructuredTool({
    name: 'search_open_tickets',
    description:
      'Search for existing OPEN tickets that match the user\'s reported issue. ' +
      'Call this when the user describes a bug, error, or broken feature ' +
      'and the knowledge base did not resolve it.',
    schema: z.object({
      description: z
        .string()
        .describe('A description of the issue to search for in open tickets'),
    }),
    func: async ({ description }) => {
      // Uses cosine similarity (near_vector) with absolute threshold — not relative hybrid scores
      const match = await findSimilarTicket(description, 'open', traceId)
      if (!match) {
        return 'No open tickets found matching this issue.'
      }
      return `Ticket #${match.ticket_id} — "${match.title}" [status: ${match.status}] (score: ${match.score})`
    },
  })

  const createNewTicket = new DynamicStructuredTool({
    name: 'create_ticket',
    description:
      'Create a new support ticket for the user\'s issue. ' +
      'Only call this after searching open tickets and confirming no similar ticket exists.',
    schema: z.object({
      title: z.string().describe('Short, clear title for the ticket (max 200 chars)'),
      description: z
        .string()
        .describe('Detailed description of the issue including context and impact'),
      priority: z
        .enum(['low', 'medium', 'high', 'critical'])
        .describe('Priority based on user impact'),
    }),
    func: async ({ title, description, priority }) => {
      const ticket = await createTicket(title, description, priority, traceId)
      if (ticket.action === 'duplicate_found') {
        return `A similar ticket already exists: #${ticket.ticket_id} — "${ticket.title}" [status: ${ticket.status}]`
      }
      return `New ticket created: #${ticket.ticket_id} — "${ticket.title}" [status: ${ticket.status}]`
    },
  })

  return [searchKnowledgeBase, searchOpenTickets, createNewTicket]
}
