Cool, let’s level this up with Next.js, a clear button, and real-time updates, but still keep everything stupidly simple.

⸻

0. Direct answers to your questions
	•	What type of API?
	•	Use a JSON REST API for normal actions (auth, fetch counter, increment, clear).
	•	Use a WebSocket API for real-time updates of the counter.
	•	What database?
	•	PostgreSQL is perfect here:
	•	Relational, easy to host anywhere.
	•	Great with Python (SQLAlchemy).
	•	Overkill but in a good way: you can grow later with the same stack.
	•	Can counters update live across devices?
	•	Yes. Each client:
	1.	Calls REST API to change the counter.
	2.	Keeps a WebSocket open to the backend.
	3.	Backend broadcasts new counter value over WebSocket to all connected clients.

⸻

1. Overall architecture
	•	Frontend
	•	Next.js (React), App Router.
	•	Hosted on Vercel.
	•	Talks to backend via:
	•	REST (fetch) for auth & actions.
	•	WebSocket for live counter updates.
	•	Backend
	•	Python + FastAPI.
	•	REST + WebSocket.
	•	Connected to PostgreSQL.
	•	Database
	•	Managed Postgres (Neon / Supabase / Railway, etc.).
	•	Minimal schema: users, counter.

⸻

2. Data model (PostgreSQL)

users table
	•	id (UUID, PK)
	•	email (text, unique, not null)
	•	password_hash (text, nullable – null if Google-only)
	•	google_sub (text, nullable, unique) – stores Google sub claim
	•	created_at (timestamptz, default now)
	•	updated_at (timestamptz, default now)

counter table
	•	id (int, PK, always 1)
	•	value (bigint, not null, default 0)
	•	updated_at (timestamptz, default now)

Seed: INSERT INTO counter (id, value) VALUES (1, 0);

(Sessions can be JWT-based, so we don’t strictly need a sessions table.)

⸻

3. API design (backend in Python, FastAPI)

Base URL (example): https://api.yourdomain.com

We’ll use:
	•	REST for auth + actions (JSON).
	•	JWT for auth (simpler than cookie for cross-origin).
	•	WebSocket for real-time counter updates.

3.1 Auth APIs (REST, JSON)

POST /auth/register
	•	Body

{
  "email": "user@example.com",
  "password": "plaintextPassword"
}


	•	Logic
	•	Check if email exists.
	•	Hash password with bcrypt.
	•	Insert user.
	•	Issue JWT (e.g. contains user_id, expires in 7 days).
	•	Response

{
  "token": "JWT_TOKEN_HERE",
  "user": {
    "id": "uuid",
    "email": "user@example.com"
  }
}



POST /auth/login
	•	Body

{
  "email": "user@example.com",
  "password": "plaintextPassword"
}


	•	Logic
	•	Verify user exists & password matches.
	•	Issue JWT.
	•	Response

{
  "token": "JWT_TOKEN_HERE",
  "user": {
    "id": "uuid",
    "email": "user@example.com"
  }
}



GET /auth/me
	•	Headers
	•	Authorization: Bearer <JWT_TOKEN_HERE>
	•	Logic
	•	Validate JWT.
	•	Response

{
  "id": "uuid",
  "email": "user@example.com"
}



Google OAuth (simple version)
You can do full OAuth redirect flow, but simplest for v1:
	•	On frontend, use Google’s JS client to get an ID token.
	•	Then send that to backend:

POST /auth/google
	•	Body

{
  "id_token": "GOOGLE_ID_TOKEN"
}


	•	Logic
	•	Verify id_token with Google (Authlib or Google’s Python lib).
	•	Get sub and email.
	•	Find or create user with google_sub = sub.
	•	Issue JWT.
	•	Response

{
  "token": "JWT_TOKEN_HERE",
  "user": {
    "id": "uuid",
    "email": "user@example.com"
  }
}



(You can also do redirect-based OAuth, but this “send ID token to backend” flow is simpler to reason about.)

⸻

3.2 Counter APIs (REST + WebSocket)

All REST calls require:
	•	Header: Authorization: Bearer <JWT_TOKEN_HERE>

GET /counter
	•	Response

{
  "value": 123
}



POST /counter/increment
	•	Body: none
	•	Logic
	•	In a DB transaction:

UPDATE counter
SET value = value + 1,
    updated_at = now()
WHERE id = 1
RETURNING value;


	•	After DB update, broadcast the new value to all WebSocket clients.

	•	Response

{
  "value": 124
}



POST /counter/clear
	•	Body: none
	•	Logic
	•	Reset counter:

UPDATE counter
SET value = 0,
    updated_at = now()
WHERE id = 1
RETURNING value;


	•	Broadcast new value via WebSocket.

	•	Response

{
  "value": 0
}



You can choose whether any user can clear, or only specific ones (add is_admin later). For now, simplest: any logged-in user may clear.

⸻

3.3 WebSocket API for live updates

GET /ws/counter
	•	Auth
	•	Client connects with a query param:
	•	wss://api.yourdomain.com/ws/counter?token=<JWT_TOKEN_HERE>
	•	Backend validates JWT on connect.
	•	On connect
	•	Optionally send the current counter value:

{
  "type": "init",
  "value": 123
}


	•	On any change (increment or clear)
	•	Backend sends:

