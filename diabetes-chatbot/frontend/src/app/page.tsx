'use client'

import { useState } from 'react'
import Header from '@/components/Header'
import VitalSignsPanel, { VitalSigns } from '@/components/VitalSignsPanel'
import ChatInterface from '@/components/ChatInterface'

export default function Home() {
  const [vitals, setVitals] = useState<VitalSigns | null>(null)
  const [connected, setConnected] = useState(false)
  const [connecting, setConnecting] = useState(true)

  const handleConnectionChange = (isConnected: boolean) => {
    setConnected(isConnected)
    setConnecting(false)
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-sky-50 via-white to-teal-50">
      <Header connected={connected} connecting={connecting} />
      <main
        className="flex"
        style={{ height: 'calc(100vh - 80px)' }}
      >
        <VitalSignsPanel onVitalsChange={setVitals} />
        <ChatInterface
          vitals={vitals}
          onConnectionChange={handleConnectionChange}
        />
      </main>
    </div>
  )
}
