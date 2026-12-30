import { api } from "./api";

export interface StaffUser {
  staff_user_id: number;
  full_name: string;
  email: string;
  role: "admin" | "staff";
}

interface LoginResponse {
  message: string;
  staff: StaffUser;
}

interface MeResponse {
  staff: StaffUser;
}

export const authApi = {
  login: async (email: string, password: string) => {
    const response = await api.post<LoginResponse>("/auth/login", {
      email,
      password,
    });
    return response.data.staff;
  },

  me: async () => {
    const response = await api.get<MeResponse>("/auth/me");
    return response.data.staff;
  },

  logout: async () => {
    await api.post("/auth/logout");
  },
};