
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.auth import router as auth_router
from app.search import router as search_router
from app.read import router as read_router
from app.write import router as write_router
from app.review import router as review_router

app = FastAPI(title="DeepScope AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def handle_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logging.exception("Request failed")
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong. Please try again."},
        )

@app.get("/api/hello")
def hello():
    return {"message": "Hello from backend!"}

app.include_router(auth_router)
app.include_router(search_router)
app.include_router(read_router)
app.include_router(write_router)
app.include_router(review_router)


@app.get("/api/health")
def health():
    return {"ok": True}
