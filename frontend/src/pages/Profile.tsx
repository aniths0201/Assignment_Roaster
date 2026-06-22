import { useState } from "react";
import { PageWrapper } from "../components/layout/PageWrapper";
import { Navbar } from "../components/layout/Navbar";
import { GlassCard } from "../components/ui/GlassCard";
import { AnimatedInput } from "../components/ui/AnimatedInput";
import { GradientButton } from "../components/ui/GradientButton";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

export function Profile() {
  const { user, refetchUser } = useAuth();
  const [form, setForm] = useState({ full_name: user?.full_name || "", github_username: user?.github_username || "" });
  const [isSaving, setIsSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSaving(true);
    try {
      await api.put("/auth/me", form);
      await refetchUser();
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <PageWrapper>
      <Navbar />
      <div className="max-w-lg mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Profile</h1>
        <GlassCard>
          <form onSubmit={handleSubmit} className="space-y-4">
            <AnimatedInput label="Email" value={user?.email || ""} disabled className="opacity-60" />
            <AnimatedInput label="Full Name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            <AnimatedInput label="GitHub Username" placeholder="username (without @)" value={form.github_username} onChange={(e) => setForm({ ...form, github_username: e.target.value })} />
            <GradientButton type="submit" isLoading={isSaving} className="w-full">
              {saved ? "✅ Saved!" : "Save Changes"}
            </GradientButton>
          </form>
        </GlassCard>
      </div>
    </PageWrapper>
  );
}
