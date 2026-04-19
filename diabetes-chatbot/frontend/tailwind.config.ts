import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: '#0ea5e9',
          dark: '#0284c7',
        },
        secondary: {
          DEFAULT: '#0d9488',
          dark: '#0f766e',
        },
        medical: {
          bg: '#f0f9ff',
          card: '#ffffff',
          border: '#e0f2fe',
        },
        status: {
          normal: '#22c55e',
          concern: '#f59e0b',
          critical: '#ef4444',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
      boxShadow: {
        glass: '0 8px 32px 0 rgba(14, 165, 233, 0.1)',
        'glass-md': '0 12px 40px 0 rgba(14, 165, 233, 0.15)',
        card: '0 2px 16px 0 rgba(0, 0, 0, 0.06)',
        'card-md': '0 4px 24px 0 rgba(0, 0, 0, 0.10)',
      },
      backdropBlur: {
        xs: '2px',
      },
      animation: {
        'bounce-dot': 'bounce-dot 1.4s infinite ease-in-out',
        'fade-in': 'fade-in 0.3s ease-out',
        shimmer: 'shimmer 2s linear infinite',
      },
      keyframes: {
        'bounce-dot': {
          '0%, 80%, 100%': { transform: 'scale(0)', opacity: '0.3' },
          '40%': { transform: 'scale(1)', opacity: '1' },
        },
        'fade-in': {
          from: { opacity: '0', transform: 'translateY(8px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
      },
    },
  },
  plugins: [],
}

export default config
