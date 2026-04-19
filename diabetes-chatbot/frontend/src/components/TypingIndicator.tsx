'use client'

import { motion } from 'framer-motion'
import { Bot } from 'lucide-react'

const dotVariants = {
  initial: { y: 0, opacity: 0.4 },
  animate: { y: -5, opacity: 1 },
}

const containerVariants = {
  animate: {
    transition: {
      staggerChildren: 0.18,
      repeat: Infinity,
      repeatType: 'reverse' as const,
    },
  },
}

export default function TypingIndicator() {
  return (
    <motion.div
      initial={{ opacity: 0, x: -20, y: 6 }}
      animate={{ opacity: 1, x: 0, y: 0 }}
      exit={{ opacity: 0, x: -20, y: 6 }}
      transition={{ duration: 0.25 }}
      className="flex items-end gap-3"
    >
      {/* Avatar */}
      <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-primary to-secondary flex items-center justify-center shadow-md mb-0.5">
        <Bot size={16} className="text-white" />
      </div>

      {/* Bubble */}
      <div className="bg-white border border-medical-border rounded-2xl rounded-bl-sm px-4 py-3 shadow-card">
        <motion.div
          className="flex items-center gap-1.5 h-4"
          variants={containerVariants}
          animate="animate"
        >
          {[0, 1, 2].map((i) => (
            <motion.span
              key={i}
              className="block w-2 h-2 rounded-full bg-primary/50"
              variants={dotVariants}
              transition={{
                duration: 0.45,
                repeat: Infinity,
                repeatType: 'reverse',
                ease: 'easeInOut',
                delay: i * 0.18,
              }}
            />
          ))}
        </motion.div>
        <p className="text-[10px] text-slate-300 mt-1.5 select-none">
          DiabetesCare AI is thinking…
        </p>
      </div>
    </motion.div>
  )
}
