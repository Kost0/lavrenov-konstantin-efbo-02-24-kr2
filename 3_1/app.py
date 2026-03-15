from fastapi import FastAPI
from pydantic import BaseModel, EmailStr
from typing import Optional

app = FastAPI()

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: Optional[int] = None
    is_subscribed: Optional[bool] = None

    def model_post_init(self, __context):
        if self.age is not None and self.age <= 0:
            raise ValueError("age must be positive")
        
@app.post("/create_user")
def create_user(user: UserCreate):
    return user