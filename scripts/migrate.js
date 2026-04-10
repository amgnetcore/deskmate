#!/usr/bin/env node

/**
 * Migration script — ingests data/data.txt into the RAG service.
 *
 * Behaviour:
 *   1. Delete all existing Weaviate documents for the source ("handbook")
 *   2. Re-ingest data/data.txt from scratch
 *
 * Usage:
 *   npm run migrate                         (RAG on localhost:8000)
 *   RAG_URL=http://localhost:8000 npm run migrate
 */

const fs   = require('fs')
const path = require('path')

const RAG_URL  = process.env.RAG_URL  ?? 'http://localhost:8000'
const SOURCE   = process.env.SOURCE   ?? 'handbook'
const DATA_FILE = path.join(__dirname, '../data/data.txt')
const TRACE_ID  = `migrate-${Date.now()}`

function log(step, data = {}) {
  console.log(JSON.stringify({
    timestamp: new Date().toISOString(),
    service:   'migrate',
    step,
    traceId:   TRACE_ID,
    ...data,
  }))
}

async function deleteSource() {
  log('delete_start', { source: SOURCE })

  const res = await fetch(`${RAG_URL}/rag/source/${SOURCE}`, {
    method:  'DELETE',
    headers: { 'x-request-id': TRACE_ID },
  })

  // 404 means nothing existed yet — that's fine
  if (!res.ok && res.status !== 404) {
    const body = await res.text()
    throw new Error(`Delete failed (${res.status}): ${body}`)
  }

  const data = res.status === 404 ? { deleted: 0 } : await res.json()
  log('delete_complete', { source: SOURCE, deleted: data.deleted ?? 0 })
}

async function ingest(text) {
  log('ingest_start', { source: SOURCE, chars: text.length })

  const res = await fetch(`${RAG_URL}/rag/ingest`, {
    method:  'POST',
    headers: {
      'Content-Type': 'application/json',
      'x-request-id': TRACE_ID,
    },
    body: JSON.stringify({ text, source: SOURCE }),
  })

  if (!res.ok) {
    const body = await res.text()
    throw new Error(`Ingest failed (${res.status}): ${body}`)
  }

  const result = await res.json()
  log('ingest_complete', { ...result.data })
  return result
}

async function migrate() {
  log('migration_start', { ragUrl: RAG_URL, file: DATA_FILE })

  if (!fs.existsSync(DATA_FILE)) {
    throw new Error(`data.txt not found at: ${DATA_FILE}`)
  }

  const text = fs.readFileSync(DATA_FILE, 'utf-8').trim()
  if (!text) {
    throw new Error('data.txt is empty')
  }

  await deleteSource()
  await ingest(text)

  log('migration_done')
}

migrate().catch((err) => {
  console.error(JSON.stringify({
    timestamp: new Date().toISOString(),
    service:   'migrate',
    step:      'migration_failed',
    traceId:   TRACE_ID,
    error:     err.message,
  }))
  process.exit(1)
})
