from fastapi import FastAPI, HTTPException
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter
from pydantic import BaseModel
import jwt
import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()
Instrumentator().instrument(app).expose(app)

SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"

tokens_issued = Counter("auth_tokens_issued_total", "Total tokens issued")
auth_failures = Counter("auth_failures_total", "Total auth failures")

class LoginRequest(BaseModel):
    username: str
    password: str

@app.get("/")
def root():
    return {"status": "Auth Service is running"}

@app.post("/auth/token")
def login(request: LoginRequest):
    # Simulate auth — accept any username with password "password"
    if request.password != "password":
        auth_failures.inc()
        raise HTTPException(status_code=401, detail="Invalid credentials")

    payload = {
        "sub": request.username,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    tokens_issued.inc()
    logger.info(f"Token issued for {request.username}")
    return {"access_token": token, "token_type": "bearer"}

@app.get("/auth/verify")
def verify(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return {"valid": True, "username": payload.get("sub")}
    except jwt.ExpiredSignatureError:
        auth_failures.inc()
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        auth_failures.inc()
        raise HTTPException(status_code=401, detail="Invalid token")