import { motion } from "framer-motion";
import type { ButtonHTMLAttributes } from "react";
import { cn } from "../../lib/utils";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "danger" | "ghost";
  isLoading?: boolean;
}

export function GradientButton({ children, className, variant = "primary", isLoading, disabled, ...props }: Props) {
  const variants = {
    primary: "bg-gradient-to-r from-orange-500 to-red-500 text-white hover:shadow-orange-200",
    danger: "bg-gradient-to-r from-red-500 to-rose-600 text-white hover:shadow-red-200",
    ghost: "bg-white border border-gray-200 text-gray-700 hover:border-orange-300 hover:text-orange-600",
  };

  return (
    <motion.button
      whileHover={{ scale: 1.02, y: -1 }}
      whileTap={{ scale: 0.98 }}
      disabled={disabled || isLoading}
      className={cn(
        "px-6 py-3 rounded-full font-semibold transition-all hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed",
        variants[variant],
        className
      )}
      {...(props as Parameters<typeof motion.button>[0])}
    >
      {isLoading ? (
        <span className="flex items-center gap-2">
          <span className="w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" />
          Loading...
        </span>
      ) : children}
    </motion.button>
  );
}
