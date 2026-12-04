import os
from fastapi import FastAPI
from .users import router
from fastapi.middleware.cors import CORSMiddleware
from .exception_handlers import register_exception_handlers
from dotenv import load_dotenv

load_dotenv("./.env")

app = FastAPI()
register_exception_handlers(app)

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in cors_origins if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router=router)

