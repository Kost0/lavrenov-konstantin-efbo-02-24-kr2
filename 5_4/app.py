from fastapi import FastAPI, Request, HTTPException

app = FastAPI()

@app.get("/headers")
def get_headers(request: Request):
    user_agent = request.headers.get("user-agent")

    if not user_agent:
        raise HTTPException(status_code=400, detail="Missing User-Agent header")

    accept_language = request.headers.get("accept-language")

    if not accept_language:
        raise HTTPException(status_code=400, detail="Missing Accept_Language header")
    
    return {"User-Agent": user_agent, "Accept-Language": accept_language}