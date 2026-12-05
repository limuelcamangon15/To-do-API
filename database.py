from typing import Optional, Generator
from sqlalchemy import text
from sqlmodel import SQLModel, Field, Session, create_engine, select

sqlite_file_name = 'tasks.db'
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, connect_args={'check_same_thread': False})

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    done: bool = Field(default=False)

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session

def create_db_and_seed() -> None:
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        count = session.execute(text("SELECT COUNT(*) FROM tasks")).scalar_one()
        if count == 0:
            session.execute(
                text("INSERT INTO tasks (title, done) VALUES (:title, :done)"),
                [
                    {"title": "First task", "done": False},
                    {"title": "Second task", "done": True},
                    {"title": "Third task", "done": False},
                ]
            )
            session.commit()