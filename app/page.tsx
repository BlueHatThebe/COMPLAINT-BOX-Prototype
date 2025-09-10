'use client'
import { useEffect, useState } from 'react'
import { motion } from 'framer-motion'
import Link from 'next/link'

export default function HomePage() {
  const [role, setRole] = useState<string | null>(null)

  useEffect(() => {
    const userRole = localStorage.getItem('role')
    setRole(userRole)
  }, [])

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-900 text-white">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center space-y-6"
      >
        <h1 className="text-4xl font-bold">Welcome to InventoryPulse</h1>
        <p className="text-slate-300">Get started with our complaint management system.</p>
        {!role ? (
          <div className="space-x-4">
            <Link href="/login" className="px-4 py-2 bg-primary rounded hover:opacity-90">
              Login
            </Link>
            <Link href="/register" className="px-4 py-2 bg-gray-700 rounded hover:opacity-90">
              Register
            </Link>
          </div>
        ) : (
          <p className="text-slate-400">You are logged in as {role}. Explore the app!</p>
        )}
      </motion.div>
    </div>
  )
}