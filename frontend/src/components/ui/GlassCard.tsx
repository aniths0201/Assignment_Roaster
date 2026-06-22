import { motion } from "framer-motion";
import type { ReactNode } from "react";
import { cn } from "../../lib/utils";

export function GlassCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ scale: 1.01, y: -3 }}
      transition={{ duration: 0.2 }}
      className={cn("p-6 rounded-2xl bg-white/80 backdrop-blur-sm border border-gray-100 shadow-lg", className)}
    >
      {children}
    </motion.div>
  );
}
