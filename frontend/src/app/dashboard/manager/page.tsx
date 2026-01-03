"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/hooks/useAuth";
import api from "@/lib/api";
import dynamic from "next/dynamic";

const FleetMap = dynamic(() => import("@/components/management/FleetMap"), {
    ssr: false,
    loading: () => <div className="h-full flex items-center justify-center bg-gray-100"><p>Loading map...</p></div>,
});

export default function ManagerDashboard() {
    const router = useRouter();
    const { user, isAuthenticated } = useAuth();
    const [stats, setStats] = useState({
        activeJourneys: 0,
        totalVehicles: 0,
        openAlerts: 0,
        totalDrivers: 0,
    });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        if (!isAuthenticated) {
            router.push("/auth/login");
            return;
        }

        if (user && user.role === "DRIVER") {
            router.push("/driver");
            return;
        }

        fetchData();
    }, [isAuthenticated, user, router]);

    const fetchData = async () => {
        try {
            setLoading(true);
            const [journeysRes, vehiclesRes, alertsRes, usersRes] = await Promise.all([
                api.get("/api/journeys/active"),
                api.get("/api/vehicles"),
                api.get("/api/alerts?status=OPEN"),
                api.get("/api/users?role_filter=DRIVER"),
            ]);

            setStats({
                activeJourneys: journeysRes.data.length,
                totalVehicles: vehiclesRes.data.length,
                openAlerts: alertsRes.data.length,
                totalDrivers: usersRes.data.length,
            });
        } catch (error) {
            console.error("Error fetching data:", error);
        } finally {
            setLoading(false);
        }
    };

    if (loading || !user) {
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
                        <h1 className="text-2xl font-bold text-gray-900">Manager Dashboard</h1>
                        <p className="text-sm text-gray-600 mt-1">
                            Fleet Overview - <span className="font-semibold">{user.full_name}</span>
                        </p>
                    </div>

                    <div className="flex items-center space-x-4">
                        <button
                            onClick={() => router.push("/dashboard/admin")}
                            className="px-4 py-2 text-sm font-medium text-primary-600 hover:text-primary-700 hover:bg-primary-50 rounded-lg transition-colors"
                        >
                            Admin View
                        </button>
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

            {/* Stats Bar */}
            <div className="bg-white border-b border-gray-200 px-6 py-4">
                <div className="grid grid-cols-4 gap-6">
                    <div className="text-center">
                        <p className="text-2xl font-bold text-primary-600">{stats.activeJourneys}</p>
                        <p className="text-xs text-gray-600 mt-1">Active Journeys</p>
                    </div>
                    <div className="text-center">
                        <p className="text-2xl font-bold text-secondary-600">{stats.totalVehicles}</p>
                        <p className="text-xs text-gray-600 mt-1">Total Vehicles</p>
                    </div>
                    <div className="text-center">
                        <p className="text-2xl font-bold text-danger-600">{stats.openAlerts}</p>
                        <p className="text-xs text-gray-600 mt-1">Open Alerts</p>
                    </div>
                    <div className="text-center">
                        <p className="text-2xl font-bold text-blue-600">{stats.totalDrivers}</p>
                        <p className="text-xs text-gray-600 mt-1">Total Drivers</p>
                    </div>
                </div>
            </div>

            {/* Fleet Map */}
            <div className="flex-1 relative">
                <FleetMap userId={user.id} />
            </div>

            {/* Action Bar */}
            <div className="bg-white border-t border-gray-200 px-6 py-4">
                <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-4">
                        <button
                            onClick={() => router.push("/dashboard/admin/vehicles")}
                            className="px-6 py-2 bg-primary-600 hover:bg-primary-700 text-white font-semibold rounded-lg transition-colors text-sm"
                        >
                            Manage Vehicles
                        </button>
                        <button
                            onClick={() => router.push("/dashboard/alerts")}
                            className="px-6 py-2 bg-danger-600 hover:bg-danger-700 text-white font-semibold rounded-lg transition-colors text-sm"
                        >
                            View Alerts ({stats.openAlerts})
                        </button>
                    </div>

                    <div className="text-sm text-gray-600">
                        Last updated: {new Date().toLocaleTimeString()}
                    </div>
                </div>
            </div>
        </div>
    );
}
