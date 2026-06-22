import { motion } from "framer-motion";

export function ScoreMeter({ score }: { score: number }) {
  const color = score >= 80 ? "from-green-400 to-emerald-500" : score >= 60 ? "from-yellow-400 to-orange-400" : "from-red-400 to-rose-500";
  const label = score >= 80 ? "Excellent 🏆" : score >= 60 ? "Good 👍" : score >= 40 ? "Needs Work 🔨" : "Rough Draft 💀";

  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center">
        <span className="text-sm font-medium text-gray-600">Code Quality Score</span>
        <span className="text-2xl font-bold text-gray-900">{score}<span className="text-sm text-gray-500">/100</span></span>
      </div>
      <div className="h-4 rounded-full bg-gray-100 overflow-hidden">
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${score}%` }}
          transition={{ duration: 1, ease: "easeOut" }}
          className={`h-full rounded-full bg-gradient-to-r ${color}`}
        />
      </div>
      <p className="text-xs text-center text-gray-500 font-medium">{label}</p>
    </div>
  );
}
