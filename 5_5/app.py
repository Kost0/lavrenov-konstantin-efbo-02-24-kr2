from fastapi import FastAPI, Depends
from pydantic import BaseModel, field_validator
from typing import Annotated
from fastapi import Header, HTTPException
from datetime import datetime
import re

app = FastAPI()

class CommonHeaders(BaseModel):
    user_agent: str = Header(alias="user-agent")
    accept_language: str = Header(alias="accept-language")

    model_config = {"populate_by_name": True}

    @field_validator("accept_language")
    @classmethod
    def validate_accept_language(cls, v):
        pattern = r'^[a-zA-Z\-]+(,[a-zA-Z\-]+(;q=\d+(\.\d+)?)?)*$'
        if not re.match(pattern, v):
            raise ValueError("Invalid Accept-Language format")
        return v


def get_common_headers(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
):
    if not user_agent:
        raise HTTPException(status_code=400, detail="Missing User-Agent")
    if not accept_language:
        raise HTTPException(status_code=400, detail="Missing Accept-Language")
    
    if not re.match(r'^[a-zA-Z\-]+(,[a-zA-Z\-]+(;q=\d+(\.\d+)?)?)*$', accept_language):
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")
    
    return {"User-Agent": user_agent, "Accept-Language": accept_language}

@app.get("/headers")
def headers_route(headers: dict = Depends(get_common_headers)):
    return headers

@app.get("/info")
def info_route(response_obj: __import__("fastapi").Response, headers: dict = Depends(get_common_headers)):
    response_obj.headers["X-Server-Time"] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": headers
    }