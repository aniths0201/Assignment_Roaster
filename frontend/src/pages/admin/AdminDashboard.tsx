import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PageWrapper } from "../../components/layout/PageWrapper";
import { Navbar } from "../../components/layout/Navbar";
import { GlassCard } from "../../components/ui/GlassCard";
import api from "../../services/api";
import { Users, Send, BarChart2 } from "lucide-react";

export function AdminDashboard() {
  const [stats, setStats] = useState<{ total_users: number; total_submissions: number; completed_submissions: number } | null>(null);

  useEffect(() => { api.get("/admin/stats").then((r) => setStats(r.data)); }, []);

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Admin Dashboard</h1>
        {stats && (
          <div className="grid grid-cols-3 gap-4 mb-8">
            <GlassCard className="text-center"><Users className="w-6 h-6 text-blue-500 mx-auto mb-2" /><div className="text-2xl font-bold">{stats.total_users}</div><div className="text-xs text-gray-500">Total Users</div></GlassCard>
            <GlassCard className="text-center"><Send className="w-6 h-6 text-orange-500 mx-auto mb-2" /><div className="text-2xl font-bold">{stats.total_submissions}</div><div className="text-xs text-gray-500">Total Submissions</div></GlassCard>
            <GlassCard className="text-center"><BarChart2 className="w-6 h-6 text-green-500 mx-auto mb-2" /><div className="text-2xl font-bold">{stats.completed_submissions}</div><div className="text-xs text-gray-500">Completed</div></GlassCard>
          </div>
        )}
        <div className="grid grid-cols-2 gap-4">
          <Link to="/admin/users" className="block"><GlassCard><h3 className="font-bold text-gray-900">Manage Users →</h3><p className="text-sm text-gray-500 mt-1">View, activate, or promote users</p></GlassCard></Link>
          <Link to="/admin/submissions" className="block"><GlassCard><h3 className="font-bold text-gray-900">Manage Submissions →</h3><p className="text-sm text-gray-500 mt-1">View and retry failed submissions</p></GlassCard></Link>
        </div>
      </div>
    </PageWrapper>
  );
}
