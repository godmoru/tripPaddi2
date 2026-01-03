"use client";

import { useEffect, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup, Circle, useMap } from "react-leaflet";
import { Icon, LatLngExpression } from "leaflet";
import "leaflet/dist/leaflet.css";
import api from "@/lib/api";
import { NearbyDriverInfo } from "@/types";

// Fix for default marker icons in react-leaflet
import L from "leaflet";
delete (L.Icon.Default.prototype as any)._getIconUrl;
L.Icon.Default.mergeOptions({
    iconRetinaUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png",
    iconUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png",
    shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
});

interface DriverMapProps {
    currentLocation: { lat: number; lng: number };
    userId: number;
}

// Component to update map view when location changes
function MapUpdater({ center }: { center: LatLngExpression }) {
    const map = useMap();
    useEffect(() => {
        map.setView(center, map.getZoom());
    }, [center, map]);
    return null;
}

export default function DriverMap({ currentLocation, userId }: DriverMapProps) {
    const [nearbyDrivers, setNearbyDrivers] = useState<NearbyDriverInfo[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    // Fetch nearby drivers
    useEffect(() => {
        const fetchNearbyDrivers = async () => {
            try {
                setLoading(true);
                const response = await api.get("/api/journeys/nearby", {
                    params: {
                        latitude: currentLocation.lat,
                        longitude: currentLocation.lng,
                        max_distance: 100, // 100km radius
                    },
                });
                setNearbyDrivers(response.data.drivers || []);
                setError(null);
            } catch (err: any) {
                console.error("Error fetching nearby drivers:", err);
                setError(err.response?.data?.detail || "Failed to load nearby drivers");
            } finally {
                setLoading(false);
            }
        };

        fetchNearbyDrivers();

        // Refresh every 30 seconds
        const interval = setInterval(fetchNearbyDrivers, 30000);
        return () => clearInterval(interval);
    }, [currentLocation]);

    // Custom icons
    const currentDriverIcon = new Icon({
        iconUrl: "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-green.png",
        shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41],
    });

    const nearbyDriverIcon = new Icon({
        iconUrl: "https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-blue.png",
        shadowUrl: "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png",
        iconSize: [25, 41],
        iconAnchor: [12, 41],
        popupAnchor: [1, -34],
        shadowSize: [41, 41],
    });

    return (
        <div className="relative h-full w-full">
            {/* Loading Overlay */}
            {loading && (
                <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-white px-4 py-2 rounded-lg shadow-lg">
                    <div className="flex items-center space-x-2">
                        <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary-600"></div>
                        <span className="text-sm text-gray-700">Loading nearby drivers...</span>
                    </div>
                </div>
            )}

            {/* Error Message */}
            {error && (
                <div className="absolute top-4 left-1/2 transform -translate-x-1/2 z-[1000] bg-danger-50 border border-danger-200 text-danger-700 px-4 py-2 rounded-lg shadow-lg">
                    <p className="text-sm">{error}</p>
                </div>
            )}

            {/* Driver Count */}
            <div className="absolute top-4 right-4 z-[1000] bg-white px-4 py-3 rounded-lg shadow-lg">
                <div className="text-center">
                    <p className="text-2xl font-bold text-primary-600">{nearbyDrivers.length}</p>
                    <p className="text-xs text-gray-600">Nearby Drivers</p>
                </div>
            </div>

            {/* Map */}
            <MapContainer
                center={[currentLocation.lat, currentLocation.lng]}
                zoom={12}
                className="h-full w-full z-0"
                zoomControl={true}
            >
                <MapUpdater center={[currentLocation.lat, currentLocation.lng]} />

                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />

                {/* Current Driver Location */}
                <Marker position={[currentLocation.lat, currentLocation.lng]} icon={currentDriverIcon}>
                    <Popup>
                        <div className="p-2">
                            <h3 className="font-bold text-secondary-700 mb-1">Your Location</h3>
                            <p className="text-xs text-gray-600">
                                Lat: {currentLocation.lat.toFixed(4)}, Lng: {currentLocation.lng.toFixed(4)}
                            </p>
                        </div>
                    </Popup>
                </Marker>

                {/* 100km radius circle */}
                <Circle
                    center={[currentLocation.lat, currentLocation.lng]}
                    radius={100000} // 100km in meters
                    pathOptions={{
                        color: "#3b82f6",
                        fillColor: "#3b82f6",
                        fillOpacity: 0.1,
                        weight: 2,
                        dashArray: "5, 5",
                    }}
                />

                {/* Nearby Drivers */}
                {nearbyDrivers.map((driver) => (
                    <Marker
                        key={driver.driver_id}
                        position={[driver.current_latitude, driver.current_longitude]}
                        icon={nearbyDriverIcon}
                    >
                        <Popup>
                            <div className="p-2 min-w-[200px]">
                                <h3 className="font-bold text-primary-700 mb-2">{driver.driver_name}</h3>

                                <div className="space-y-1 text-sm">
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Vehicle:</span>
                                        <span className="font-semibold">{driver.vehicle_plate}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Make:</span>
                                        <span>{driver.vehicle_make} {driver.vehicle_model}</span>
                                    </div>
                                    <div className="flex justify-between">
                                        <span className="text-gray-600">Distance:</span>
                                        <span className="font-semibold text-primary-600">{driver.distance_km} km</span>
                                    </div>
                                    {driver.speed_kmh && (
                                        <div className="flex justify-between">
                                            <span className="text-gray-600">Speed:</span>
                                            <span>{driver.speed_kmh} km/h</span>
                                        </div>
                                    )}
                                </div>

                                <div className="mt-3 pt-3 border-t border-gray-200">
                                    <a
                                        href={`tel:${driver.driver_phone}`}
                                        className="block w-full text-center bg-primary-600 hover:bg-primary-700 text-white text-sm font-semibold py-2 px-3 rounded transition-colors"
                                    >
                                        Call Driver
                                    </a>
                                </div>
                            </div>
                        </Popup>
                    </Marker>
                ))}
            </MapContainer>

            {/* Legend */}
            <div className="absolute bottom-4 left-4 z-[1000] bg-white px-4 py-3 rounded-lg shadow-lg">
                <h4 className="text-xs font-semibold text-gray-700 mb-2">Legend</h4>
                <div className="space-y-1">
                    <div className="flex items-center space-x-2">
                        <div className="w-3 h-3 bg-secondary-500 rounded-full"></div>
                        <span className="text-xs text-gray-600">Your Location</span>
                    </div>
                    <div className="flex items-center space-x-2">
                        <div className="w-3 h-3 bg-primary-500 rounded-full"></div>
                        <span className="text-xs text-gray-600">Nearby Drivers</span>
                    </div>
                    <div className="flex items-center space-x-2">
                        <div className="w-8 h-0.5 border-t-2 border-dashed border-primary-500"></div>
                        <span className="text-xs text-gray-600">100km Radius</span>
                    </div>
                </div>
            </div>
        </div>
    );
}
