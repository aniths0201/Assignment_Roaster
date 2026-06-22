import { motion } from "framer-motion";
import type { ReactNode } from "react";

export function AnimatedList({ children }: { children: ReactNode[] }) {
  return (
    <motion.div
      initial="hidden"
      animate="visible"
      variants={{ visible: { transition: { staggerChildren: 0.08 } } }}
      className="space-y-3"
    >
      {children.map((child, i) => (
        <motion.div
          key={i}
          variants={{ hidden: { opacity: 0, y: 16 }, visible: { opacity: 1, y: 0 } }}
        >
          {child}
        </motion.div>
      ))}
    </motion.div>
  );
}
