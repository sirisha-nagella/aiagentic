import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'DiabetesCare AI — Your Intelligent Health Assistant',
  description:
    'An AI-powered diabetes management assistant that helps you understand your vital signs, medications, and lifestyle choices. Get personalized, evidence-based guidance for your diabetes care journey.',
  keywords: [
    'diabetes management',
    'AI health assistant',
    'blood glucose monitoring',
    'HbA1c tracking',
    'diabetes care',
    'type 2 diabetes',
    'health chatbot',
  ],
  authors: [{ name: 'DiabetesCare AI' }],
  robots: 'noindex, nofollow', // private health app
  viewport: 'width=device-width, initial-scale=1',
  themeColor: '#0ea5e9',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className={inter.variable}>
      <body className={`${inter.className} min-h-screen bg-medical-bg`}>
        {children}
      </body>
    </html>
  )
}
