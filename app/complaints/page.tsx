'use client'
import { useEffect, useState } from 'react'
import axios from 'axios'
import ComplaintForm from '../../components/ComplaintForm'
import { motion } from 'framer-motion'

export default function ComplaintsPage() {
  const [complaints, setComplaints] = useState<any[]>([])

  const fetchComplaints = async () => {
    try {
      const res = await axios.get('/api/complaints')
      setComplaints(res.data)
    } catch (e) {
      console.error(e)
    }
  }

  useEffect(() => { fetchComplaints() }, [])

  return (
    <div className="space-y-6">
      <motion.h1 initial={{ x: -20, opacity: 0 }} animate={{ x: 0, opacity: 1 }} className="text-2xl font-semibold">Complaints</motion.h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ComplaintForm onAdded={fetchComplaints} />

          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-6 bg-gray-900 p-4 rounded-2xl shadow-lg">
            <h2 className="font-semibold mb-2">Submitted complaints</h2>
            <div className="space-y-3">
              {complaints.length === 0 && <div className="text-slate-400">No complaints yet.</div>}
              {complaints.map((c, i) => (
                <div key={i} className="p-3 rounded-md bg-gray-800 flex justify-between items-start">
                  <div>
                    <div className="font-medium">{c.category || 'Uncategorized'}</div>
                    <div className="text-slate-300 mt-1">{c.text}</div>
                  </div>
                  <div className="text-sm text-slate-500">#{i+1}</div>
                </div>
              ))}
            </div>
          </motion.div>
        </div>

        <aside>
          <div className="p-4 bg-gradient-to-br from-[#071033] to-[#081b3a] rounded-2xl shadow-lg">
            <h3 className="font-semibold">Stats</h3>
            <div className="mt-3 text-slate-300">
              Total complaints: <span className="font-medium">{complaints.length}</span>
            </div>
          </div>
        </aside>
      </div>
    </div>
  )
}
