from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine, SessionLocal
from . import models
from .routers import authors, books, readers, stats
from .seed import seed_database

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="STAR Library API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()

app.include_router(authors.router, prefix="/authors", tags=["authors"])      
app.include_router(books.router, prefix="/books", tags=["books"])            
app.include_router(readers.router, prefix="/readers", tags=["readers"])      
app.include_router(stats.router, prefix="/stats", tags=["stats"])            

@app.get("/")
def root():
    return {"message": "STAR Library API running"}
