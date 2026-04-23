const TICKET_SERVICE_URL = process.env.TICKET_SERVICE_URL ?? 'http://ticket-service:8001'
const TICKET_API_KEY = process.env.TICKET_API_KEY ?? 'dev-key'

export interface TicketResult {
  ticket_id: string
  title: string
  description: string
  status: string
  priority: string
  score: number
}

export interface CreatedTicket {
  ticket_id: string
  title: string
  status: string
  action: 'created' | 'duplicate_found'
}

function ticketHeaders(traceId: string): Record<string, string> {
  return {
    'Content-Type': 'application/json',
    'x-api-key': TICKET_API_KEY,
    'x-request-id': traceId,
  }
}

export async function findSimilarTicket(
  description: string,
  status: string,
  traceId: string,
  threshold = 0.75,
): Promise<TicketResult | null> {
  const res = await fetch(`${TICKET_SERVICE_URL}/api/tickets/find-similar`, {
    method: 'POST',
    headers: ticketHeaders(traceId),
    body: JSON.stringify({ description, threshold, status }),
  })

  if (!res.ok) {
    throw new Error(`Ticket similarity check failed: ${res.status} ${res.statusText}`)
  }

  const body = await res.json() as { status: string; data: { match: TicketResult | null } }
  return body.data.match ?? null
}

export async function searchTickets(
  query: string,
  status: string,
  traceId: string,
  topK = 5,
): Promise<TicketResult[]> {
  const res = await fetch(`${TICKET_SERVICE_URL}/api/tickets/search`, {
    method: 'POST',
    headers: ticketHeaders(traceId),
    body: JSON.stringify({ query, top_k: topK, status }),
  })

  if (!res.ok) {
    throw new Error(`Ticket search failed: ${res.status} ${res.statusText}`)
  }

  const body = await res.json() as { status: string; data: { results: TicketResult[] } }
  return body.data.results ?? []
}

export async function createTicket(
  title: string,
  description: string,
  priority: string,
  traceId: string,
): Promise<CreatedTicket> {
  const res = await fetch(`${TICKET_SERVICE_URL}/api/tickets`, {
    method: 'POST',
    headers: ticketHeaders(traceId),
    body: JSON.stringify({ title, description, priority }),
  })

  if (!res.ok) {
    throw new Error(`Ticket creation failed: ${res.status} ${res.statusText}`)
  }

  const body = await res.json() as {
    status: string
    data: {
      action: 'created' | 'duplicate_found'
      ticket?: { ticket_id: string; title: string; status: string }
      similar_ticket?: { ticket_id: string; title: string; status: string }
    }
  }

  const source = body.data.ticket ?? body.data.similar_ticket
  return {
    ticket_id: source?.ticket_id ?? 'unknown',
    title: source?.title ?? title,
    status: source?.status ?? 'open',
    action: body.data.action,
  }
}
