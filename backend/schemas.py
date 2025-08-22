# backend/schemas.py
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

# --- Event Schemas ---
class EventBase(BaseModel):
    description: str
    start_time: str
    end_time: Optional[str] = None

class EventCreate(EventBase):
    pass

class Event(EventBase):
    id: int
    document_id: int  # Added this field for linking
    
    class Config:
        from_attributes = True

# --- Document Schemas ---
class DocumentBase(BaseModel):
    filename: str

class DocumentCreate(DocumentBase):
    pass

class Document(DocumentBase):
    id: int
    upload_time: datetime
    owner_id: int
    events: List[Event] = []  # A list of events will be included here

    class Config:
        from_attributes = True

# --- User Schemas ---
class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    
    class Config:
        from_attributes = True

# --- Token Schema ---
class Token(BaseModel):
    access_token: str
    token_type: str
    # backend/schemas.py
# ... (all existing classes) ...
from typing import List

# --- NEW: Schema for updating a list of events ---
class EventUpdate(BaseModel):
    id: int
    description: str
    start_time: str
    end_time: Optional[str] = None