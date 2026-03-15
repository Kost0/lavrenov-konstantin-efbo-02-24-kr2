from fastapi import FastAPI, Response, Cookie
from pydantic import BaseModel
from itsdangerous import URLSafeSerializer, BadSignature
import uuid
import time

app = FastAPI()
SECRET_KEY = "my-secret-key"
s = URLSafeSerializer(SECRET_KEY)

USERS = {"user123": "password123"}
SESSION_LIFETIME = 300 
RENEW_THRESHOLD = 180

class LoginData(BaseModel):
    username: str
    password: str

def make_token(user_id: str) -> str:
    timestamp = int(time.time())
    return s.dumps(f"{user_id}.{timestamp}")

def parse_token(token: str):
    raw = s.loads(token)
    user_id, ts = raw.rsplit(".", 1)
    return user_id, int(ts)

@app.post("/login")
def login(data: LoginData, response: Response):
    if USERS.get(data.username) != data.password:
        response.status_code = 401
        return {"message": "Invalid credentials"}
    
    user_id = str(uuid.uuid4())
    token = make_token(user_id)
    response.set_cookie(key="session_token", value=token, httponly=True, secure=False, max_age=SESSION_LIFETIME)
    
    return {"message": "Logged in"}

@app.get("/profile")
def profile(response: Response, session_token: str = Cookie(default=None)):
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    try:
        user_id, last_active = parse_token(session_token)
    except (BadSignature, ValueError):
        response.status_code = 401
        return {"message": "Invalid session"}

    now = int(time.time())
    elapsed = now - last_active

    if elapsed >= SESSION_LIFETIME:
        response.status_code = 401
        return {"message": "Session expired"}

    if elapsed >= RENEW_THRESHOLD:
        new_token = make_token(user_id)
        response.set_cookie(key="session_token", value=new_token, httponly=True, secure=False, max_age=SESSION_LIFETIME)

    return {"user_id": user_id, "username": "user123", "last_active": last_active}