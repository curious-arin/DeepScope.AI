import logging
import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.routes.auth import router as auth_router
from app.routes.search import router as search_router
from app.routes.read import router as read_router
from app.routes.write import router as write_router
from app.routes.review import router as review_router

app = FastAPI(title="DeepScope AI API")

frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")


app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url],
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


app.include_router(auth_router)
app.include_router(search_router)
app.include_router(read_router)
app.include_router(write_router)
app.include_router(review_router)


@app.get("/api/health")
def health():
    return {"ok": True}
