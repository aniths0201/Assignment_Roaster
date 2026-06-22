import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { leaderboardService } from "../services/leaderboardService";
import type { LeaderboardEntry } from "../types";
import { Trophy, GitBranch } from "lucide-react";

export function Leaderboard() {
  const [entries, setEntries] = useState<LeaderboardEntry[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    leaderboardService.getLeaderboard(50).then(setEntries).finally(() => setIsLoading(false));
  }, []);

  const MEDAL = ["🥇", "🥈", "🥉"];

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-3xl mx-auto px-4 py-8">
        <div className="flex items-center gap-3 mb-8">
          <Trophy className="w-8 h-8 text-yellow-500" />
          <h1 className="text-3xl font-bold text-gray-900">Leaderboard</h1>
        </div>
        {isLoading ? (
          <div className="flex justify-center py-12"><div className="w-8 h-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin" /></div>
        ) : (
          <div className="space-y-3">
            {entries.map((entry, i) => (
              <motion.div
                key={entry.user_id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.04 }}
                className={`flex items-center justify-between p-4 rounded-2xl border ${i < 3 ? "border-yellow-200 bg-yellow-50" : "border-gray-100 bg-white/80"} shadow-sm`}
              >
                <div className="flex items-center gap-4">
                  <span className="text-2xl font-bold w-10 text-center">{i < 3 ? MEDAL[i] : `#${entry.rank}`}</span>
                  <div>
                    <p className="font-semibold text-gray-900">{entry.full_name}</p>
                    {entry.github_username && (
                      <p className="text-xs text-gray-400 flex items-center gap-1">
                        <GitBranch className="w-3 h-3" /> {entry.github_username}
                      </p>
                    )}
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold text-orange-600">{entry.total_points} pts</p>
                  <p className="text-xs text-gray-400">avg {Math.round(entry.average_score)}/100 · {entry.submission_count} submissions</p>
                </div>
              </motion.div>
            ))}
            {entries.length === 0 && (
              <p className="text-center py-12 text-gray-400">No submissions yet — be the first! 🔥</p>
            )}
          </div>
        )}
      </div>
    </PageWrapper>
  );
}
