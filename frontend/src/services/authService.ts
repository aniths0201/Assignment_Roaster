import axios from "axios";
import api from "./api";
import type { User, Token } from "../types";

const AUTH_BASE = `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/auth`;

export const authService = {
  async register(email: string, password: string, full_name: string): Promise<User> {
    const { data } = await axios.post(`${AUTH_BASE}/register`, { email, password, full_name });
    return data;
  },

  async login(email: string, password: string): Promise<Token> {
    const form = new FormData();
    form.append("username", email);
    form.append("password", password);
    const { data } = await axios.post(`${AUTH_BASE}/login`, form);
    return data;
  },

  async refresh(refresh_token: string): Promise<Token> {
    const { data } = await axios.post(`${AUTH_BASE}/refresh`, { refresh_token });
    return data;
  },

  async logout(refresh_token: string): Promise<void> {
    await api.post(`/auth/logout`, { refresh_token });
  },

  async getMe(): Promise<User> {
    const { data } = await axios.get(`${AUTH_BASE}/me`, {
      headers: { Authorization: `Bearer ${localStorage.getItem("access_token")}` },
    });
    return data;
  },
};
