'use client'
import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'

export default function HomePage() {
  const [role, setRole] = useState<string | null>(null)
  const router = useRouter()

  useEffect(() => {
    const userRole = localStorage.getItem('role')
    setRole(userRole)
  }, [])

  const handleNavigate = (path: string) => {
    router.push(path)
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-900 text-white">
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="text-center space-y-6"
      >
        <h1 className="text-4xl font-bold">Welcome to the Complaint Management System</h1>
        <p className="text-slate-300">Submit and manage complaints efficiently.</p>
        <div className="space-x-4">
          {!role && (
            <>
              <button
                onClick={() => handleNavigate('/login')}
                className="px-4 py-2 bg-primary rounded hover:opacity-90"
              >
                Login
              </button>
              <button
                onClick={() => handleNavigate('/register')}
                className="px-4 py-2 bg-gray-700 rounded hover:opacity-90"
              >
                Register
              </button>
            </>
          )}
          {role === 'user' && (
            <button
              onClick={() => handleNavigate('/complaints')}
              className="px-4 py-2 bg-primary rounded hover:opacity-90"
            >
              View Complaints
            </button>
          )}
          {role === 'admin' && (
            <>
              <button
                onClick={() => handleNavigate('/admin/complaints')}
                className="px-4 py-2 bg-primary rounded hover:opacity-90"
              >
                Admin Dashboard
              </button>
              <button
                onClick={() => handleNavigate('/inventory')}
                className="px-4 py-2 bg-gray-700 rounded hover:opacity-90"
              >
                View Inventory
              </button>
            </>
          )}
        </div>
      </motion.div>
    </div>
  )
}