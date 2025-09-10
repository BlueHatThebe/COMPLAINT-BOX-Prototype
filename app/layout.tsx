import './globals.css'
import Navbar from '../components/navbar'

export const metadata = {
  title: 'InventoryPulse',
  description: 'Complaint Management System',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-900 text-white">
        <Navbar />
        <main>{children}</main>
      </body>
    </html>
  )
}