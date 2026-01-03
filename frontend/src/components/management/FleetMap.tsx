"use client";

import { useEffect, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup, useMap } from "react-leaflet";
import { Icon, LatLngExpression } from "leaflet";
import "leaflet/dist/leaflet.css";
import api from "@/lib/api";
import { Journey, NearbyDriverInfo } from "@/types";

// Fix for default marker icons
import L from "leaflet";
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png",
    iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png",
    shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
});

interface FleetMapProps {
    userId: number;
}

function MapUpdater({ center }: { center: LatLngExpression }) {
    const map = useMap();
    useEffect(() => {
        map.setView(center, map.getZoom());
    }, [center, map]);
    return null;
}

export default function FleetMap({ userId }: FleetMapProps) {
    const [activeJourneys, setActiveJourneys] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [center, setCenter] = useState<LatLngExpression>([6.5244, 3.3792]); // Default: Lagos

    useEffect(() => {
        fetchActiveJourneys();
        const interval = setInterval(fetchActiveJourneys, 30000); // Refresh every 30s
        return () => clearInterval(interval);
    }, []);

    const fetchActiveJourneys = async () => {
        try {
            setLoading(true);
            const response = await api.get("/api/journeys/active");

            // For each journey, get the latest location
            const journeysWithLocations = await Promise.all(
                response.data.map(async (journey: Journey) => {
                    try {
                        // This would need a new endpoint to get latest location for a journey
                        // For now, we'll use mock data
                        return {
                            ...journey,
                            latitude: 6.5244 + (Math.random() - 0.5) * 0.5,
                            longitude: 3.3792 + (Math.random() - 0.5) * 0.5,
                        };
                    } catch (error) {
                        return null;
                    }
                })
            );

            const validJourneys = journeysWithLocations.filter(j => j !== null);
            setActiveJourneys(validJourneys);

            // Set center to first journey if available
            if (validJourneys.length > 0) {
                setCenter([validJourneys[0].latitude, validJourneys[0].longitude]);
            }
        } catch (error) {
            console.error("Error fetching active journeys:", error);
        } finally {
            setLoading(false);
        }
    };

    const vehicleIcon = new Icon({
        iconUrl: "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png",
        shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41],
    });

    return (
        <div className="relative h-full w-full">
            {loading && (
                <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-white px-4 py-2 rounded-lg shadow-lg">
                    <div className="flex items-center space-x-2">
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary-600"></div>
                        <span className="text-sm text-gray-700">Loading fleet...</span>
                    </div>
                </div>
            )}

            <div className="absolute top-4 right-4 z-[1000] bg-white px-4 py-3 rounded-lg shadow-lg">
                <div className="text-center">
                    <p className="text-2xl font-bold text-primary-600">{activeJourneys.length}</p>
                    <p className="text-xs text-gray-600">Active Vehicles</p>
                </div>
            </div>

            <MapContainer
                center={center}
                zoom={11}
                className="h-full w-full z-0"
                zoomControl={true}
            >
                <MapUpdater center={center} />

                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                {activeJourneys.map((journey) => (
                    <Marker
                        key={journey.id}
                        position={[journey.latitude, journey.longitude]}
                        icon={vehicleIcon}
                    >
                        <Popup>
                            <div className="p-2 min-w-[200px]">
                                <h3 className="font-bold text-primary-700 mb-2">Journey #{journey.id}</h3>

                                <div className="space-y-1 text-sm">
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Route:</span>
                                        <span className="font-semibold">{journey.route_name}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Status:</span>
                                        <span className="font-semibold text-secondary-600">{journey.status}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Started:</span>
                                        <span>{new Date(journey.start_time).toLocaleTimeString()}</span>
                                    </div>
                                </div>
                            </div>
                        </Popup>
                    </Marker>
                ))}
            </MapContainer>

            <div className="absolute bottom-4 left-4 z-[1000] bg-white px-4 py-3 rounded-lg shadow-lg">
                <h4 className="text-xs font-semibold text-gray-700 mb-2">Legend</h4>
                <div className="flex items-center space-x-2">
                    <div className="w-3 h-3 bg-secondary-500 rounded-full"></div>
                    <span className="text-xs text-gray-600">Active Vehicle</span>
                </div>
            </div>
        </div>
    );
}
