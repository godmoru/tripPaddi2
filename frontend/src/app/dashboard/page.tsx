"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";

export default function DashboardRouter() {
    const router = useRouter();
    const { user, isAuthenticated } = useAuth();

    useEffect(() => {
        if (!isAuthenticated) {
            router.push("/auth/login");
            return;
        }

        if (user) {
            // Route based on role
            switch (user.role) {
                case "ADMIN":
                    router.push("/dashboard/admin");
                    break;
                case "MANAGER":
                    router.push("/dashboard/manager");
                    break;
                case "BRANCH_MANAGER":
                    router.push("/dashboard/branch-manager");
                    break;
                case "SECURITY_OFFICER":
                    router.push("/dashboard/security");
                    break;
                case "DRIVER":
                    router.push("/driver");
                    break;
                default:
                    router.push("/auth/login");
            }
        }
    }, [isAuthenticated, user, router]);

    return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50">
            <div className="text-center">
                <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto mb-4"></div>
                <p className="text-gray-600 text-lg">Redirecting...</p>
            </div>
        </div>
    );
}
