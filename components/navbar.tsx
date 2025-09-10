'use client'
import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export default function Navbar() {
  const [role, setRole] = useState<string | null>(null)
  const router = useRouter()

  useEffect(() => {
    const userRole = localStorage.getItem('role')
    setRole(userRole)
  }, [])

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    router.push('/login')
  }

  return (
    <nav className="bg-gray-800 p-4 shadow-lg">
      <div className="container mx-auto flex justify-between items-center">
        <Link href="/" className="text-white text-xl font-bold">
          InventoryPulse
        </Link>
        <div className="space-x-4">
          {!role && (
            <>
              <Link href="/login" className="text-white hover:text-primary">
                Login
              </Link>
              <Link href="/register" className="text-white hover:text-primary">
                Register
              </Link>
            </>
          )}
          {role && (
            <>
              {role === 'user' && (
                <Link href="/complaints" className="text-white hover:text-primary">
                  Complaints
                </Link>
              )}
              {role === 'admin' && (
                <>
                  <Link href="/admin/complaints" className="text-white hover:text-primary">
                    Admin Dashboard
                  </Link>
                  <Link href="/inventory" className="text-white hover:text-primary">
                    Inventory
                  </Link>
                </>
              )}
              <button
                onClick={handleLogout}
                className="text-white hover:text-primary"
              >
                Logout
              </button>
            </>
          )}
        </div>
      </div>
    </nav>
  )
}