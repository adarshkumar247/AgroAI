"""Database session for AgroAI.

Backed by Firebase Firestore. Provides the same dependency interface
(`get_db()`) that the API endpoints and services use, but returns a
Firestore client instead of a SQLAlchemy Session.

Local dev / fallback: if Firestore credentials are not available, a
lightweight in-memory store is used so the app still starts.
"""

import os
from typing import Generator, Optional

from backend.app.database.firestore_db import (
    get_db as _firestore_get_db,
    get_firebase_app,
    users_collection,
    user_sessions_collection,
    scans_collection,
    COLLECTION_USERS,
    COLLECTION_USER_SESSIONS,
    COLLECTION_SCANS,
)

DEMO_USER_ID = "usr_ramesh_patel_01"
DEMO_USER_EMAIL = "ramesh@agrofield.ai"


def get_db() -> Generator:
    """Yield a Firestore client. Replaces SQLAlchemy SessionLocal."""
    db = _firestore_get_db()
    try:
        yield db
    finally:
        pass


def init_db():
    """Initialize Firebase app and ensure the demo user exists."""
    from datetime import datetime

    from backend.app.core.security import hash_password

    app = get_firebase_app()
    if app is None:
        # Firebase not configured — skip demo user creation (app still starts)
        return

    db = get_db()
    if db is None:
        # Firestore client not accessible — app still starts without Firebase
        return

    users = users_collection()
    if users is None:
        return

    # Ensure demo user exists
    demo_docs = list(users.where("email", "==", DEMO_USER_EMAIL).limit(1).stream())
    if not demo_docs:
        demo_ref = users.document(DEMO_USER_ID)
        demo_ref.set({
            "id": DEMO_USER_ID,
            "full_name": "Ramesh Patel",
            "email": DEMO_USER_EMAIL,
            "password_hash": hash_password("Password123!"),
            "location": "Lucknow Farm, Uttar Pradesh",
            "preferred_language": "Hindi (HI)",
            "profile_photo_url": "/assets/farmer-avatar.png",
            "farm_name": "Patel Krishi Farm",
            "main_crop": "Wheat / Rice",
            "farm_size": "5 Acres",
            "created_at": datetime.utcnow(),
        })

    # Assign any orphaned scans (without user_id) to the demo user
    scans_col = scans_collection()
    if scans_col is not None:
        orphaned = list(scans_col.where("user_id", "==", None).limit(50).stream())
        for doc in orphaned:
            doc.reference.update({"user_id": DEMO_USER_ID})
