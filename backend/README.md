# Backend - Real-Time Counter API

FastAPI backend with PostgreSQL, JWT authentication, and WebSocket support.

## Quick Start

1. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   Create a `.env` file:
   ```
   DATABASE_URL=postgresql://user:password@localhost:5432/counter_db
   JWT_SECRET=your-secret-key-here
   JWT_ALGORITHM=HS256
   JWT_EXPIRATION_DAYS=7
   ```

4. **Initialize database**
   ```bash
   python init_db.py
   ```

5. **Run the server**
   ```bash
   uvicorn main:app --reload
   ```

Server will start at `http://localhost:8000`

API documentation available at `http://localhost:8000/docs`

## File Structure

- `main.py` - FastAPI application with all endpoints
- `database.py` - SQLAlchemy configuration
- `models.py` - Database models (User, Counter)
- `auth.py` - JWT and password utilities
- `schemas.py` - Pydantic request/response models
- `init_db.py` - Database initialization script
- `requirements.txt` - Python dependencies

## Environment Variables

Required variables in `.env`:

- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET` - Secret key for JWT signing
- `JWT_ALGORITHM` - JWT algorithm (default: HS256)
- `JWT_EXPIRATION_DAYS` - Token expiration in days (default: 7)

## API Endpoints

See the main README.md in the project root for full API documentation.

Quick reference:
- `POST /auth/register` - Create new user
- `POST /auth/login` - User login
- `GET /auth/me` - Get current user (requires auth)
- `GET /counter` - Get counter value (requires auth)
- `POST /counter/increment` - Increment counter (requires auth)
- `POST /counter/clear` - Clear counter (requires auth)
- `WS /ws/counter?token=JWT` - WebSocket for real-time updates

