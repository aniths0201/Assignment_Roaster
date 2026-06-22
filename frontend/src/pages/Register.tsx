import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { PageWrapper } from "../components/layout/PageWrapper";
import { MeshBackground } from "../components/layout/MeshBackground";
import { GlassCard } from "../components/ui/GlassCard";
import { AnimatedInput } from "../components/ui/AnimatedInput";
import { GradientButton } from "../components/ui/GradientButton";
import { authService } from "../services/authService";
import { useAuth } from "../context/AuthContext";
import { Flame } from "lucide-react";

export function Register() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", password: "", full_name: "" });
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsLoading(true);
    try {
      await authService.register(form.email, form.password, form.full_name);
      await login(form.email, form.password);
      navigate("/dashboard");
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } } };
      setError(axiosErr?.response?.data?.detail || "Registration failed");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <PageWrapper>
      <MeshBackground />
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="w-full max-w-md">
          <div className="text-center mb-8">
            <Link to="/" className="flex items-center justify-center gap-2 text-2xl font-bold text-orange-600 mb-2">
              <Flame className="w-8 h-8" /> Assignment_Roaster
            </Link>
          </div>
          <GlassCard>
            <form onSubmit={handleSubmit} className="space-y-4">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Create Account</h2>
              <AnimatedInput label="Full Name" placeholder="John Doe" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
              <AnimatedInput label="Email" type="email" placeholder="john@example.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
              <AnimatedInput label="Password" type="password" placeholder="Min 8 characters" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
              {error && <p className="text-red-500 text-sm bg-red-50 p-3 rounded-xl">{error}</p>}
              <GradientButton type="submit" isLoading={isLoading} className="w-full">Create Account</GradientButton>
              <p className="text-center text-sm text-gray-500">
                Already have an account?{" "}
                <Link to="/login" className="text-orange-600 hover:underline font-medium">Sign In</Link>
              </p>
            </form>
          </GlassCard>
        </div>
      </div>
    </PageWrapper>
  );
}
