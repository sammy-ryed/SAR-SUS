import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'SAR Narrative Generator',
  description: 'Suspicious Activity Report Narrative Generator with Audit Trail',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
