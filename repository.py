from typing import Optional
from sqlalchemy import text
from sqlmodel import Session

class TaskRepository:
    def __init__(self, session: Session):
        self.session = session

    @staticmethod
    def _serialize(row) -> dict:
        # So that the data is now formatted for python dict
        return {
            "id": row["id"],
            "title": row["title"],
            "done": bool(row["done"])
        }

    def get_all(self) -> list[dict]:
        rows = self.session.execute(
            text("SELECT * FROM tasks")
        ).mappings().all()

        return [self._serialize(row) for row in rows]

    def get_by_id(self, id: int) -> Optional[dict]:
        row = self.session.execute(
            text("SELECT * FROM tasks WHERE id = :id"),
            {"id": id}
        ).mappings().first()

        if row:
            return self._serialize(row)
        else:
            return None

        # return self._serialize(row) if row else None

