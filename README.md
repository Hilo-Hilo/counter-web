# Real-Time Counter Application

A full-stack real-time counter application built with Next.js (frontend) and FastAPI (backend). Features JWT authentication, WebSocket live updates, and PostgreSQL database.

## Features

- **Authentication**: Email/password registration and login with JWT tokens
- **Real-time Updates**: WebSocket connections for instant counter synchronization across all devices
- **Global Counter**: Single shared counter that all authenticated users can increment or clear
- **Modern UI**: Clean, responsive interface built with Next.js and Tailwind CSS
- **Secure**: Password hashing with bcrypt, JWT-based auth, protected endpoints

## Architecture

- **Frontend**: Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS
- **Backend**: Python FastAPI with SQLAlchemy ORM
- **Database**: PostgreSQL
- **Real-time**: WebSocket for live counter updates
- **Auth**: JWT tokens with 7-day expiration

## Prerequisites

- **Node.js** 18+ and npm
- **Python** 3.10+
- **PostgreSQL** 14+

## Project Structure

```
counter-web/
├── backend/              # FastAPI backend
│   ├── main.py          # FastAPI app with REST + WebSocket endpoints
│   ├── database.py      # SQLAlchemy database configuration
│   ├── models.py        # Database models (User, Counter)
│   ├── auth.py          # JWT and password utilities
│   ├── schemas.py       # Pydantic request/response models
│   ├── init_db.py       # Database initialization script
│   └── requirements.txt # Python dependencies
├── app/                 # Next.js app directory
│   ├── page.tsx         # Home page (counter UI)
│   ├── login/           # Login/register page
│   └── layout.tsx       # Root layout
├── lib/                 # Utility libraries
│   ├── auth.ts          # Token management
│   └── api.ts           # API client functions
└── package.json         # Node.js dependencies
```

## Database Schema

### users table
- `id` (UUID, Primary Key)
- `email` (text, unique, not null)
- `password_hash` (text, nullable)
- `google_sub` (text, nullable, unique) - for future Google OAuth
- `created_at` (timestamptz)
- `updated_at` (timestamptz)

### counter table
- `id` (int, Primary Key, always 1)
- `value` (bigint, not null, default 0)
- `updated_at` (timestamptz)

## Setup Instructions

### 1. Database Setup

First, create a PostgreSQL database:

```bash
# Using psql
createdb counter_db

# Or using PostgreSQL client
psql -U postgres
CREATE DATABASE counter_db;
\q
```

### 2. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate     # On Windows

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example)
cat > .env << EOF
DATABASE_URL=postgresql://your_user:your_password@localhost:5432/counter_db
JWT_SECRET=your-super-secret-key-change-this-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=7
EOF

# Initialize database (creates tables and seeds counter)
python init_db.py

# Start the backend server
uvicorn main:app --reload
```

The backend API will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
# From project root
# Install dependencies
npm install

# Create .env.local file
cat > .env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
EOF

# Start the development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

## API Endpoints

### Authentication

#### POST /auth/register
Register a new user.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "uuid",
    "email": "user@example.com"
  }
}
```

#### POST /auth/login
Login with existing credentials.

**Request:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": "uuid",
    "email": "user@example.com"
  }
}
```

#### GET /auth/me
Get current user information (requires authentication).

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com"
}
```

### Counter Operations

All counter endpoints require authentication via Bearer token.

#### GET /counter
Get the current counter value.

**Response:**
```json
{
  "value": 123
}
```

#### POST /counter/increment
Increment the counter by 1.

**Response:**
```json
{
  "value": 124
}
```

#### POST /counter/clear
Reset the counter to 0.

**Response:**
```json
{
  "value": 0
}
```

### WebSocket

#### WS /ws/counter?token=<JWT_TOKEN>
Connect to real-time counter updates.

**Connection:**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/counter?token=YOUR_JWT_TOKEN');
```

**Messages Received:**
```json
// On connection
{
  "type": "init",
  "value": 123
}

// On any update (increment/clear)
{
  "type": "update",
  "value": 124
}
```

## Usage

1. **Register**: Create a new account at `/login`
2. **Login**: Sign in with your credentials
3. **Counter**: View the global counter on the home page
4. **Increment**: Click "Increment" to add 1 to the counter
5. **Clear**: Click "Clear" to reset the counter to 0
6. **Real-time**: Open the app on multiple devices/browsers and see updates sync instantly!

## Development

### Backend Development

```bash
cd backend
source venv/bin/activate

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# View API docs
# Open http://localhost:8000/docs
```

### Frontend Development

```bash
# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

## Deployment

### Quick Deploy (15 minutes)

See **[DEPLOY_QUICK_START.md](DEPLOY_QUICK_START.md)** for step-by-step deployment guide.

**Recommended stack (all free tier):**
- **Database**: Neon.tech (PostgreSQL)
- **Backend**: Railway.app (FastAPI)
- **Frontend**: Vercel.com (Next.js)

### Detailed Deployment Guide

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for:
- Complete deployment instructions
- Alternative hosting options
- Environment variable setup
- Custom domain configuration
- Troubleshooting guide
- Security checklist

### Required Files for Deployment

Already included in the project:
- `backend/Procfile` - Railway/Heroku deployment config
- `backend/runtime.txt` - Python version specification
- `backend/.env.production.example` - Backend env template
- `.env.production.example` - Frontend env template

### Quick Commands

```bash
# Generate a secure JWT secret
openssl rand -hex 32

# Test production build locally
npm run build
npm start
```

**Note**: For production WebSocket with HTTPS frontend, backend must support WSS (WebSocket Secure). Railway and most platforms handle this automatically.

## Security Considerations

- **Passwords**: Hashed with bcrypt before storage
- **JWT Tokens**: Signed with HS256, 7-day expiration
- **CORS**: Configure `allow_origins` in `backend/main.py` for production
- **Environment Variables**: Never commit `.env` files
- **Database**: Use strong credentials and restrict access
- **HTTPS/WSS**: Use secure protocols in production

## Troubleshooting

### Backend won't start
- Verify PostgreSQL is running
- Check DATABASE_URL is correct in `.env`
- Ensure all dependencies are installed: `pip install -r requirements.txt`

### Frontend can't connect to backend
- Check backend is running on port 8000
- Verify `.env.local` has correct API_URL and WS_URL
- Check browser console for CORS errors

### WebSocket disconnects
- Check JWT token is valid (not expired)
- Ensure backend WebSocket endpoint is accessible
- Look for network/firewall issues

### Database errors
- Run `python backend/init_db.py` to initialize tables
- Check PostgreSQL logs for connection issues
- Verify user has proper database permissions

## Technologies Used

- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS
- **Backend**: FastAPI, SQLAlchemy, Uvicorn, Python-JOSE, Passlib
- **Database**: PostgreSQL
- **Real-time**: WebSocket (native)
- **Auth**: JWT (JSON Web Tokens)

## License

MIT

## Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

