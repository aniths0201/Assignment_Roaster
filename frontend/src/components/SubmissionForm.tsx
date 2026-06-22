import { useState } from "react";
import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { AnimatedInput } from "./ui/AnimatedInput";
import { GradientButton } from "./ui/GradientButton";
import { submissionService } from "../services/submissionService";
import { useAuth } from "../context/AuthContext";
import { GitBranch } from "lucide-react";

export function SubmissionForm() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    github_url: "",
    submitter_name: user?.full_name || "",
    submitter_email: user?.email || "",
  });
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    if (!form.github_url.match(/^https:\/\/github\.com\/[\w.\-]+\/[\w.\-]+$/)) {
      setError("Please enter a valid GitHub repository URL (e.g. https://github.com/user/repo)");
      return;
    }
    setIsLoading(true);
    try {
      const submission = await submissionService.create(form.github_url, form.submitter_name, form.submitter_email);
      navigate(`/submissions/${submission.id}`);
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } } };
      setError(axiosErr?.response?.data?.detail || "Submission failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <motion.form
      onSubmit={handleSubmit}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-4 w-full max-w-lg"
    >
      <AnimatedInput
        label="Your Name"
        placeholder="John Doe"
        value={form.submitter_name}
        onChange={(e) => setForm({ ...form, submitter_name: e.target.value })}
        required
      />
      <AnimatedInput
        label="Email"
        type="email"
        placeholder="john@example.com"
        value={form.submitter_email}
        onChange={(e) => setForm({ ...form, submitter_email: e.target.value })}
        required
      />
      <AnimatedInput
        label="GitHub Repository URL"
        placeholder="https://github.com/username/repo"
        value={form.github_url}
        onChange={(e) => setForm({ ...form, github_url: e.target.value })}
        required
      />
      {error && (
        <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-red-500 text-sm bg-red-50 p-3 rounded-xl border border-red-100">
          {error}
        </motion.p>
      )}
      <GradientButton type="submit" isLoading={isLoading} className="w-full flex items-center justify-center gap-2">
        <GitBranch className="w-4 h-4" />
        Roast My Code 🔥
      </GradientButton>
    </motion.form>
  );
}
