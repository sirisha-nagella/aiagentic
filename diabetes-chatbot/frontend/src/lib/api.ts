const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
const WS_BASE =
  process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000'

/**
 * Create a new chat session and return the session_id.
 */
export async function createSession(): Promise<string> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
  })
  if (!res.ok) {
    throw new Error(`Failed to create session: ${res.status} ${res.statusText}`)
  }
  const data = await res.json()
  return data.session_id as string
}

/**
 * Open a WebSocket connection for the given session.
 */
export function createWebSocket(sessionId: string): WebSocket {
  return new WebSocket(`${WS_BASE}/ws/chat/${sessionId}`)
}

export interface HealthStatus {
  status: string
  rag_populated: boolean
  documents_count: number
}

/**
 * Check the backend health endpoint.
 */
export async function checkHealth(): Promise<HealthStatus> {
  const res = await fetch(`${API_BASE}/api/health`)
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.status}`)
  }
  return res.json() as Promise<HealthStatus>
}
