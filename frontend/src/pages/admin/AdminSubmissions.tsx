import { useEffect, useState } from "react";
import { PageWrapper } from "../../components/layout/PageWrapper";
import { Navbar } from "../../components/layout/Navbar";
import { StatusBadge } from "../../components/ui/StatusBadge";
import api from "../../services/api";
import type { Submission } from "../../types";

export function AdminSubmissions() {
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const fetchData = () => api.get("/admin/submissions").then((r) => setSubmissions(r.data));
  useEffect(() => { fetchData(); }, []);
  const retry = async (id: number) => { await api.post(`/admin/submissions/${id}/retry`); fetchData(); };

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-6">All Submissions</h1>
        <div className="bg-white rounded-2xl border border-gray-100 shadow overflow-hidden">
          <table className="w-full text-sm">
            <thead className="bg-gray-50 border-b">
              <tr>{["Repo", "Submitter", "Status", "Date", "Actions"].map((h) => <th key={h} className="px-4 py-3 text-left font-medium text-gray-600">{h}</th>)}</tr>
            </thead>
            <tbody>
              {submissions.map((s) => (
                <tr key={s.id} className="border-b hover:bg-gray-50">
                  <td className="px-4 py-3 font-medium">{s.repo_name}</td>
                  <td className="px-4 py-3 text-gray-500">{s.submitter_name}</td>
                  <td className="px-4 py-3"><StatusBadge status={s.status} /></td>
                  <td className="px-4 py-3 text-gray-400">{new Date(s.submitted_at).toLocaleDateString()}</td>
                  <td className="px-4 py-3">
                    {s.status === "failed" && <button onClick={() => retry(s.id)} className="text-xs px-2 py-1 rounded bg-orange-100 text-orange-700 hover:bg-orange-200">Retry</button>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageWrapper>
  );
}
