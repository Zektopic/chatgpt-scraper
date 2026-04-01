import json
import os
from fastapi import FastAPI, HTTPException, BackgroundTasks

app = FastAPI()

# Define the path for the session persistence file
SESSION_FILE = os.getenv("SESSION_FILE_PATH", "/app/session_data.json")

# Global session store
session_store = {}

def load_session_store():
    global session_store
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, "r") as f:
                session_store = json.load(f)
            print(f"Loaded session store from {SESSION_FILE}")
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {SESSION_FILE}. Starting with empty session store.")
            session_store = {}
    else:
        print(f"No session file found at {SESSION_FILE}. Starting with empty session store.")

def save_session_store():
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
        with open(SESSION_FILE, "w") as f:
            json.dump(session_store, f)
        print(f"Saved session store to {SESSION_FILE}")
    except IOError as e:
        print(f"Error saving session store to {SESSION_FILE}: {e}")

# Load session store on application startup
load_session_store()

@app.post("/signin")
async def signin(background_tasks: BackgroundTasks):
    # Simulate a sign-in process and store user session info
    session_store['user_session'] = 'fake_session_token' # Replace with real sign-in automation

    # ⚡ Bolt: Offload blocking file I/O to background tasks to keep the event loop fast
    background_tasks.add_task(save_session_store)

    return {"status": "success", "message": "User signed in successfully."}

@app.post("/chat")
async def chat(query: str):
    # ⚡ Bolt: Use `async def` for non-blocking operations to avoid threadpool overhead
    # Check if user is signed in
    if 'user_session' not in session_store:
        raise HTTPException(status_code=401, detail="User not signed in.")

    # Simulates sending a query to ChatGPT using the stored session
    response = f"Response for query '{query}'"  # Replace with actual automated backend interaction
    return {"query": query, "response": response}
