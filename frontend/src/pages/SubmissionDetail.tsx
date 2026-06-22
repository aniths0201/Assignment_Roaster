import { useEffect, useState, useCallback } from "react";
import { useParams, Link } from "react-router-dom";
import { motion } from "framer-motion";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { ScoreMeter } from "../components/ui/ScoreMeter";
import { StatusBadge } from "../components/ui/StatusBadge";
import { RoastSection } from "../components/RoastSection";
import { HighlightsSection } from "../components/HighlightsSection";
import { submissionService } from "../services/submissionService";
import type { Submission, Feedback } from "../types";
import { GitBranch, Zap } from "lucide-react";

export function SubmissionDetail() {
  const { id } = useParams<{ id: string }>();
  const [submission, setSubmission] = useState<Submission | null>(null);
  const [feedback, setFeedback] = useState<Feedback | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isPolling, setIsPolling] = useState(false);

  const fetchData = useCallback(async () => {
    if (!id) return;
    try {
      const { submission: sub, feedback: fb } = await submissionService.getFeedback(Number(id));
      setSubmission(sub);
      setFeedback(fb);
      if (sub.status === "pending" || sub.status === "processing") {
        setIsPolling(true);
      } else {
        setIsPolling(false);
      }
    } catch {
      try {
        const status = await submissionService.getStatus(Number(id));
        setSubmission(status as unknown as Submission);
      } catch { /* ignore */ }
    } finally {
      setIsLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    if (!isPolling) return;
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, [isPolling, fetchData]);

  if (isLoading) return (
    <div className="min-h-screen flex items-center justify-center">
      <div className="w-8 h-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin" />
    </div>
  );

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-3xl mx-auto px-4 py-8">
        {submission && (
          <>
            <div className="mb-6">
              <Link to="/dashboard" className="text-sm text-orange-500 hover:underline mb-3 block">← Back to Dashboard</Link>
              <div className="flex items-start justify-between">
                <div>
                  <h1 className="text-2xl font-bold text-gray-900">{submission.repo_name}</h1>
                  <a href={submission.github_url} target="_blank" rel="noreferrer" className="text-sm text-blue-500 hover:underline flex items-center gap-1 mt-1">
                    <GitBranch className="w-3 h-3" /> {submission.github_url}
                  </a>
                </div>
                <StatusBadge status={submission.status} />
              </div>
            </div>

            {(submission.status === "pending" || submission.status === "processing") && (
              <motion.div animate={{ opacity: [0.5, 1, 0.5] }} transition={{ repeat: Infinity, duration: 2 }}
                className="bg-orange-50 border border-orange-200 rounded-2xl p-6 text-center mb-6">
                <div className="w-8 h-8 border-4 border-orange-500 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
                <p className="text-orange-700 font-medium">AI is analyzing your code... 🔥</p>
                <p className="text-orange-500 text-sm mt-1">This usually takes 15-30 seconds</p>
              </motion.div>
            )}

            {feedback && (
              <div className="space-y-6">
                <div className="bg-white/80 rounded-2xl p-6 border border-gray-100 shadow-md">
                  <ScoreMeter score={feedback.score} />
                  <div className="flex items-center gap-2 mt-4 justify-center">
                    <Zap className="w-4 h-4 text-orange-500" />
                    <span className="text-sm font-semibold text-orange-600">+{feedback.leaderboard_points} leaderboard points earned!</span>
                  </div>
                </div>
                <RoastSection roastText={feedback.roast_text} />
                <HighlightsSection highlights={feedback.highlights} />
              </div>
            )}

            {submission.status === "failed" && (
              <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center">
                <p className="text-red-700 font-medium">Analysis failed. Please try submitting again.</p>
              </div>
            )}
          </>
        )}
      </div>
    </PageWrapper>
  );
}
