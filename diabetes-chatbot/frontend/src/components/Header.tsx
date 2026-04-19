'use client'

import { motion } from 'framer-motion'
import { Cross, Cpu, Wifi, WifiOff, Loader2 } from 'lucide-react'

interface HeaderProps {
  connected: boolean
  connecting?: boolean
}

type ConnectionState = 'connected' | 'connecting' | 'disconnected'

function getConnectionState(
  connected: boolean,
  connecting: boolean
): ConnectionState {
  if (connected) return 'connected'
  if (connecting) return 'connecting'
  return 'disconnected'
}

const connectionConfig: Record<
  ConnectionState,
  { label: string; dotClass: string; icon: React.ReactNode }
> = {
  connected: {
    label: 'Connected',
    dotClass: 'bg-status-normal',
    icon: <Wifi size={14} className="text-status-normal" />,
  },
  connecting: {
    label: 'Connecting…',
    dotClass: 'bg-status-concern',
    icon: <Loader2 size={14} className="text-status-concern animate-spin" />,
  },
  disconnected: {
    label: 'Disconnected',
    dotClass: 'bg-status-critical',
    icon: <WifiOff size={14} className="text-status-critical" />,
  },
}

export default function Header({
  connected,
  connecting = false,
}: HeaderProps) {
  const state = getConnectionState(connected, connecting)
  const cfg = connectionConfig[state]

  return (
    <header
      className="h-20 w-full flex items-center justify-between px-6"
      style={{
        background:
          'linear-gradient(135deg, #0369a1 0%, #0ea5e9 45%, #0d9488 100%)',
        boxShadow: '0 4px 24px 0 rgba(14, 165, 233, 0.25)',
      }}
    >
      {/* ── Left: Brand ── */}
      <motion.div
        className="flex items-center gap-3"
        initial={{ opacity: 0, x: -20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
      >
        {/* Medical cross icon */}
        <div className="relative flex items-center justify-center w-10 h-10 rounded-xl bg-white/20 backdrop-blur-sm border border-white/30 shadow-md">
          <Cross size={20} className="text-white" strokeWidth={2.5} />
        </div>

        {/* Title block */}
        <div className="flex flex-col leading-tight">
          <span className="text-xl font-bold text-white tracking-tight">
            DiabetesCare AI
          </span>
          <span className="text-xs font-medium text-sky-100/80 tracking-wide">
            Intelligent Health Assistant
          </span>
        </div>

        {/* "Powered by Claude" badge */}
        <motion.div
          className="ml-2 flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/15 border border-white/25 backdrop-blur-sm"
          initial={{ opacity: 0, scale: 0.85 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2, duration: 0.4 }}
        >
          <Cpu size={12} className="text-sky-100" />
          <span className="text-xs font-semibold text-sky-50 tracking-wide">
            Powered by Claude
          </span>
        </motion.div>
      </motion.div>

      {/* ── Right: Connection status ── */}
      <motion.div
        className="flex items-center gap-2 px-4 py-2 rounded-full bg-white/15 border border-white/25 backdrop-blur-sm"
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
      >
        {/* Animated status dot */}
        <div className="relative flex items-center justify-center w-3 h-3">
          <span
            className={`absolute inline-flex w-3 h-3 rounded-full opacity-60 ${cfg.dotClass} ${
              state === 'connected' ? 'animate-ping' : ''
            }`}
          />
          <span
            className={`relative inline-flex w-2 h-2 rounded-full ${cfg.dotClass}`}
          />
        </div>
        {cfg.icon}
        <span className="text-xs font-semibold text-white/90">{cfg.label}</span>
      </motion.div>
    </header>
  )
}
