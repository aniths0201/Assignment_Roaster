import { motion } from "framer-motion";
import { Star } from "lucide-react";
import type { Highlight } from "../types";

export function HighlightsSection({ highlights }: { highlights: Highlight[] }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
      className="rounded-2xl border-2 border-green-200 bg-gradient-to-br from-green-50 to-emerald-50 p-6"
    >
      <div className="flex items-center gap-2 mb-4">
        <Star className="w-6 h-6 text-green-500" />
        <h2 className="text-xl font-bold text-green-700">Highlights ✨</h2>
      </div>
      <div className="space-y-3">
        {highlights.map((h, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.1 * i }}
            className="bg-white/70 rounded-xl p-4 border border-green-100"
          >
            <h3 className="font-semibold text-green-800 mb-1">{h.title}</h3>
            <p className="text-gray-600 text-sm">{h.description}</p>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
}
