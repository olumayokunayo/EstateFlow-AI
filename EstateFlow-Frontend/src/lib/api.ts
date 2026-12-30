import axios from "axios";
import type {
  CorrectionPayload,
  EnquiryDetailResponse,
  EnquiryListResponse,
  ExtractionResponse,
  ReviewPayload,
  SubmitEnquiryPayload,
  SubmitEnquiryResponse,
} from "../types";

const baseURL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

export const api = axios.create({
  baseURL,
  timeout: 20_000,
  withCredentials: true,
  headers: { "Content-Type": "application/json" },
});

export function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail: unknown = error.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((item: { msg?: string }) => item.msg ?? "Invalid input").join("; ");
    }
    if (!error.response) return "Cannot reach EstateFlow AI backend. Check that the API is running.";
    if (error.response.status === 409) return "This record has changed or has already been reviewed. Refresh and try again.";
    return `Request failed (${error.response.status}). Please try again.`;
  }
  return error instanceof Error ? error.message : "An unexpected error occurred.";
}

export const enquiryApi = {
  list: async (params: {
    enquiry_type?: string;
    enquiry_status?: string;
    ai_processing_status?: string;
    customer_match_status?: string;
    limit?: number;
    offset?: number;
  } = {}) => (await api.get<EnquiryListResponse>("/enquiries", { params })).data,

  get: async (id: number) =>
    (await api.get<EnquiryDetailResponse>(`/enquiries/${id}`)).data,

  create: async (payload: SubmitEnquiryPayload) =>
    (await api.post<SubmitEnquiryResponse>("/enquiries", payload)).data,
};

export const extractionApi = {
  get: async (id: number) =>
    (await api.get<ExtractionResponse>(`/extractions/${id}`)).data,

  approved: async (id: number) =>
    (await api.get<Record<string, unknown>>(`/extractions/${id}/approved`)).data,

  correct: async (id: number, payload: CorrectionPayload) =>
    (await api.post(`/extractions/${id}/corrections`, payload)).data,

  review: async (id: number, payload: ReviewPayload) =>
    (await api.post(`/extractions/${id}/review`, payload)).data,
};
