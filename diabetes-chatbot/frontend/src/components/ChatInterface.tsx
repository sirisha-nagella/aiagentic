'use client'

import {
  useState,
  useEffect,
  useRef,
  useCallback,
  KeyboardEvent,
} from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import {
  Send,
  RotateCcw,
  Stethoscope,
  MessageCircle,
  AlertTriangle,
} from 'lucide-react'
import { clsx } from 'clsx'
import MessageBubble, { Message, Citation } from './MessageBubble'
import TypingIndicator from './TypingIndicator'
import { createSession, createWebSocket } from '@/lib/api'
import type { VitalSigns } from './VitalSignsPanel'

/* ─────────────────────────────────────────
   Types
───────────────────────────────────────── */
interface ChatInterfaceProps {
  vitals: VitalSigns | null
  onConnectionChange: (connected: boolean) => void
}

type WSState = 'idle' | 'connecting' | 'connected' | 'error' | 'closed'

interface WSMessage {
  type: 'token' | 'done' | 'error'
  content?: string
  citations?: Citation[]
  message?: string
}

/* ─────────────────────────────────────────
   Example prompts
───────────────────────────────────────── */
const EXAMPLE_PROMPTS = [
  {
    icon: '📊',
    title: 'Understand HbA1c',
    prompt: 'What does my HbA1c level mean and what is a healthy target?',
  },
  {
    icon: '🥗',
    title: 'Diet Guidance',
    prompt: 'What foods should I avoid with Type 2 diabetes?',
  },
  {
    icon: '❤️',
    title: 'Blood Pressure',
    prompt: 'How do I know if my blood pressure is well-controlled with diabetes?',
  },
]

/* ─────────────────────────────────────────
   ID generator
───────────────────────────────────────── */
let _id = 0
function nextId() {
  return `msg-${Date.now()}-${_id++}`
}

