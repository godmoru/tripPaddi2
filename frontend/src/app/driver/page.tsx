"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import dynamic from "next/dynamic";
import JourneyControl from "@/components/driver/JourneyControl";
import AlertForm from "@/components/driver/AlertForm";

// Dynamically import map component to avoid SSR issues with Leaflet
const DriverMap = dynamic(() => import("@/components/driver/DriverMap"), {
    ssr: false,
    loading: () => (
        <div className="h-full flex items-center justify-center bg-gray-100">
            <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
                <p className="text-gray-600">Loading map...</p>
            </div>
        </div>
    ),
});

export default function DriverDashboard() {
    const router = useRouter();
    const { user, isAuthenticated } = useAuth();
    const [currentLocation, setCurrentLocation] = useState<{ lat: number; lng: number } | null>(null);
    const [currentJourneyId, setCurrentJourneyId] = useState<number | null>(null);

    useEffect(() => {
        if (!isAuthenticated) {
            router.push("/auth/login");
            return;
        }

        if (user && user.role !== "DRIVER") {
            router.push("/dashboard");
            return;
        }

        // Get current location
        if (navigator.geolocation) {
            navigator.geolocation.getCurrentPosition(
                (position) => {
                    setCurrentLocation({
                        lat: position.coords.latitude,
                        lng: position.coords.longitude,
                    });
                },
                (error) => {
                    console.error("Error getting location:", error);
                    // Default to a location if geolocation fails
                    setCurrentLocation({ lat: 6.5244, lng: 3.3792 }); // Lagos, Nigeria
                }
            );
        }
    }, [isAuthenticated, user, router]);

    if (!user || !currentLocation) {
        return (
            <div className="min-h-screen flex items-center justify-center bg-gray-50">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-primary-600 mx-auto mb-4"></div>
                    <p className="text-gray-600 text-lg">Loading dashboard...</p>
                </div>
            </div>
        );
    }

    return (
        <div className="h-screen flex flex-col bg-gray-50">
            {/* Header */}
            <header className="bg-white shadow-sm border-b border-gray-200 px-6 py-4">
                <div className="flex items-center justify-between">
                    <div>
                        <h1 className="text-2xl font-bold text-gray-900">Driver Dashboard</h1>
                        <p className="text-sm text-gray-600 mt-1">
                            Welcome back, <span className="font-semibold">{user.full_name}</span>
                        </p>
                    </div>

                    <div className="flex items-center space-x-4">
                        {/* Quick Stats */}
                        <div className="hidden md:flex items-center space-x-6">
                            <div className="text-center">
                                <p className="text-xs text-gray-500">Status</p>
                                <p className="text-sm font-semibold text-secondary-600">Active</p>
                            </div>
                            <div className="text-center">
                                <p className="text-xs text-gray-500">Nearby Drivers</p>
                                <p className="text-sm font-semibold text-primary-600">--</p>
                            </div>
                        </div>

                        {/* Logout Button */}
                        <button
                            onClick={() => {
                                useAuth.getState().logout();
                                router.push("/auth/login");
                            }}
                            className="px-4 py-2 text-sm font-medium text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                        >
                            Logout
                        </button>
                    </div>
                </div>
            </header>

            {/* Main Content - Map */}
            <main className="flex-1 relative">
                <DriverMap currentLocation={currentLocation} userId={user.id} />
            </main>

            {/* Bottom Action Bar */}
            <div className="bg-white border-t border-gray-200 px-6 py-4">
                <div className="flex items-center justify-between max-w-7xl mx-auto">
                    <div className="flex items-center space-x-4">
                        <JourneyControl />
                        <AlertForm journeyId={currentJourneyId} />
                    </div>

                    <div className="flex items-center space-x-2 text-sm text-gray-600">
                        <div className="h-2 w-2 bg-secondary-500 rounded-full animate-pulse"></div>
                        <span>GPS Active</span>
                    </div>
                </div>
            </div>
        </div>
    );
}
