import { AsyncLocalStorage } from 'async_hooks'

interface RequestContext {
  requestId: string
}

const storage = new AsyncLocalStorage<RequestContext>()

export function setRequestContext(requestId: string, fn: () => void): void {
  storage.run({ requestId }, fn)
}

export function getRequestId(): string | undefined {
  return storage.getStore()?.requestId
}
