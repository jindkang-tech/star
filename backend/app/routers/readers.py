"""CRUD endpoints for `Reader` resources."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from .. import models, schemas

router = APIRouter()


def get_db():
    """Dependency that yields and disposes a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=schemas.Reader)
def create_reader(reader: schemas.ReaderCreate, db: Session = Depends(get_db)):
    db_reader = models.Reader(name=reader.name)
    db.add(db_reader)
    db.commit()
    db.refresh(db_reader)
    return db_reader

@router.get("/", response_model=List[schemas.Reader])
def list_readers(db: Session = Depends(get_db)):
    return db.query(models.Reader).all()

@router.get("/{reader_id}", response_model=schemas.Reader)
def get_reader(reader_id: int, db: Session = Depends(get_db)):
    reader = db.query(models.Reader).get(reader_id)
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    return reader

@router.put("/{reader_id}", response_model=schemas.Reader)
def update_reader(reader_id: int, payload: schemas.ReaderCreate, db: Session = Depends(get_db)):
    reader = db.query(models.Reader).get(reader_id)
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    reader.name = payload.name
    db.commit()
    db.refresh(reader)
    return reader

@router.delete("/{reader_id}")
def delete_reader(reader_id: int, db: Session = Depends(get_db)):
    reader = db.query(models.Reader).get(reader_id)
    if not reader:
        raise HTTPException(status_code=404, detail="Reader not found")
    db.delete(reader)
    db.commit()
    return {"ok": True}
