import time
import logging
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
import models
from routers import resumes

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("app.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Resume Parser API")

# Rate Limiting (Simple In-Memory)
RATE_LIMIT_DICT = {}
RATE_LIMIT_DURATION = 60 # seconds
RATE_LIMIT_REQUESTS = 10 # requests per duration per IP

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    now = time.time()
    
    # Clean up old entries
    # (In production, use Redis. For now, simple cleanup is fine or just let it grow slightly)
    
    if client_ip not in RATE_LIMIT_DICT:
        RATE_LIMIT_DICT[client_ip] = []
    
    # Filter out requests older than duration
    RATE_LIMIT_DICT[client_ip] = [t for t in RATE_LIMIT_DICT[client_ip] if now - t < RATE_LIMIT_DURATION]
    
    if len(RATE_LIMIT_DICT[client_ip]) >= RATE_LIMIT_REQUESTS:
        logger.warning(f"Rate limit exceeded for {client_ip}")
        # Return 429 Too Many Requests
        # Standard middleware cannot easily return JSON response without importing response classes
        # Raising HTTPException here results in 500 error in some middleware contexts?
        # Actually it works in FastAPI middleware usually.
        # Let's try to return a JSONResponse
        from fastapi.responses import JSONResponse
        return JSONResponse(status_code=429, content={"detail": "Too many requests. Please try again later."})
        
    RATE_LIMIT_DICT[client_ip].append(now)
    
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.4f}s")
    return response

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Frontend URL
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"],
    allow_headers=["*"],
)

app.include_router(resumes.router, prefix="/api/resumes", tags=["resumes"])

@app.get("/")
def read_root():
    return {"message": "Resume Parser API is running"}
