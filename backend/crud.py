# backend/crud.py
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
import models
import schemas
import security

# --- User CRUD Functions ---
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = security.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Document CRUD Function ---
def create_document(db: Session, filename: str, owner_id: int):
    db_document = models.Document(filename=filename, owner_id=owner_id)
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

# --- Dashboard CRUD Function ---
def get_documents_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return (
        db.query(models.Document)
        .options(joinedload(models.Document.events))
        .filter(models.Document.owner_id == user_id)
        .offset(skip)
        .limit(limit)
        .all()
    )

# --- Get a single document by ID ---
def get_document_by_id(db: Session, document_id: int):
    return (
        db.query(models.Document)
        .options(joinedload(models.Document.events))
        .filter(models.Document.id == document_id)
        .first()
    )

# --- Calendar CRUD Function ---
def get_events_by_user(db: Session, user_id: int):
    return (
        db.query(models.Event)
        .join(models.Document)
        .filter(models.Document.owner_id == user_id)
        .all()
    )