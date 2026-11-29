"""Firebase Firestore database client for AgroAI.

Replaces the SQLAlchemy engine/session with Firestore collections.
Setup:
  1. Create a Firebase project at https://console.firebase.com
  2. Project Settings > Service Accounts > Generate new private key
  3. Download serviceAccountKey.json and place it at backend/firebase/serviceAccountKey.json
  4. Set FIREBASE_SERVICE_ACCOUNT_PATH env var (default: backend/firebase/serviceAccountKey.json)
  5. Or set GOOGLE_APPLICATION_CREDENTIALS env var pointing to the JSON key.
"""

import os
import firebase_admin
from firebase_admin import credentials, firestore

_FIREBASE_APP = None
_db = None

COLLECTION_USERS = "users"
COLLECTION_USER_SESSIONS = "user_sessions"
COLLECTION_SCANS = "scans"


def get_firebase_app():
    global _FIREBASE_APP
    if _FIREBASE_APP is None:
        cred_path = os.getenv(
            "FIREBASE_SERVICE_ACCOUNT_PATH",
            os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "firebase", "serviceAccountKey.json"),
        )
        try:
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
            else:
                # Try loading from JSON string env var (Render / production)
                cred_json = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON")
                if cred_json:
                    import json
                    cred_info = json.loads(cred_json)
                    cred = credentials.Certificate(cred_info)
                else:
                    # Fall back to default application credentials (e.g. Render / GCP)
                    cred = credentials.ApplicationDefault()
            _FIREBASE_APP = firebase_admin.initialize_app(cred)
        except Exception:
            # Firebase credentials not available — app will run without Firestore
            _FIREBASE_APP = None
    return _FIREBASE_APP


def get_db():
    """Return a Firestore client. Returns None if Firebase is not configured."""
    global _db
    if _db is None:
        app = get_firebase_app()
        if app is None:
            return None
        try:
            _db = firestore.client()
        except Exception:
            # Firebase not accessible — run without Firestore
            _db = None
            return None
    return _db


def close_db():
    """Firestore client does not need closing, kept for API compatibility."""
    pass


# Collection references (lazy, initialized on first use)
def users_collection():
    db = get_db()
    if db is None:
        return None
    return db.collection(COLLECTION_USERS)


def user_sessions_collection():
    db = get_db()
    if db is None:
        return None
    return db.collection(COLLECTION_USER_SESSIONS)


def scans_collection():
    db = get_db()
    if db is None:
        return None
    return db.collection(COLLECTION_SCANS)