{
  "type": "update",
  "value": 124
}


	•	Client behavior
	•	When it receives update, it sets local counter state to value.

Implementation detail: backend keeps a list/set of connected WebSocket clients and loops through them on each update, sending the new value.

⸻

4. Frontend: Next.js app (React)

4.1 Pages

Using Next.js App Router:
	•	app/login/page.tsx
	•	Tabs or buttons for:
	•	Email/password login.
	•	Email/password register.
	•	Google login (if you go with the ID-token flow).
	•	app/page.tsx
	•	Protected “Home” page.
	•	Shows:
	•	Current counter value.
	•	Buttons: Increment, Clear, Logout.

4.2 How the counter stays live

In app/page.tsx:
	1.	On mount:
	•	Check if you have a token (e.g. in localStorage). If not, redirect to /login.
	•	Fetch initial value:

const res = await fetch(`${API_URL}/counter`, {
  headers: { Authorization: `Bearer ${token}` },
});
const { value } = await res.json();
setCounter(value);


	2.	Open WebSocket:

const ws = new WebSocket(`${WS_URL}/ws/counter?token=${token}`);
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.type === "init" || msg.type === "update") {
    setCounter(msg.value);
  }
};


	3.	On Increment button click:

await fetch(`${API_URL}/counter/increment`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${token}`,
  },
});
// No need to manually update state; WebSocket will push the new value.


	4.	On Clear button click:

await fetch(`${API_URL}/counter/clear`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${token}`,
  },
});
// Again, WebSocket will push the new value.


	5.	On Logout:
	•	Just delete the JWT (e.g., from localStorage) and router.push("/login").

⸻

5. Minimal PRD (updated)

Product

A tiny Next.js + Python app where authenticated users see a single global counter, can increment it, and clear it. All changes are reflected live across all connected sessions (WebSocket).

Functional requirements
	1.	Auth
	•	Users can register with email + password.
	•	Users can log in with email + password.
	•	Users can log in with Google (optional v1, but planned).
	•	JWT-based auth used for all secure endpoints.
	2.	Counter
	•	Authenticated users see a single global counter.
	•	Users can increment the counter by pressing “Increment”.
	•	Users can reset the counter to 0 with a “Clear” button.
	•	Any change is broadcast in real time via WebSocket, so any device logged in will see updates instantly.
	3.	Real-time
	•	If a user logs in on two devices:
	•	Clicking “Increment” on device A updates the number immediately on device B via WebSocket.
	•	Clicking “Clear” on one device resets on all.

Non-functional
	•	Minimal code & complexity.
	•	PostgreSQL as the single database.
	•	FastAPI REST + WebSocket as the backend API.
	•	Next.js on Vercel for the frontend.
	•	Standard JWT security (HS256 with a secret, 7-day expiry is fine for this demo).

⸻

If you want, next step I can sketch:
	•	A concrete FastAPI main.py with the counter endpoints + WebSocket broadcast skeleton.
	•	The exact Next.js page.tsx code with WebSocket hookup and buttons.

⸻

## IMPLEMENTATION STATUS - COMPLETED ✓

The application has been fully implemented according to this specification:

### Backend (Python + FastAPI)
- ✓ Complete FastAPI application with REST + WebSocket endpoints
- ✓ PostgreSQL database models (users, counter)
- ✓ JWT authentication with bcrypt password hashing
- ✓ WebSocket connection manager for real-time updates
- ✓ Database initialization script
- ✓ All auth endpoints: register, login, /auth/me
- ✓ All counter endpoints: get, increment, clear
- ✓ Broadcasting to all connected WebSocket clients

### Frontend (Next.js + React)
- ✓ Next.js 14 with App Router
- ✓ TypeScript throughout
- ✓ Tailwind CSS for styling
- ✓ Login/register page with tab switching
- ✓ Protected counter page with authentication check
- ✓ WebSocket integration with auto-reconnect
- ✓ Real-time counter updates across all devices
- ✓ Token management (localStorage)
- ✓ Modern, responsive UI

### Documentation
- ✓ Comprehensive README with setup instructions
- ✓ API documentation
- ✓ Database schema documentation
- ✓ Deployment guidelines
- ✓ Troubleshooting guide

### File Structure
```
counter-web/
├── backend/
│   ├── main.py              ✓ FastAPI app with REST + WebSocket
│   ├── database.py          ✓ SQLAlchemy configuration
│   ├── models.py            ✓ User and Counter models
│   ├── auth.py              ✓ JWT + password utilities
│   ├── schemas.py           ✓ Pydantic models
│   ├── init_db.py          ✓ Database initialization
│   ├── requirements.txt     ✓ Python dependencies
│   └── README.md            ✓ Backend-specific docs
├── app/
│   ├── page.tsx             ✓ Counter UI with WebSocket
│   ├── login/page.tsx       ✓ Login/register page
│   ├── layout.tsx           ✓ Root layout
│   └── globals.css          ✓ Tailwind styles
├── lib/
│   ├── auth.ts              ✓ Token management
│   └── api.ts               ✓ API client with WebSocket
├── README.md                ✓ Complete documentation
├── package.json             ✓ Node dependencies
├── tsconfig.json            ✓ TypeScript config
└── tailwind.config.js       ✓ Tailwind config
```

The application is ready to run! Follow the setup instructions in README.md to get started.