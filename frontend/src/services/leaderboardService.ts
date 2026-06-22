import api from "./api";
import type { LeaderboardEntry, DashboardStats } from "../types";

export const leaderboardService = {
  async getLeaderboard(limit = 50): Promise<LeaderboardEntry[]> {
    const { data } = await api.get(`/leaderboard?limit=${limit}`);
    return data;
  },

  async getMyRank(): Promise<LeaderboardEntry> {
    const { data } = await api.get("/leaderboard/me");
    return data;
  },

  async getDashboard(): Promise<DashboardStats> {
    const { data } = await api.get("/dashboard");
    return data;
  },
};
