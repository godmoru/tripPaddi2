"use client";

import { useState } from "react";
import api from "@/lib/api";

interface JourneyControlProps {
    onJourneyStarted?: () => void;
    onJourneyEnded?: () => void;
}

export default function JourneyControl({ onJourneyStarted, onJourneyEnded }: JourneyControlProps) {
    const [isActive, setIsActive] = useState(false);
    const [currentJourneyId, setCurrentJourneyId] = useState<number | null>(null);
    const [routeName, setRouteName] = useState("");
    const [showStartModal, setShowStartModal] = useState(false);
    const [loading, setLoading] = useState(false);

    const startJourney = async () => {
        if (!routeName.trim()) {
            alert("Please enter a route name");
            return;
        }

        try {
            setLoading(true);

            // Get current location
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    const response = await api.post("/api/journeys/start", {
                        vehicle_id: 1, // This should come from vehicle selection
                        route_name: routeName,
                        start_latitude: position.coords.latitude,
                        start_longitude: position.coords.longitude,
                    });

                    setCurrentJourneyId(response.data.id);
                    setIsActive(true);
                    setShowStartModal(false);
                    setRouteName("");

                    if (onJourneyStarted) {
                        onJourneyStarted();
                    }

                    // Start sending location updates
                    startLocationUpdates(response.data.id);
                },
                (error) => {
                    console.error("Error getting location:", error);
                    alert("Could not get your location. Please enable location services.");
                    setLoading(false);
                }
            );
        } catch (error: any) {
            console.error("Error starting journey:", error);
            alert(error.response?.data?.detail || "Failed to start journey");
            setLoading(false);
        }
    };

    const startLocationUpdates = (journeyId: number) => {
        const intervalId = setInterval(() => {
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    try {
                        await api.put(`/api/journeys/${journeyId}/location`, {
                            latitude: position.coords.latitude,
                            longitude: position.coords.longitude,
                            speed_kmh: position.coords.speed ? position.coords.speed * 3.6 : null,
                            heading: position.coords.heading,
                            accuracy_meters: position.coords.accuracy,
                        });
                    } catch (error) {
                        console.error("Error updating location:", error);
                    }
                },
                (error) => {
                    console.error("Error getting location:", error);
                }
            );
        }, 10000); // Update every 10 seconds

        // Store interval ID to clear later
        (window as any).locationUpdateInterval = intervalId;
    };

    const endJourney = async () => {
        if (!currentJourneyId) return;

        try {
            setLoading(true);

            // Clear location updates
            if ((window as any).locationUpdateInterval) {
                clearInterval((window as any).locationUpdateInterval);
            }

            // Get current location for end point
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    await api.post(`/api/journeys/${currentJourneyId}/end`, {
                        end_latitude: position.coords.latitude,
                        end_longitude: position.coords.longitude,
                    });

                    setIsActive(false);
                    setCurrentJourneyId(null);
                    setLoading(false);

                    if (onJourneyEnded) {
                        onJourneyEnded();
                    }
                },
                async (error) => {
                    // End journey even if we can't get location
                    await api.post(`/api/journeys/${currentJourneyId}/end`, {});
                    setIsActive(false);
                    setCurrentJourneyId(null);
                    setLoading(false);
                }
            );
        } catch (error: any) {
            console.error("Error ending journey:", error);
            alert(error.response?.data?.detail || "Failed to end journey");
            setLoading(false);
        }
    };

    return (
        <>
            {!isActive ? (
                <button
                    onClick={() => setShowStartModal(true)}
                    className="px-6 py-3 bg-secondary-600 hover:bg-secondary-700 text-white font-semibold rounded-lg transition-colors shadow-sm flex items-center space-x-2"
                >
                    <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                    <span>Start Journey</span>
                </button>
            ) : (
                <button
                    onClick={endJourney}
                    disabled={loading}
                    className="px-6 py-3 bg-danger-600 hover:bg-danger-700 text-white font-semibold rounded-lg transition-colors shadow-sm flex items-center space-x-2 disabled:opacity-50"
                >
                    <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 10a1 1 0 011-1h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1v-4z" />
                    </svg>
                    <span>End Journey</span>
                </button>
            )}

            {/* Start Journey Modal */}
            {showStartModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                    <div className="bg-white rounded-xl p-6 max-w-md w-full mx-4">
                        <h3 className="text-xl font-bold text-gray-900 mb-4">Start New Journey</h3>

                        <div className="mb-4">
                            <label className="block text-sm font-medium text-gray-700 mb-2">
                                Route Name
                            </label>
                            <input
                                type="text"
                                value={routeName}
                                onChange={(e) => setRouteName(e.target.value)}
                                placeholder="e.g., Lagos to Ibadan"
                                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-secondary-500 focus:border-transparent"
                            />
                        </div>

                        <div className="flex space-x-3">
                            <button
                                onClick={() => setShowStartModal(false)}
                                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-colors"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={startJourney}
                                disabled={loading}
                                className="flex-1 px-4 py-2 bg-secondary-600 hover:bg-secondary-700 text-white font-semibold rounded-lg transition-colors disabled:opacity-50"
                            >
                                {loading ? "Starting..." : "Start"}
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </>
    );
}
