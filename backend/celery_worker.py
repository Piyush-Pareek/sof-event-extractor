# backend/celery_worker.py

from celery import Celery
import time
import spacy
import docx
import fitz

# Import the tools needed to interact with the database
from database import SessionLocal
from models import Event as EventModel

# --- LOAD THE AI MODEL ---
# This loads the best version of your trained model once when the worker starts.
print("Loading SoF NER Model...")
NER_MODEL = spacy.load("./sof_ner_model/model-best")
print("...Model loaded successfully.")
# -----------------------------

# --- CELERY APP CONFIGURATION ---
celery = Celery(
    'tasks',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

# --- HELPER FUNCTION ---
def extract_text_from_file(filepath: str) -> str:
    """Extracts text content from a .pdf or .docx file."""
    text = ""
    if filepath.endswith('.pdf'):
        with fitz.open(filepath) as doc:
            for page in doc:
                text += page.get_text()
    elif filepath.endswith('.docx'):
        doc = docx.Document(filepath)
        for para in doc.paragraphs:
            text += para.text + '\n'
    return text

# --- MAIN BACKGROUND TASK ---
@celery.task
def process_file_task(filename: str, document_id: int):
    """
    The main background task to process an uploaded file.
    """
    print(f"Celery worker received task for file: {filename} (Document ID: {document_id})")
    filepath = f"./{filename}"
    db = SessionLocal() # Create a new database session for this task

    try:
        # 1. Extract raw text from the document
        document_text = extract_text_from_file(filepath)

        # 2. Process the text with our custom AI model
        doc = NER_MODEL(document_text)

        # 3. Structure the entities found by the model into a clean list
        structured_events = []
        current_event_description = None
        current_start_time = ""
        current_end_time = ""

        for ent in doc.ents:
            if ent.label_ == "EVENT":
                if current_event_description:
                    structured_events.append({
                        "event": current_event_description,
                        "start_time": current_start_time.strip(),
                        "end_time": current_end_time.strip()
                    })
                current_event_description = ent.text
                current_start_time = ""
                current_end_time = ""
            elif ent.label_ == "START_TIME":
                current_start_time += f" {ent.text}"
            elif ent.label_ == "END_TIME":
                current_end_time += f" {ent.text}"
        
        if current_event_description:
            structured_events.append({
                "event": current_event_description,
                "start_time": current_start_time.strip(),
                "end_time": current_end_time.strip()
            })

        print(f"AI Model found {len(structured_events)} structured events.")

        # 4. Save the structured events to the database
        for event_data in structured_events:
            db_event = EventModel(
                description=event_data["event"],
                start_time=event_data["start_time"],
                end_time=event_data["end_time"],
                document_id=document_id
            )
            db.add(db_event)
        
        db.commit()
        print(f"Successfully saved {len(structured_events)} events to the database.")

        # 5. Return the results for the frontend to display
        return {"filename": filename, "events": structured_events}
    finally:
        # 6. Always close the database session to prevent leaks
        db.close()
