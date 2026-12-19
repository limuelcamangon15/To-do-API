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

    def create(self, title: str) -> dict:
        row = self.session.execute(
            text(
                "INSERT INTO tasks (title, done) VALUES (:title, :done) "
                 "RETURNING id, title, done"
            ),
            {"title": title, "done": False}
        ).mappings().one()

        self.session.commit()

        return self._serialize(row)

    def update(self, id: int, title: str, done: bool) -> Optional[dict]:
        row = self.session.execute(
            text("UPDATE tasks "
                 "SET title = :title, done = :done "
                 "WHERE id = :id "
                 "RETURNING id, title, done"),
            {"title": title, "done": done, "id": id}
        ).mappings().first()

        self.session.commit()

        return self._serialize(row) if row else None

    def delete(self, id: int) -> Optional[dict]:
        result = self.session.execute(
            text("DELETE FROM tasks WHERE id = :id"),
            {"id": id}
        )

        self.session.commit()

        return result.rowcount > 0