import { useEffect, useState } from "react";
import axios from "axios";
import ProtectedRoute from "../../components/ProtectedRoute";

type Complaint = {
  id: number;
  text: string;
  category: string;
  status: string;
  priority: string;
  assigned_to?: string;
};

export default function AdminComplaints() {
  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const token = typeof window !== "undefined" ? localStorage.getItem("token") : "";

  const fetchComplaints = async () => {
    try {
      const res = await axios.get("/api/complaints", {
        headers: { Authorization: `Bearer ${token}` },
      });
      setComplaints(res.data);
    } catch (e) {
      console.error(e);
    }
  };

  const updateComplaint = async (id: number, updates: Partial<Complaint>) => {
    try {
      await axios.patch(`/api/complaints/${id}`, updates, {
        headers: { Authorization: `Bearer ${token}` },
      });
      fetchComplaints();
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchComplaints();
  }, []);

  return (
    <ProtectedRoute role="admin">
      <div>
        <h1 className="text-2xl font-bold mb-6">Admin Complaints Dashboard</h1>
        <div className="space-y-4">
          {complaints.map((c) => (
            <div
              key={c.id}
              className="bg-gray-900 p-4 rounded-lg shadow-md flex justify-between items-start"
            >
              <div>
                <p className="font-semibold">{c.text}</p>
                <p className="text-sm text-slate-400">
                  Category: {c.category} | Status: {c.status} | Priority:{" "}
                  {c.priority}
                </p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => updateComplaint(c.id, { status: "in_progress" })}
                  className="px-3 py-1 bg-blue-600 rounded"
                >
                  In Progress
                </button>
                <button
                  onClick={() => updateComplaint(c.id, { status: "closed" })}
                  className="px-3 py-1 bg-green-600 rounded"
                >
                  Close
                </button>
                <button
                  onClick={() => updateComplaint(c.id, { priority: "high" })}
                  className="px-3 py-1 bg-red-600 rounded"
                >
                  High Priority
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </ProtectedRoute>
  );
}
