from fastapi import FastAPI, Response, Cookie
from pydantic import BaseModel
import uuid
 
app = FastAPI()
 
USERS = {"user123": "password123"}
sessions = {}

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginData, response: Response):
    if USERS.get(data.username) != data.password:
        response.status_code = 401
        return {"message": "Invalid credentails"}
    
    token = str(uuid.uuid4())
    sessions[token] = data.username
    response.set_cookie(key="session_token", value=token, httponly=True)
    return {"message": "Logged in"}

@app.get("/user")
def get_user(response: Response, session_token: str = Cookie(default=None)):
    if not session_token or session_token not in sessions:
        response.status_code = 401
        return {"message": "Unauthorized"}
    
    username = sessions[session_token]
    return {"username": username, "email": f"{username}@example.com"}