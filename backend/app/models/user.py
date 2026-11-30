"""User model backed by Firebase Firestore.

Provides classmethods that mimic the old SQLAlchemy query interface so the
auth service and endpoints need minimal changes.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any

from backend.app.database.firestore_db import users_collection, user_sessions_collection


def _users_col():
    return users_collection()


def _user_sessions_col():
    return user_sessions_collection()


class User:
    @classmethod
    def _col(cls):
        return _users_col()

    def __init__(self, id: Optional[str] = None, **data):
        self.id = id
        self.full_name = data.get("full_name", "")
        self.email = data.get("email", "")
        self.password_hash = data.get("password_hash", "")
        self.location = data.get("location", "Lucknow Farm, Uttar Pradesh")
        self.preferred_language = data.get("preferred_language", "English (EN)")
        self.profile_photo_url = data.get("profile_photo_url")
        self.farm_name = data.get("farm_name")
        self.main_crop = data.get("main_crop")
        self.farm_size = data.get("farm_size")
        self.created_at = data.get("created_at", datetime.utcnow())

    @classmethod
    def query(cls, db=None):
        """Return a query builder for users."""
        return _UserQuery(cls._col())

    @classmethod
    def get_by_id(cls, db, user_id: str) -> Optional["User"]:
        doc = cls._col().document(user_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        return cls(**data)

    @classmethod
    def get_by_email(cls, db, email: str) -> Optional["User"]:
        docs = list(cls._col().where("email", "==", email.lower()).limit(1).stream())
        if not docs:
            return None
        data = docs[0].to_dict()
        data["id"] = docs[0].id
        return cls(**data)

    def save(self, db) -> "User":
        data = self.to_dict()
        data.pop("id", None)
        if self.id:
            self._col().document(self.id).set(data, merge=True)
        else:
            doc_ref = self._col().document()
            self.id = doc_ref.id
            doc_ref.set(data)
        return self

    def delete(self, db) -> None:
        if self.id:
            cls._col().document(self.id).delete()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "password_hash": self.password_hash,
            "location": self.location,
            "preferred_language": self.preferred_language,
            "profile_photo_url": self.profile_photo_url,
            "farm_name": self.farm_name,
            "main_crop": self.main_crop,
            "farm_size": self.farm_size,
            "created_at": self.created_at.isoformat() if hasattr(self.created_at, "isoformat") else self.created_at,
        }


class _UserQuery:
    def __init__(self, collection):
        self._collection = collection
        self._filters = []
        self._limit_count = None

    def filter(self, *criterion):
        # Accept either SQLAlchemy-style criterion objects or (column_name, value) tuples
        for c in criterion:
            if isinstance(c, tuple) and len(c) == 2:
                col, val = c
                self._filters.append((col, val))
            elif hasattr(c, "left") and hasattr(c, "right"):
                col = c.left.name  # type: ignore[attr-defined]
                val = c.right.value if hasattr(c.right, "value") else c.right  # type: ignore[attr-defined]
                self._filters.append((col, val))
        return self

    def first(self) -> Optional[User]:
        query = self._collection
        for col, val in self._filters:
            query = query.where(col, "==", val)
        if self._limit_count:
            query = query.limit(self._limit_count)
        docs = list(query.stream())
        if not docs:
            return None
        data = docs[0].to_dict()
        data["id"] = docs[0].id
        return User(**data)

    def limit(self, n: int):
        self._limit_count = n
        return self


class UserSession:
    @classmethod
    def _col(cls):
        return _user_sessions_col()

    def __init__(self, id: Optional[str] = None, **data):
        self.id = id
        self.user_id = data.get("user_id", "")
        self.token = data.get("token", "")
        self.created_at = data.get("created_at", datetime.utcnow())
        self.expires_at = data.get("expires_at")

    @classmethod
    def get_by_token(cls, db, token: str) -> Optional["UserSession"]:
        docs = list(cls._col().where("token", "==", token).limit(1).stream())
        if not docs:
            return None
        data = docs[0].to_dict()
        data["id"] = docs[0].id
        return cls(**data)

    def save(self, db) -> "UserSession":
        data = {
            "user_id": self.user_id,
            "token": self.token,
            "created_at": self.created_at,
            "expires_at": self.expires_at,
        }
        if self.id:
            self._col().document(self.id).set(data, merge=True)
        else:
            doc_ref = self._col().document()
            self.id = doc_ref.id
            doc_ref.set(data)
        return self

    def delete(self, db) -> None:
        if self.id:
            cls._col().document(self.id).delete()
