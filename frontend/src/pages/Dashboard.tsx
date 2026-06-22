import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { GlassCard } from "../components/ui/GlassCard";
import { StatusBadge } from "../components/ui/StatusBadge";
import { AnimatedList } from "../components/ui/AnimatedList";
import { leaderboardService } from "../services/leaderboardService";
import { submissionService } from "../services/submissionService";
import type { DashboardStats, Submission } from "../types";
import { Trophy, Zap, BarChart2, Send } from "lucide-react";

export function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    Promise.all([leaderboardService.getDashboard(), submissionService.list()])
      .then(([s, subs]) => { setStats(s); setSubmissions(subs); })
      .finally(() => setIsLoading(false));
  }, []);

  if (isLoading) return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="w-8 h-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin" />
    </div>
  );

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-5xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>
        {stats && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
            {[
              { icon: <Send className="w-5 h-5 text-blue-500" />, label: "Submissions", value: stats.total_submissions },
              { icon: <BarChart2 className="w-5 h-5 text-green-500" />, label: "Avg Score", value: `${stats.average_score}/100` },
              { icon: <Zap className="w-5 h-5 text-orange-500" />, label: "Total Points", value: stats.total_points },
              { icon: <Trophy className="w-5 h-5 text-yellow-500" />, label: "Rank", value: stats.rank ? `#${stats.rank}` : "Unranked" },
            ].map((stat, i) => (
              <GlassCard key={i} className="text-center">
                <div className="flex justify-center mb-2">{stat.icon}</div>
                <div className="text-2xl font-bold text-gray-900">{stat.value}</div>
                <div className="text-xs text-gray-500 mt-1">{stat.label}</div>
              </GlassCard>
            ))}
          </div>
        )}
        <h2 className="text-xl font-bold text-gray-900 mb-4">Submission History</h2>
        {submissions.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <p>No submissions yet. <Link to="/" className="text-orange-500 hover:underline">Submit your first repo!</Link></p>
          </div>
        ) : (
          <AnimatedList>
            {submissions.map((sub) => (
              <Link key={sub.id} to={`/submissions/${sub.id}`} className="block">
                <div className="bg-white/80 rounded-2xl p-4 border border-gray-100 shadow-sm hover:shadow-md hover:border-orange-200 transition-all flex items-center justify-between">
                  <div>
                    <p className="font-semibold text-gray-900">{sub.repo_name}</p>
                    <p className="text-sm text-gray-500">{new Date(sub.submitted_at).toLocaleDateString()}</p>
                  </div>
                  <StatusBadge status={sub.status} />
                </div>
              </Link>
            ))}
          </AnimatedList>
        )}
      </div>
    </PageWrapper>
  );
}
