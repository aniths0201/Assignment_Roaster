import { motion } from "framer-motion";
import { PageWrapper } from "../components/layout/PageWrapper";
import { MeshBackground } from "../components/layout/MeshBackground";
import { Navbar } from "../components/layout/Navbar";
import { SubmissionForm } from "../components/SubmissionForm";
import { Flame, GitBranch, Trophy } from "lucide-react";

export function Landing() {
  return (
    <PageWrapper>
      <MeshBackground />
      <Navbar />
      <main className="max-w-4xl mx-auto px-4 py-16 text-center">
        <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }}>
          <div className="flex items-center justify-center gap-3 mb-6">
            <Flame className="w-12 h-12 text-orange-500" />
            <h1 className="text-5xl font-bold bg-gradient-to-r from-orange-500 to-red-500 bg-clip-text text-transparent">
              Assignment_Roaster
            </h1>
          </div>
          <p className="text-xl text-gray-600 mb-4 max-w-2xl mx-auto">
            Submit your GitHub repo and get brutally honest AI feedback — roasted for the bad, celebrated for the good.
          </p>
          <p className="text-gray-400 mb-12 text-sm">Earn leaderboard points based on your code quality 🏆</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-white/80 backdrop-blur-sm rounded-3xl border border-gray-100 shadow-xl p-8 mb-16 flex flex-col items-center"
        >
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Get Your Code Roasted 🔥</h2>
          <SubmissionForm />
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[
            { icon: <GitBranch className="w-8 h-8 text-gray-700" />, title: "Submit GitHub Repo", desc: "Just paste your GitHub repository URL — no extra setup needed." },
            { icon: <Flame className="w-8 h-8 text-orange-500" />, title: "Get Roasted by AI", desc: "Receive specific, honest critique of your code with file references." },
            { icon: <Trophy className="w-8 h-8 text-yellow-500" />, title: "Earn Points", desc: "Score 0-100 on code quality and climb the leaderboard." },
          ].map((item, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 + i * 0.1 }}
              className="bg-white/80 rounded-2xl p-6 border border-gray-100 shadow-md text-left"
            >
              <div className="mb-3">{item.icon}</div>
              <h3 className="font-bold text-gray-900 mb-2">{item.title}</h3>
              <p className="text-gray-500 text-sm">{item.desc}</p>
            </motion.div>
          ))}
        </div>
      </main>
    </PageWrapper>
  );
}
