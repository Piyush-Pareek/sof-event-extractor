# backend/google_calendar.py
import os
import pickle
import datetime
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Define the scope of the API access
SCOPES = ['https://www.googleapis.com/auth/calendar']
TOKEN_FILE = 'token.pickle'

# --- Get the Google service, or return the authentication URL ---
def get_google_service_or_auth_url():
    creds = None

    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Create a new flow to get new credentials
            flow = InstalledAppFlow.from_client_secrets_file('client_secret.json', scopes=SCOPES)
            flow.redirect_uri = 'http://localhost:8000/google-auth/callback'
            
            authorization_url, state = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true'
            )
            return authorization_url, state # Return URL and state for browser-based flow
    
    service = build('calendar', 'v3', credentials=creds)
    return service, None # Return service and None if already authorized
    
# --- Handle the redirect from Google ---
def handle_google_auth_callback(code: str, state: str):
    flow = Flow.from_client_secrets_file('client_secret.json', scopes=SCOPES, state=state)
    flow.redirect_uri = 'http://localhost:8000/google-auth/callback'
    flow.fetch_token(code=code)
    
    with open(TOKEN_FILE, 'wb') as token:
        pickle.dump(flow.credentials, token)

    return {"message": "Google authentication successful!"}

# --- This function remains the same ---
def create_calendar_event(service, summary, start_time, end_time, description):
    event = {
        'summary': summary,
        'description': description,
        'start': {'dateTime': start_time, 'timeZone': 'Asia/Kolkata'},
        'end': {'dateTime': end_time, 'timeZone': 'Asia/Kolkata'},
    }
    
    event = service.events().insert(calendarId='primary', body=event).execute()
    return event

# --- THIS IS THE MISSING FUNCTION YOU NEED ---
def get_google_token():
    """
    A helper function to be run from the command line to get and save the Google token.
    This will open a browser window for authentication.
    """
    flow = InstalledAppFlow.from_client_secrets_file('client_secret.json', SCOPES)
    creds = flow.run_local_server(port=8080) # port=0 makes it use a random available port
    with open(TOKEN_FILE, 'wb') as token:
        pickle.dump(creds, token)
    print("Google token saved successfully!")