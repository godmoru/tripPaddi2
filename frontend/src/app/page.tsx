"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useAuth } from "@/hooks/useAuth";

export default function Home() {
    const router = useRouter();
    const { isAuthenticated, user } = useAuth();

    useEffect(() => {
        if (isAuthenticated && user) {
            // Redirect based on role
            if (user.role === "DRIVER") {
                router.push("/driver");
            } else {
                router.push("/dashboard");
            }
        } else {
            router.push("/auth/login");
        }
    }, [isAuthenticated, user, router]);

    return (
        <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-500 to-primary-700">
            <div className="text-white text-center">
                <div className="animate-spin rounded-full h-16 w-16 border-t-2 border-b-2 border-white mx-auto mb-4"></div>
                <p className="text-xl font-semibold">Loading...</p>
            </div>
        </div>
    );
}
