// User roles
export enum UserRole {
    ADMIN = "ADMIN",
    MANAGER = "MANAGER",
    BRANCH_MANAGER = "BRANCH_MANAGER",
    SECURITY_OFFICER = "SECURITY_OFFICER",
    DRIVER = "DRIVER",
}

// User interface
export interface User {
    id: number;
    email: string;
    full_name: string;
    phone_number: string;
    role: UserRole;
    organization_id: number;
    is_active: boolean;
    mfa_enabled: boolean;
    last_login: string | null;
    created_at: string;
}

// Organization interface
export interface Organization {
    id: number;
    name: string;
    subscription_tier: string;
    is_active: boolean;
    settings: Record<string, any>;
    created_at: string;
    updated_at: string;
}

// Vehicle interface
export interface Vehicle {
    id: number;
    plate_number: string;
    make: string;
    model: string;
    year: number;
    vin: string | null;
    organization_id: number;
    assigned_driver_id: number | null;
    status: "ACTIVE" | "INACTIVE" | "MAINTENANCE";
    created_at: string;
    updated_at: string;
}

// Driver profile interface
export interface DriverProfile {
    id: number;
    user_id: number;
    license_number: string;
    license_expiry: string;
    branch_id: number | null;
    emergency_contact: string | null;
    is_available: boolean;
    created_at: string;
    user: User;
}

// Journey interface
export interface Journey {
    id: number;
    vehicle_id: number;
    driver_id: number;
    route_name: string;
    start_time: string;
    end_time: string | null;
    status: "IN_PROGRESS" | "COMPLETED" | "CANCELLED";
    distance_km: number | null;
    created_at: string;
}

// Location interface
export interface Location {
    id: number;
    journey_id: number;
    latitude: number;
    longitude: number;
    speed_kmh: number | null;
    heading: number | null;
    accuracy_meters: number | null;
    timestamp: string;
}

// Nearby driver info
export interface NearbyDriverInfo {
    driver_id: number;
    driver_name: string;
    driver_phone: string;
    vehicle_plate: string;
    vehicle_make: string;
    vehicle_model: string;
    current_latitude: number;
    current_longitude: number;
    distance_km: number;
    heading: number | null;
    speed_kmh: number | null;
    last_updated: string;
}

// Alert interface
export interface Alert {
    id: number;
    journey_id: number;
    reported_by: number;
    alert_type: "SECURITY" | "VEHICLE_ISSUE" | "EMERGENCY" | "INFO";
    severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
    title: string;
    description: string | null;
    status: "OPEN" | "ACKNOWLEDGED" | "RESOLVED";
    escalated_to: number[];
    created_at: string;
    updated_at: string;
    resolved_at: string | null;
}

// Message interface
export interface Message {
    id: number;
    sender_id: number;
    recipient_id: number;
    message_text: string;
    is_read: boolean;
    created_at: string;
}

// Auth types
export interface LoginRequest {
    email: string;
    password: string;
}

export interface RegisterOrganizationRequest {
    organization_name: string;
    admin_email: string;
    admin_password: string;
    admin_full_name: string;
    admin_phone_number: string;
}

export interface TokenResponse {
    access_token: string;
    refresh_token: string;
    token_type: string;
}
