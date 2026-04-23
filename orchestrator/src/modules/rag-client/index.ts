const RAG_SERVICE_URL = process.env.RAG_SERVICE_URL ?? 'http://rag-service:8000'

export interface RagResult {
  title: string
  content: string
  category: string
  intent_type: string
  keywords: string[]
  source: string
  score: number
}

export async function queryRAG(
  query: string,
  traceId: string,
  topK = 5,
): Promise<RagResult[]> {
  const res = await fetch(`${RAG_SERVICE_URL}/rag/query`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-request-id': traceId,
    },
    body: JSON.stringify({ query, top_k: topK }),
  })

  if (!res.ok) {
    throw new Error(`RAG query failed: ${res.status} ${res.statusText}`)
  }

  const body = await res.json() as { status: string; data: { results: RagResult[] } }
  return body.data.results ?? []
}
