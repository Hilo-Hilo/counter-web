from fastapi import FastAPI, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import Set
import json

from database import get_db, SessionLocal
from models import User, Counter
from schemas import UserRegister, UserLogin, TokenResponse, UserResponse, CounterResponse
from auth import hash_password, verify_password, create_access_token, get_user_id_from_token

app = FastAPI(title="Real-Time Counter API")

# CORS middleware to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(message)
            except Exception:
                # Remove dead connections
                self.active_connections.discard(connection)


manager = ConnectionManager()


# Dependency to get current user from Bearer token
async def get_current_user(
    authorization: str = Depends(lambda: None),
    db: Session = Depends(get_db)
) -> User:
    from fastapi import Header
    
    # This will be replaced by proper dependency injection
    pass


def get_bearer_token(authorization: str = None):
    """Extract Bearer token from Authorization header"""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header required",
        )
    
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
        )
    
    return parts[1]


# Auth endpoints
@app.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    
    # Create new user
    hashed_pwd = hash_password(user_data.password)
    new_user = User(
        email=user_data.email,
        password_hash=hashed_pwd,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create JWT token
    token = create_access_token({"user_id": str(new_user.id)})
    
    return TokenResponse(
        token=token,
        user=UserResponse(id=str(new_user.id), email=new_user.email)
    )


@app.post("/auth/login", response_model=TokenResponse)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    # Find user by email
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not user.password_hash:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Verify password
    if not verify_password(user_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Create JWT token
    token = create_access_token({"user_id": str(user.id)})
    
    return TokenResponse(
        token=token,
        user=UserResponse(id=str(user.id), email=user.email)
    )


@app.get("/auth/me", response_model=UserResponse)
async def get_me(authorization: str = Depends(lambda: None), db: Session = Depends(get_db)):
    from fastapi import Header
    authorization = Header(None, alias="Authorization")
    
    # This is a workaround - FastAPI will handle this properly
    # For now, we'll check the header manually in the route
    pass


# Better implementation with proper dependency
from fastapi import Header


async def verify_auth_token(authorization: str = Header(None)) -> str:
    """Verify authorization header and return user_id"""
    token = get_bearer_token(authorization)
    user_id = get_user_id_from_token(token)
    return user_id


@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(
    user_id: str = Depends(verify_auth_token),
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserResponse(id=str(user.id), email=user.email)


# Counter endpoints
@app.get("/counter", response_model=CounterResponse)
async def get_counter(
    user_id: str = Depends(verify_auth_token),
    db: Session = Depends(get_db)
):
    counter = db.query(Counter).filter(Counter.id == 1).first()
    if not counter:
        # Initialize counter if it doesn't exist
        counter = Counter(id=1, value=0)
        db.add(counter)
        db.commit()
        db.refresh(counter)
    
    return CounterResponse(value=counter.value)


@app.post("/counter/increment", response_model=CounterResponse)
async def increment_counter(
    user_id: str = Depends(verify_auth_token),
    db: Session = Depends(get_db)
):
    counter = db.query(Counter).filter(Counter.id == 1).first()
    if not counter:
        counter = Counter(id=1, value=0)
        db.add(counter)
    
    counter.value += 1
    db.commit()
    db.refresh(counter)
    
    # Broadcast to all connected WebSocket clients
    await manager.broadcast({"type": "update", "value": counter.value})
    
    return CounterResponse(value=counter.value)


@app.post("/counter/clear", response_model=CounterResponse)
async def clear_counter(
    user_id: str = Depends(verify_auth_token),
    db: Session = Depends(get_db)
):
    counter = db.query(Counter).filter(Counter.id == 1).first()
    if not counter:
        counter = Counter(id=1, value=0)
        db.add(counter)
    
    counter.value = 0
    db.commit()
    db.refresh(counter)
    
    # Broadcast to all connected WebSocket clients
    await manager.broadcast({"type": "update", "value": counter.value})
    
    return CounterResponse(value=counter.value)


# WebSocket endpoint
@app.websocket("/ws/counter")
async def websocket_counter(websocket: WebSocket, token: str = Query(...)):
    # Create a new database session for this WebSocket connection
    db = SessionLocal()
    
    try:
        # Verify token
        try:
            user_id = get_user_id_from_token(token)
        except HTTPException:
            await websocket.close(code=1008)  # Policy violation
            return
        
        # Verify user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            await websocket.close(code=1008)
            return
        
        # Connect WebSocket
        await manager.connect(websocket)
        
        # Send initial counter value
        counter = db.query(Counter).filter(Counter.id == 1).first()
        if not counter:
            counter = Counter(id=1, value=0)
            db.add(counter)
            db.commit()
            db.refresh(counter)
        
        await websocket.send_json({"type": "init", "value": counter.value})
        
        # Keep connection alive and listen for messages (though we don't expect any)
        while True:
            data = await websocket.receive_text()
            # We don't process client messages in this simple implementation
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        db.close()


@app.get("/")
async def root():
    return {"message": "Real-Time Counter API", "status": "running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

