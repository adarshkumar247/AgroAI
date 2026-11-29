"""Scan model backed by Firebase Firestore."""

from datetime import datetime
from typing import Optional, List, Dict, Any

from google.cloud.firestore_v1 import Query as FirestoreQuery

from backend.app.database.firestore_db import scans_collection


def _scans_col():
    return scans_collection()


class Scan:
    @classmethod
    def _col(cls):
        return _scans_col()

    def __init__(self, id: Optional[str] = None, **data):
        self.id = id
        self.user_id = data.get("user_id")
        self.image_path = data.get("image_path", "")
        self.crop_name = data.get("crop_name", "")
        self.possible_issue = data.get("possible_issue", "")
        self.confidence = data.get("confidence", 0.0)
        self.severity = data.get("severity", "Moderate")
        self.stage = data.get("stage", "Stage 2 — Mild Spread")
        self.pathogen = data.get("pathogen")
        self.spread_risk = data.get("spread_risk", "Moderate")
        self.canopy_loss = data.get("canopy_loss", "< 5%")
        self.immediate_action = data.get("immediate_action")
        self.created_at = data.get("created_at", datetime.utcnow())

    @classmethod
    def query(cls, db=None):
        return _ScanQuery(cls._col())

    @classmethod
    def get_by_id(cls, db, scan_id: str) -> Optional["Scan"]:
        doc = cls._col().document(scan_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict()
        data["id"] = doc.id
        return cls(**data)

    def save(self, db) -> "Scan":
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
            "user_id": self.user_id,
            "image_path": self.image_path,
            "crop_name": self.crop_name,
            "possible_issue": self.possible_issue,
            "confidence": self.confidence,
            "severity": self.severity,
            "stage": self.stage,
            "pathogen": self.pathogen,
            "spread_risk": self.spread_risk,
            "canopy_loss": self.canopy_loss,
            "immediate_action": self.immediate_action,
            "created_at": self.created_at.isoformat() if hasattr(self.created_at, "isoformat") else self.created_at,
        }


class _ScanQuery:
    def __init__(self, collection):
        self._collection = collection
        self._filters = []
        self._order_by = None
        self._order_desc = False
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

    def order_by(self, field, desc: bool = False):
        self._order_by = field
        self._order_desc = desc
        return self

    def limit(self, n: int):
        self._limit_count = n
        return self

    def all(self) -> List[Scan]:
        query = self._collection
        for col, val in self._filters:
            if val is None:
                continue
            query = query.where(col, "==", val)
        if self._order_by:
            direction = FirestoreQuery.DESCENDING if self._order_desc else FirestoreQuery.ASCENDING
            query = query.order_by(self._order_by, direction=direction)
        if self._limit_count:
            query = query.limit(self._limit_count)
        docs = list(query.stream())
        return [Scan(id=d.id, **d.to_dict()) for d in docs]

    def first(self) -> Optional[Scan]:
        results = self.limit(1).all()
        return results[0] if results else None

    def count(self) -> int:
        return len(self.all())
