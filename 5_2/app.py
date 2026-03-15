from fastapi import FastAPI, Response, Cookie
from pydantic import BaseModel
from itsdangerous import URLSafeSerializer, BadSignature
import uuid

app = FastAPI()
SECRET_KEY = "my-secret-key"
s = URLSafeSerializer(SECRET_KEY)

USERS = {"user123": "password123"}

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginData, response: Response):
    if USERS.get(data.username) != data.password:
        response.status_code = 401
        return {"message": "Invalid credentials"}
    
    user_id = str(uuid.uuid4())
    token = s.dumps(user_id)
    response.set_cookie(key="session_token", value=token, httponly=True, max_age=3600)
    return {"message": "Logged in", "user_id": user_id}
 
@app.get("/profile")
def profile(response: Response, session_token: str = Cookie(default=None)):
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized"}\
        
    try:
        user_id = s.loads(session_token)
    except BadSignature:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    return {"user_id": user_id, "username": "user123", "email": "user123@example.com"}