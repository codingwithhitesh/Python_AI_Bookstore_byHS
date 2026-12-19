from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.models import entities  # noqa: F401 - registers SQLAlchemy models
from app.routers import books, users, cart_orders, ai, rag


@asynccontextmanager
async def lifespan(app: FastAPI):
    # For this learning version, create tables automatically.
    # Use Alembic migrations for a deployed/production application.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Jaipur Book Store - Python Edition",
    description="Python/FastAPI migration reference for the Spring Boot bookstore.",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict this to your frontend domain before deployment.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/Jaipur-BookStore-online/ai")
app.include_router(books.router, prefix="/Jaipur-BookStore-online/ai")
app.include_router(cart_orders.router, prefix="/Jaipur-BookStore-online/ai")
app.include_router(ai.router, prefix="/Jaipur-BookStore-online/ai")
app.include_router(rag.router, prefix="/Jaipur-BookStore-online/ai")


@app.get("/")
def home():
    return {"message": "Jaipur Book Store Python API is running"}



# python -m uvicorn main:app --reload
# python -m streamlit run frontend/streamlit_app.py
