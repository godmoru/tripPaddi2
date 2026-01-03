# Driver Partners Monitor & Tracking App

A comprehensive multi-tenant driver monitoring and tracking application built with FastAPI, PostgreSQL, and Next.js.

## Features

### Core Functionality
- **Multi-tenant Architecture**: Complete organization isolation with subscription tiers
- **Role-based Access Control**: 5 distinct roles (Admin, Manager, Branch Manager, Security Officer, Driver)
- **Real-time Location Tracking**: PostGIS-powered geospatial queries for efficient location management
- **Nearby Driver Discovery**: Drivers can see others within 100km radius with detailed information
- **Journey Management**: Start/stop journeys with automatic location updates every 10 seconds
- **Alert System**: Create and manage alerts with automatic escalation to managers and security officers
- **Fleet Management**: Complete vehicle and driver management system
- **Data Export**: Export journeys, alerts, and vehicles to CSV format
- **Military-grade Security**: AES-256 encryption, JWT auth, bcrypt password hashing

### User Dashboards
- **Admin Dashboard**: Full system overview with stats, vehicle/user management, and export functionality
- **Manager Dashboard**: Fleet overview with real-time map showing all active vehicles
- **Driver Dashboard**: Interactive map showing nearby drivers, journey controls, and alert reporting

## Technology Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with PostGIS extension
- **ORM**: SQLAlchemy
- **Authentication**: JWT with refresh tokens
- **Security**: AES-256 encryption, bcrypt password hashing
- **Validation**: Pydantic schemas

### Frontend
- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **Maps**: React-Leaflet with OpenStreetMap
- **HTTP Client**: Axios with interceptors

## Setup Instructions

### Prerequisites
- Python 3.9+
- PostgreSQL 14+ with PostGIS extension
- Node.js 18+
- npm or yarn

### Backend Setup

1. **Install PostgreSQL with PostGIS**
```bash
# macOS
brew install postgresql postgis
brew services start postgresql

# Create database
createdb driver_tracking_db

# Enable PostGIS extension
psql driver_tracking_db -c "CREATE EXTENSION postgis;"
```

2. **Set up Python environment**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```env
DATABASE_URL=postgresql://username:password@localhost/driver_tracking_db
JWT_SECRET_KEY=your-secret-key-here
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key-here
ENCRYPTION_KEY=your-32-byte-encryption-key-here
CORS_ORIGINS=http://localhost:3000
```

4. **Run the server**
```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Frontend Setup

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Configure environment variables**
```bash
cp .env.local.example .env.local
```

Edit `.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

3. **Run development server**
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage Guide

### 1. Register an Organization

1. Navigate to `http://localhost:3000/auth/register`
2. Fill in organization details:
   - Organization name
   - Admin email and password
   - Admin full name and phone number
3. Click "Create Organization"

### 2. Login

1. Go to `http://localhost:3000/auth/login`
2. Enter your email and password
3. You'll be redirected to the appropriate dashboard based on your role

### 3. Admin Dashboard

As an admin, you can:
- View system statistics (vehicles, drivers, journeys, alerts)
- Manage vehicles (add, edit, delete, assign to drivers)
- Manage users (create users with different roles)
- Export data to CSV (journeys, alerts, vehicles)

### 4. Manager Dashboard

As a manager, you can:
- View fleet overview with real-time map
- See all active journeys
- Monitor open alerts
- Access vehicle and driver management

### 5. Driver Dashboard

As a driver, you can:
- View your current location on an interactive map
- See nearby drivers within 100km radius
- Start and end journeys
- Report alerts (security, vehicle issues, emergencies)
- Call other drivers directly from the map

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register organization
- `POST /api/auth/login` - Login
- `POST /api/auth/refresh` - Refresh access token

### Users
- `GET /api/users/me` - Get current user
- `POST /api/users` - Create user
- `GET /api/users` - List users
- `PUT /api/users/{id}` - Update user
- `POST /api/users/drivers` - Create driver profile
- `GET /api/users/drivers` - List drivers

### Vehicles
- `POST /api/vehicles` - Create vehicle
- `GET /api/vehicles` - List vehicles
- `GET /api/vehicles/{id}` - Get vehicle
- `PUT /api/vehicles/{id}` - Update vehicle
- `POST /api/vehicles/{id}/assign` - Assign to driver
- `DELETE /api/vehicles/{id}` - Delete vehicle

### Journeys
- `POST /api/journeys/start` - Start journey
- `PUT /api/journeys/{id}/location` - Update location
- `POST /api/journeys/{id}/end` - End journey
- `GET /api/journeys/nearby` - Get nearby drivers
- `GET /api/journeys/active` - Get active journeys

### Alerts
- `POST /api/alerts` - Create alert
- `GET /api/alerts` - Get alerts (role-filtered)
- `PUT /api/alerts/{id}/acknowledge` - Acknowledge alert
- `PUT /api/alerts/{id}/resolve` - Resolve alert

### Exports
- `GET /api/exports/journeys` - Export journeys to CSV
- `GET /api/exports/alerts` - Export alerts to CSV
- `GET /api/exports/vehicles` - Export vehicles to CSV

## Security Features

- **Password Hashing**: Bcrypt with automatic salt generation
- **Data Encryption**: AES-256 for sensitive data (messages)
- **JWT Authentication**: Access tokens (30 min) and refresh tokens (7 days)
- **Multi-tenant Isolation**: All queries filtered by organization_id
- **Role-based Access**: Endpoints protected by role requirements
- **CORS Protection**: Configurable allowed origins

## Development

### Running Tests
```bash
# Backend
cd backend
pytest

# Frontend
cd frontend
npm test
```


# Rollback migration
alembic downgrade -1
```

## License

Proprietary - All rights reserved
