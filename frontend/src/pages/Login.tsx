import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { PageWrapper } from "../components/layout/PageWrapper";
import { MeshBackground } from "../components/layout/MeshBackground";
import { GlassCard } from "../components/ui/GlassCard";
import { AnimatedInput } from "../components/ui/AnimatedInput";
import { GradientButton } from "../components/ui/GradientButton";
import { useAuth } from "../context/AuthContext";
import { Flame } from "lucide-react";

export function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch {
      setError("Invalid email or password");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <PageWrapper>
      <MeshBackground />
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="w-full max-w-md">
          <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="text-center mb-8">
            <Link to="/" className="flex items-center justify-center gap-2 text-2xl font-bold text-orange-600 mb-2">
              <Flame className="w-8 h-8" /> Assignment_Roaster
            </Link>
            <p className="text-gray-500">Sign in to track your submissions</p>
          </motion.div>
          <GlassCard>
            <form onSubmit={handleSubmit} className="space-y-4">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Sign In</h2>
              <AnimatedInput label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
              <AnimatedInput label="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
              {error && <p className="text-red-500 text-sm bg-red-50 p-3 rounded-xl">{error}</p>}
              <GradientButton type="submit" isLoading={isLoading} className="w-full">Sign In</GradientButton>
              <div className="mt-4 text-center">
                <a href={`${import.meta.env.VITE_API_URL || "http://localhost:8000"}/auth/google`} className="text-sm text-blue-600 hover:underline">
                  Sign in with Google
                </a>
              </div>
              <p className="text-center text-sm text-gray-500">
                No account?{" "}
                <Link to="/register" className="text-orange-600 hover:underline font-medium">Register</Link>
              </p>
            </form>
          </GlassCard>
        </div>
      </div>
    </PageWrapper>
  );
}
