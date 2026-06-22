import api from "./api";
import type { Submission, SubmissionWithFeedback } from "../types";

export const submissionService = {
  async create(github_url: string, submitter_name: string, submitter_email: string): Promise<Submission> {
    const { data } = await api.post("/submissions", { github_url, submitter_name, submitter_email });
    return data;
  },

  async list(): Promise<Submission[]> {
    const { data } = await api.get("/submissions");
    return data;
  },

  async get(id: number): Promise<Submission> {
    const { data } = await api.get(`/submissions/${id}`);
    return data;
  },

  async getStatus(id: number): Promise<{ id: number; status: string; submitted_at: string }> {
    const { data } = await api.get(`/submissions/${id}/status`);
    return data;
  },

  async getFeedback(id: number): Promise<SubmissionWithFeedback> {
    const { data } = await api.get(`/submissions/${id}/feedback`);
    return data;
  },
};
