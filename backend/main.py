# backend/main.py
from fastapi import FastAPI, File, UploadFile, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from celery.result import AsyncResult
from jose import JWTError, jwt
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
from datetime import timedelta
import shutil
import logging
from starlette.responses import RedirectResponse # New import for redirects

# Our Project's Modules (Fixed Imports)
import models
import schemas
import crud
import security
import google_calendar
from database import SessionLocal, engine
from celery_worker import process_file_task, celery as celery_app

models.Base.metadata.create_all(bind=engine)
logging.basicConfig(level=logging.INFO)
app = FastAPI()

origins = ["http://localhost:3000", "http://192.168.32.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(token: str = Depends(security.oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = crud.get_user_by_email(db, email=email)
    if user is None:
        raise credentials_exception
    return user

@app.get("/")
def read_root():
    return {"message": "Hello from the SoF Extractor API!"}

@app.post("/users/", response_model=schemas.User)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=security.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/documents/", response_model=List[schemas.Document])
def read_user_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    documents = crud.get_documents_by_user(db, user_id=current_user.id, skip=skip, limit=limit)
    return documents

@app.get("/documents/{document_id}", response_model=schemas.Document)
def read_single_document(document_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    document = crud.get_document_by_id(db, document_id)
    if not document or document.owner_id != current_user.id:
        raise HTTPException(status_code=404, detail="Document not found or access denied")
    return document

@app.put("/events/{event_id}", response_model=schemas.Event)
def update_event(event_id: int, event_update: schemas.EventUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    document = crud.get_document_by_id(db, event.document_id)
    if not document or document.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    event.description = event_update.description
    event.start_time = event_update.start_time
    event.end_time = event_update.end_time
    db.commit()
    db.refresh(event)
    return event

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    new_document = crud.create_document(db=db, filename=file.filename, owner_id=current_user.id)
    file_path = f"./{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    logging.info(f"Successfully received and saved file: {file.filename}")
    task = process_file_task.delay(file.filename, new_document.id)
    return {"task_id": task.id}

@app.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    if task_result.ready():
        if task_result.successful():
            return {"status": "SUCCESS", "result": task_result.get()}
        else:
            return {"status": "FAILURE", "error": str(task_result.info)}
    else:
        return {"status": "PENDING"}

@app.get("/events/")
def read_user_events(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    events = crud.get_events_by_user(db, user_id=current_user.id)
    return events

@app.get("/google-auth")
def google_auth_init(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    auth_url, state = google_calendar.get_google_service_or_auth_url()
    if auth_url:
        return {"authorization_url": auth_url, "state": state}
    else:
        return {"message": "Already authorized"}

@app.get("/google-auth/callback")
def google_auth_callback(code: str, state: str):
    google_calendar.handle_google_auth_callback(code, state)
    return RedirectResponse(url='/')

@app.post("/calendar/events/")
def add_event_to_calendar(event: schemas.EventUpdate, current_user: models.User = Depends(get_current_user)):
    try:
        service, auth_url = google_calendar.get_google_service_or_auth_url()
        if auth_url:
            raise HTTPException(status_code=400, detail="Google Calendar not authorized. Please authorize first.")
        
        google_calendar.create_calendar_event(
            service,
            event.description,
            event.start_time,
            event.end_time,
            f"Event extracted from SoF for user {current_user.email}"
        )
        return {"message": "Event added to calendar successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))