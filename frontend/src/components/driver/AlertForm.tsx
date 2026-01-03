"use client";

import { useState } from "react";
import api from "@/lib/api";

interface AlertFormProps {
    onAlertCreated?: () => void;
    journeyId?: number;
}

export default function AlertForm({ onAlertCreated, journeyId }: AlertFormProps) {
    const [showModal, setShowModal] = useState(false);
    const [loading, setLoading] = useState(false);
    const [formData, setFormData] = useState({
        alert_type: "INFO",
        severity: "MEDIUM",
        title: "",
        description: "",
    });

    const alertTypes = [
        { value: "SECURITY", label: "Security Issue", color: "danger" },
        { value: "VEHICLE_ISSUE", label: "Vehicle Issue", color: "yellow" },
        { value: "EMERGENCY", label: "Emergency", color: "danger" },
        { value: "INFO", label: "Information", color: "blue" },
    ];

    const severityLevels = [
        { value: "LOW", label: "Low", color: "green" },
        { value: "MEDIUM", label: "Medium", color: "yellow" },
        { value: "HIGH", label: "High", color: "orange" },
        { value: "CRITICAL", label: "Critical", color: "danger" },
    ];

    const handleSubmit = async () => {
        if (!formData.title.trim()) {
            alert("Please enter an alert title");
            return;
        }

        if (!journeyId) {
            alert("No active journey. Please start a journey first.");
            return;
        }

        try {
            setLoading(true);

            // Get current location
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    await api.post("/api/alerts", {
                        journey_id: journeyId,
                        alert_type: formData.alert_type,
                        severity: formData.severity,
                        title: formData.title,
                        description: formData.description,
                        latitude: position.coords.latitude,
                        longitude: position.coords.longitude,
                    });

                    setShowModal(false);
                    setFormData({
                        alert_type: "INFO",
                        severity: "MEDIUM",
                        title: "",
                        description: "",
                    });

                    if (onAlertCreated) {
                        onAlertCreated();
                    }

                    alert("Alert created and escalated to management!");
                    setLoading(false);
                },
                async (error) => {
                    // Create alert without location
                    await api.post("/api/alerts", {
                        journey_id: journeyId,
                        alert_type: formData.alert_type,
                        severity: formData.severity,
                        title: formData.title,
                        description: formData.description,
                    });

                    setShowModal(false);
                    setFormData({
                        alert_type: "INFO",
                        severity: "MEDIUM",
                        title: "",
                        description: "",
                    });

                    if (onAlertCreated) {
                        onAlertCreated();
                    }

                    alert("Alert created and escalated to management!");
                    setLoading(false);
                }
            );
        } catch (error: any) {
            console.error("Error creating alert:", error);
            alert(error.response?.data?.detail || "Failed to create alert");
            setLoading(false);
        }
    };

    return (
        <>
            <button
                onClick={() => setShowModal(true)}
                className="px-6 py-3 bg-danger-600 hover:bg-danger-700 text-white font-semibold rounded-lg transition-colors shadow-sm flex items-center space-x-2"
            >
                <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                <span>Report Alert</span>
            </button>

            {/* Alert Modal */}
            {showModal && (
                <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
                    <div className="bg-white rounded-xl p-6 max-w-lg w-full max-h-[90vh] overflow-y-auto">
                        <div className="flex items-center justify-between mb-4">
                            <h3 className="text-xl font-bold text-gray-900">Report Alert</h3>
                            <button
                                onClick={() => setShowModal(false)}
                                className="text-gray-400 hover:text-gray-600"
                            >
                                <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                                </svg>
                            </button>
                        </div>

                        <div className="space-y-4">
                            {/* Alert Type */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Alert Type
                                </label>
                                <div className="grid grid-cols-2 gap-2">
                                    {alertTypes.map((type) => (
                                        <button
                                            key={type.value}
                                            onClick={() => setFormData({ ...formData, alert_type: type.value })}
                                            className={`px-4 py-2 rounded-lg font-medium transition-colors ${formData.alert_type === type.value
                                                    ? `bg-${type.color}-600 text-white`
                                                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                                                }`}
                                        >
                                            {type.label}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            {/* Severity */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Severity
                                </label>
                                <div className="grid grid-cols-4 gap-2">
                                    {severityLevels.map((level) => (
                                        <button
                                            key={level.value}
                                            onClick={() => setFormData({ ...formData, severity: level.value })}
                                            className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${formData.severity === level.value
                                                    ? `bg-${level.color}-600 text-white`
                                                    : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                                                }`}
                                        >
                                            {level.label}
                                        </button>
                                    ))}
                                </div>
                            </div>

                            {/* Title */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Title
                                </label>
                                <input
                                    type="text"
                                    value={formData.title}
                                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                                    placeholder="Brief description of the issue"
                                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-danger-500 focus:border-transparent"
                                />
                            </div>

                            {/* Description */}
                            <div>
                                <label className="block text-sm font-medium text-gray-700 mb-2">
                                    Description (Optional)
                                </label>
                                <textarea
                                    value={formData.description}
                                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                                    placeholder="Additional details..."
                                    rows={4}
                                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-danger-500 focus:border-transparent"
                                />
                            </div>

                            {/* Info */}
                            <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                                <p className="text-sm text-blue-800">
                                    <strong>Note:</strong> This alert will be automatically escalated to your Branch Manager and Security Officer.
                                </p>
                            </div>

                            {/* Actions */}
                            <div className="flex space-x-3 pt-2">
                                <button
                                    onClick={() => setShowModal(false)}
                                    className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 font-semibold rounded-lg hover:bg-gray-50 transition-colors"
                                >
                                    Cancel
                                </button>
                                <button
                                    onClick={handleSubmit}
                                    disabled={loading}
                                    className="flex-1 px-4 py-2 bg-danger-600 hover:bg-danger-700 text-white font-semibold rounded-lg transition-colors disabled:opacity-50"
                                >
                                    {loading ? "Sending..." : "Send Alert"}
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </>
    );
}
