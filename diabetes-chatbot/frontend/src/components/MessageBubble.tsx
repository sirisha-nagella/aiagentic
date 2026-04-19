'use client'

import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Bot, ChevronDown, ChevronUp, BookOpen, ExternalLink } from 'lucide-react'
import { clsx } from 'clsx'

/* ─────────────────────────────────────────
   Types
───────────────────────────────────────── */
export interface Citation {
  title: string
  authors: string
  year: string
  pmid: string
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  citations?: Citation[]
  timestamp: Date
}

/* ─────────────────────────────────────────
   Markdown-like content renderer
───────────────────────────────────────── */
function renderContent(text: string) {
  const lines = text.split('\n')
  const elements: React.ReactNode[] = []
  let listItems: string[] = []
  let key = 0

  const flushList = () => {
    if (listItems.length > 0) {
      elements.push(
        <ul key={`ul-${key++}`} className="list-disc pl-5 space-y-0.5 my-1">
          {listItems.map((item, i) => (
            <li key={i}>{renderInline(item)}</li>
          ))}
        </ul>
      )
      listItems = []
    }
  }

  for (let i = 0; i < lines.length; i++) {
    const line = lines[i]

    // Bullet list
    const bulletMatch = line.match(/^[\-\*\•]\s+(.+)/)
    if (bulletMatch) {
      listItems.push(bulletMatch[1])
      continue
    }

    // Numbered list
    const numberedMatch = line.match(/^\d+\.\s+(.+)/)
    if (numberedMatch) {
      listItems.push(numberedMatch[1])
      continue
    }

    flushList()

    if (line.trim() === '') {
      // empty line → spacer
      if (elements.length > 0) {
        elements.push(<div key={`sp-${key++}`} className="h-1" />)
      }
    } else {
      elements.push(<p key={`p-${key++}`}>{renderInline(line)}</p>)
    }
  }

  flushList()
  return elements
}

function renderInline(text: string): React.ReactNode {
  // **bold**
  const parts = text.split(/(\*\*[^*]+\*\*)/)
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i}>{part.slice(2, -2)}</strong>
    }
    return <span key={i}>{part}</span>
  })
}

/* ─────────────────────────────────────────
   Citation accordion
───────────────────────────────────────── */
function CitationsAccordion({ citations }: { citations: Citation[] }) {
  const [open, setOpen] = useState(false)

  return (
    <div className="mt-3 pt-3 border-t border-slate-100">
      <button
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-2 text-xs font-semibold text-primary hover:text-primary-dark transition-colors"
      >
        <BookOpen size={13} />
        <span>
          {citations.length} source{citations.length !== 1 ? 's' : ''}
        </span>
        {open ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
      </button>

      <AnimatePresence>
        {open && (
          <motion.div
            key="citations"
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: 'auto', opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25, ease: 'easeInOut' }}
            className="overflow-hidden"
          >
            <div className="mt-3 space-y-2">
              {citations.map((c, i) => (
                <div
                  key={i}
                  className="p-3 rounded-xl bg-sky-50/70 border border-sky-100 text-xs"
                >
                  <p className="font-semibold text-slate-700 leading-snug">
                    {c.title}
                  </p>
                  <p className="text-slate-500 mt-0.5">{c.authors}</p>
                  <div className="flex items-center justify-between mt-1.5">
                    <span className="text-slate-400">Published {c.year}</span>
                    {c.pmid && (
                      <a
                        href={`https://pubmed.ncbi.nlm.nih.gov/${c.pmid}/`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center gap-1 text-primary hover:underline font-medium"
                      >
                        PMID {c.pmid}
                        <ExternalLink size={10} />
                      </a>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}

/* ─────────────────────────────────────────
   Timestamp
───────────────────────────────────────── */
function formatTime(date: Date): string {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

/* ─────────────────────────────────────────
   MessageBubble
───────────────────────────────────────── */
interface MessageBubbleProps {
  message: Message
  isStreaming?: boolean
}

export default function MessageBubble({
  message,
  isStreaming = false,
}: MessageBubbleProps) {
  const isUser = message.role === 'user'

  return (
    <motion.div
      layout
      initial={{
        opacity: 0,
        x: isUser ? 40 : -40,
        y: 8,
      }}
      animate={{
        opacity: 1,
        x: 0,
        y: 0,
      }}
      transition={{
        duration: 0.35,
        ease: [0.22, 1, 0.36, 1],
      }}
      className={clsx(
        'flex w-full gap-3',
        isUser ? 'justify-end' : 'justify-start'
      )}
    >
      {/* ── Assistant avatar ── */}
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-md mt-0.5">
          <Bot size={16} className="text-white" />
        </div>
      )}

      {/* ── Bubble ── */}
      <div
        className={clsx(
          'max-w-[78%] rounded-2xl px-4 py-3 shadow-card',
          isUser
            ? 'bg-gradient-to-br from-primary to-primary-dark text-white rounded-br-sm'
            : 'bg-white text-slate-700 border border-medical-border rounded-bl-sm'
        )}
      >
        {/* Content */}
        <div
          className={clsx(
            'text-sm leading-relaxed chat-content',
            isUser ? 'text-white' : 'text-slate-700'
          )}
        >
          {renderContent(message.content)}
          {/* Streaming cursor */}
          {isStreaming && !isUser && (
            <span className="inline-block w-2 h-4 ml-0.5 bg-primary/60 rounded-sm animate-pulse align-middle" />
          )}
        </div>

        {/* Citations */}
        {!isUser &&
          message.citations &&
          message.citations.length > 0 && (
            <CitationsAccordion citations={message.citations} />
          )}

        {/* Timestamp */}
        <p
          className={clsx(
            'text-[10px] mt-2 text-right select-none',
            isUser ? 'text-sky-100/70' : 'text-slate-400'
          )}
        >
          {formatTime(message.timestamp)}
        </p>
      </div>

      {/* ── User avatar (initial) ── */}
      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-slate-400 to-slate-600 flex items-center justify-center shadow-md mt-0.5">
          <span className="text-white text-xs font-bold">You</span>
        </div>
      )}
    </motion.div>
  )
}
