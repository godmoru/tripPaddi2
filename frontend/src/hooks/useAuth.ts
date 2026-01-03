import { create } from "zustand";
import { persist } from "zustand/middleware";
import { User, LoginRequest, RegisterOrganizationRequest, TokenResponse } from "@/types";
import api from "@/lib/api";

interface AuthState {
    user: User | null;
    accessToken: string | null;
    refreshToken: string | null;
    isAuthenticated: boolean;
    isLoading: boolean;
    error: string | null;

    login: (credentials: LoginRequest) => Promise<void>;
    register: (data: RegisterOrganizationRequest) => Promise<void>;
    logout: () => void;
    setUser: (user: User) => void;
    clearError: () => void;
}

export const useAuth = create<AuthState>()(
    persist(
        (set) => ({
            user: null,
            accessToken: null,
            refreshToken: null,
            isAuthenticated: false,
            isLoading: false,
            error: null,

            login: async (credentials: LoginRequest) => {
                set({ isLoading: true, error: null });
                try {
                    const response = await api.post<TokenResponse>("/api/auth/login", credentials);
                    const { access_token, refresh_token } = response.data;

                    // Store tokens
                    localStorage.setItem("access_token", access_token);
                    localStorage.setItem("refresh_token", refresh_token);

                    // Decode JWT to get user info (simple decode, not verification)
                    const payload = JSON.parse(atob(access_token.split(".")[1]));

                    // Fetch full user details
                    const userResponse = await api.get<User>("/api/users/me");

                    set({
                        accessToken: access_token,
                        refreshToken: refresh_token,
                        user: userResponse.data,
                        isAuthenticated: true,
                        isLoading: false,
                    });
                } catch (error: any) {
                    set({
                        error: error.response?.data?.detail || "Login failed",
                        isLoading: false,
                    });
                    throw error;
                }
            },

            register: async (data: RegisterOrganizationRequest) => {
                set({ isLoading: true, error: null });
                try {
                    const response = await api.post<TokenResponse>("/api/auth/register", data);
                    const { access_token, refresh_token } = response.data;

                    // Store tokens
                    localStorage.setItem("access_token", access_token);
                    localStorage.setItem("refresh_token", refresh_token);

                    // Fetch user details
                    const userResponse = await api.get<User>("/api/users/me");

                    set({
                        accessToken: access_token,
                        refreshToken: refresh_token,
                        user: userResponse.data,
                        isAuthenticated: true,
                        isLoading: false,
                    });
                } catch (error: any) {
                    set({
                        error: error.response?.data?.detail || "Registration failed",
                        isLoading: false,
                    });
                    throw error;
                }
            },

            logout: () => {
                localStorage.removeItem("access_token");
                localStorage.removeItem("refresh_token");
                set({
                    user: null,
                    accessToken: null,
                    refreshToken: null,
                    isAuthenticated: false,
                });
            },

            setUser: (user: User) => {
                set({ user });
            },

            clearError: () => {
                set({ error: null });
            },
        }),
        {
            name: "auth-storage",
            partialize: (state) => ({
                user: state.user,
                accessToken: state.accessToken,
                refreshToken: state.refreshToken,
                isAuthenticated: state.isAuthenticated,
            }),
        }
    )
);