/* ─────────────────────────────────────────
   ChatInterface
───────────────────────────────────────── */
export default function ChatInterface({
  vitals,
  onConnectionChange,
}: ChatInterfaceProps) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)
  const [wsState, setWsState] = useState<WSState>('idle')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  const wsRef = useRef<WebSocket | null>(null)
  const sessionIdRef = useRef<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)
  const reconnectTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const reconnectAttemptsRef = useRef(0)
  const MAX_RECONNECT = 5

  /* ── Auto-scroll ── */
  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages, isStreaming, scrollToBottom])

  /* ── Connect WebSocket ── */
  const connect = useCallback(async () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return

    setWsState('connecting')
    onConnectionChange(false)
    setErrorMsg(null)

    try {
      // Get or reuse session
      if (!sessionIdRef.current) {
        sessionIdRef.current = await createSession()
      }

      const ws = createWebSocket(sessionIdRef.current)
      wsRef.current = ws

      ws.onopen = () => {
        setWsState('connected')
        onConnectionChange(true)
        reconnectAttemptsRef.current = 0
        setErrorMsg(null)
      }

      ws.onclose = (evt) => {
        setWsState('closed')
        onConnectionChange(false)
        if (!evt.wasClean && reconnectAttemptsRef.current < MAX_RECONNECT) {
          const delay = Math.min(
            1000 * 2 ** reconnectAttemptsRef.current,
            30_000
          )
          reconnectAttemptsRef.current++
          reconnectTimerRef.current = setTimeout(() => connect(), delay)
        }
      }

      ws.onerror = () => {
        setWsState('error')
        onConnectionChange(false)
        setErrorMsg('Connection error. Retrying…')
      }

      ws.onmessage = (evt) => {
        try {
          const data: WSMessage = JSON.parse(evt.data as string)

          if (data.type === 'token' && data.content !== undefined) {
            setMessages((prev) => {
              const last = prev[prev.length - 1]
              if (last && last.role === 'assistant' && last.id.startsWith('streaming-')) {
                return [
                  ...prev.slice(0, -1),
                  { ...last, content: last.content + data.content },
                ]
              }
              // Start new streaming message
              return [
                ...prev,
                {
                  id: 'streaming-' + nextId(),
                  role: 'assistant',
                  content: data.content ?? '',
                  timestamp: new Date(),
                },
              ]
            })
          }

          if (data.type === 'done') {
            setIsStreaming(false)
            setMessages((prev) => {
              const last = prev[prev.length - 1]
              if (last && last.role === 'assistant') {
                return [
                  ...prev.slice(0, -1),
                  {
                    ...last,
                    id: nextId(), // finalize ID
                    citations: data.citations ?? [],
                  },
                ]
              }
              return prev
            })
          }

          if (data.type === 'error') {
            setIsStreaming(false)
            setErrorMsg(data.message ?? 'An error occurred. Please try again.')
            // Remove incomplete streaming message if any
            setMessages((prev) => {
              const last = prev[prev.length - 1]
              if (last?.id.startsWith('streaming-')) {
                return prev.slice(0, -1)
              }
              return prev
            })
          }
        } catch {
          // ignore malformed frames
        }
      }
    } catch (err) {
      setWsState('error')
      onConnectionChange(false)
      setErrorMsg(
        err instanceof Error ? err.message : 'Failed to connect to the AI.'
      )
    }
  }, [onConnectionChange])

  /* ── Initial connect ── */
  useEffect(() => {
    connect()
    return () => {
      if (reconnectTimerRef.current) clearTimeout(reconnectTimerRef.current)
      wsRef.current?.close(1000, 'unmount')
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  /* ── Reconnect button ── */
  const handleReconnect = useCallback(() => {
    reconnectAttemptsRef.current = 0
    sessionIdRef.current = null
    wsRef.current?.close()
    connect()
  }, [connect])

  /* ── Send message ── */
  const sendMessage = useCallback(
    (text: string) => {
      const trimmed = text.trim()
      if (!trimmed || isStreaming) return

      if (
        !wsRef.current ||
        wsRef.current.readyState !== WebSocket.OPEN
      ) {
        setErrorMsg('Not connected. Please wait or reconnect.')
        return
      }

      // Add user message
      const userMsg: Message = {
        id: nextId(),
        role: 'user',
        content: trimmed,
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, userMsg])
      setInput('')
      setIsStreaming(true)
      setErrorMsg(null)

      // Reset textarea height
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto'
      }

      // Send over WebSocket
      wsRef.current.send(
        JSON.stringify({
          message: trimmed,
          vitals: vitals ?? null,
        })
      )
    },
    [isStreaming, vitals]
  )

  /* ── Keyboard handler ── */
  const handleKeyDown = useCallback(
    (e: KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault()
        sendMessage(input)
      }
    },
    [input, sendMessage]
  )

  /* ── Auto-resize textarea ── */
  const handleInputChange = useCallback(
    (e: React.ChangeEvent<HTMLTextAreaElement>) => {
      setInput(e.target.value)
      const el = e.target
      el.style.height = 'auto'
      el.style.height = `${Math.min(el.scrollHeight, 96)}px` // max ~3 rows
    },
    []
  )

  const canSend =
    input.trim().length > 0 &&
    !isStreaming &&
    wsState === 'connected'

  /* ─────────────────────────────────────────
     Empty state
  ───────────────────────────────────────── */
  const EmptyState = () => (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="flex flex-col items-center justify-center h-full px-8 text-center"
    >
      {/* Icon */}
      <div className="w-20 h-20 rounded-full bg-gradient-to-br from-primary/10 to-secondary/10 border-2 border-primary/20 flex items-center justify-center mb-6 shadow-glass">
        <Stethoscope size={36} className="text-primary/70" />
      </div>

      <h3 className="text-xl font-bold text-slate-700 mb-2">
        How can I help you today?
      </h3>
      <p className="text-sm text-slate-500 max-w-sm mb-8 leading-relaxed">
        Ask me about your diabetes management, vital signs, medications, or
        diet. I provide evidence-based guidance tailored to your health data.
      </p>

      {/* Example prompt cards */}
      <div className="w-full max-w-lg grid gap-3">
        {EXAMPLE_PROMPTS.map((p) => (
          <motion.button
            key={p.title}
            whileHover={{ scale: 1.02, y: -1 }}
            whileTap={{ scale: 0.98 }}
            onClick={() => sendMessage(p.prompt)}
            disabled={wsState !== 'connected'}
            className={clsx(
              'flex items-start gap-3 p-4 rounded-2xl text-left transition-all duration-200',
              'bg-white border border-medical-border shadow-card',
              'hover:border-primary/40 hover:shadow-glass',
              wsState !== 'connected' && 'opacity-50 cursor-not-allowed'
            )}
          >
            <span className="text-2xl mt-0.5">{p.icon}</span>
            <div>
              <p className="text-sm font-semibold text-slate-700">{p.title}</p>
              <p className="text-xs text-slate-500 mt-0.5 leading-relaxed">
                {p.prompt}
              </p>
            </div>
          </motion.button>
        ))}
      </div>
    </motion.div>
  )

  /* ─────────────────────────────────────────
     Render
  ───────────────────────────────────────── */
  return (
    <section className="flex-1 flex flex-col min-w-0 overflow-hidden">
      {/* ── Messages area ── */}
      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-4">
        {messages.length === 0 && !isStreaming ? (
          <EmptyState />
        ) : (
          <>
            <AnimatePresence mode="popLayout">
              {messages.map((msg, idx) => (
                <MessageBubble
                  key={msg.id}
                  message={msg}
                  isStreaming={
                    isStreaming &&
                    idx === messages.length - 1 &&
                    msg.role === 'assistant'
                  }
                />
              ))}

              {/* Typing indicator: only shown before first token arrives */}
              {isStreaming &&
                (messages.length === 0 ||
                  messages[messages.length - 1].role === 'user') && (
                  <TypingIndicator key="typing" />
                )}
            </AnimatePresence>

            {/* Error banner */}
            <AnimatePresence>
              {errorMsg && (
                <motion.div
                  key="error"
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 8 }}
                  className="flex items-center gap-3 p-4 rounded-2xl bg-red-50 border border-red-200 text-red-700 text-sm"
                >
                  <AlertTriangle size={16} className="flex-shrink-0" />
                  <span className="flex-1">{errorMsg}</span>
                  <button
                    onClick={handleReconnect}
                    className="flex items-center gap-1.5 text-xs font-semibold text-red-600 hover:text-red-800 transition-colors"
                  >
                    <RotateCcw size={12} />
                    Reconnect
                  </button>
                </motion.div>
              )}
            </AnimatePresence>
          </>
        )}
        <div ref={messagesEndRef} className="h-1" />
      </div>

      {/* ── Disclaimer ── */}
      <div className="px-6 py-1.5 bg-amber-50/80 border-t border-amber-100 text-center">
        <p className="text-[10px] text-amber-700 font-medium">
          DiabetesCare AI provides educational information only. Always consult
          your healthcare provider for medical decisions.
        </p>
      </div>

      {/* ── Input area ── */}
      <div
        className="px-6 py-4 bg-white/80 backdrop-blur-sm border-t border-medical-border"
        style={{ boxShadow: '0 -4px 24px 0 rgba(14, 165, 233, 0.07)' }}
      >
        {/* Connection status bar */}
        {wsState !== 'connected' && wsState !== 'idle' && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            className="flex items-center justify-between text-xs text-slate-500 mb-3 px-1"
          >
            <span className="flex items-center gap-1.5">
              <span
                className={clsx(
                  'w-1.5 h-1.5 rounded-full',
                  wsState === 'connecting' ? 'bg-amber-400 animate-pulse' : 'bg-red-400'
                )}
              />
              {wsState === 'connecting'
                ? 'Connecting to AI…'
                : 'Disconnected'}
            </span>
            {wsState !== 'connecting' && (
              <button
                onClick={handleReconnect}
                className="flex items-center gap-1 text-primary hover:underline font-medium"
              >
                <RotateCcw size={11} />
                Reconnect
              </button>
            )}
          </motion.div>
        )}

        {/* Input row */}
        <div className="flex items-end gap-3">
          {/* Chat icon */}
          <div className="flex-shrink-0 mb-0.5">
            <MessageCircle size={20} className="text-slate-300" />
          </div>

          {/* Textarea */}
          <div className="flex-1 relative">
            <textarea
              ref={textareaRef}
              rows={1}
              value={input}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              disabled={isStreaming || wsState !== 'connected'}
              placeholder={
                wsState === 'connected'
                  ? 'Ask about your diabetes, medications, diet, or test results…'
                  : wsState === 'connecting'
                  ? 'Connecting…'
                  : 'Reconnect to start chatting'
              }
              className={clsx(
                'w-full px-4 py-3 rounded-2xl border text-sm leading-relaxed no-resize',
                'bg-white placeholder:text-slate-300 text-slate-700',
                'focus:ring-2 focus:ring-primary/25 focus:border-primary',
                'transition-all duration-200',
                isStreaming || wsState !== 'connected'
                  ? 'border-slate-200 opacity-70 cursor-not-allowed'
                  : 'border-medical-border hover:border-primary/40'
              )}
              style={{ minHeight: '46px', maxHeight: '96px' }}
            />

            {/* Character counter */}
            {input.length > 200 && (
              <span
                className={clsx(
                  'absolute bottom-2 right-3 text-[10px] font-medium select-none',
                  input.length > 1000 ? 'text-red-400' : 'text-slate-400'
                )}
              >
                {input.length}/2000
              </span>
            )}
          </div>

          {/* Send button */}
          <motion.button
            onClick={() => sendMessage(input)}
            disabled={!canSend}
            whileHover={canSend ? { scale: 1.05 } : {}}
            whileTap={canSend ? { scale: 0.94 } : {}}
            className={clsx(
              'flex-shrink-0 flex items-center justify-center w-11 h-11 rounded-2xl transition-all duration-200 shadow-md',
              canSend
                ? 'bg-gradient-to-br from-primary to-primary-dark text-white hover:shadow-glass-md'
                : 'bg-slate-100 text-slate-300 cursor-not-allowed shadow-none'
            )}
          >
            <Send size={18} />
          </motion.button>
        </div>

        {/* Hint */}
        <p className="text-[10px] text-slate-400 mt-2 text-center select-none">
          Press <kbd className="px-1 py-0.5 bg-slate-100 rounded text-[10px] font-mono">Enter</kbd> to send &nbsp;·&nbsp;
          <kbd className="px-1 py-0.5 bg-slate-100 rounded text-[10px] font-mono">Shift+Enter</kbd> for new line
        </p>
      </div>
    </section>
  )
}
