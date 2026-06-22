import { cn } from "../../lib/utils";

const STATUS_STYLES: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-700 border-yellow-200",
  processing: "bg-blue-100 text-blue-700 border-blue-200",
  completed: "bg-green-100 text-green-700 border-green-200",
  failed: "bg-red-100 text-red-700 border-red-200",
};

const STATUS_LABELS: Record<string, string> = {
  pending: "⏳ Pending",
  processing: "🔄 Processing",
  completed: "✅ Completed",
  failed: "❌ Failed",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span className={cn("px-3 py-1 rounded-full text-xs font-semibold border", STATUS_STYLES[status] || "bg-gray-100 text-gray-700")}>
      {STATUS_LABELS[status] || status}
    </span>
  );
}
