import { motion } from "framer-motion";
import { Flame } from "lucide-react";

export function RoastSection({ roastText }: { roastText: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.1 }}
      className="rounded-2xl border-2 border-red-200 bg-gradient-to-br from-red-50 to-orange-50 p-6"
    >
      <div className="flex items-center gap-2 mb-4">
        <Flame className="w-6 h-6 text-red-500" />
        <h2 className="text-xl font-bold text-red-700">The Roast 🔥</h2>
      </div>
      <p className="text-gray-700 leading-relaxed whitespace-pre-line">{roastText}</p>
    </motion.div>
  );
}
