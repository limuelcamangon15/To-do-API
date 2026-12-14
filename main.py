from fastapi import FastAPI, Depends, Response
from sqlmodel import Session
from starlette.responses import JSONResponse
from contextlib import asynccontextmanager
from database import create_db_and_seed, get_session
from repository import TaskRepository

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_seed()
    yield

app = FastAPI(lifespan=lifespan)

tasks = [
    {"id": 1, "title": "Learn Django", "done": False},
    {"id": 2, "title": "Get Hired", "done": False},
    {"id": 3, "title": "Feed Maku", "done": True}
]

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/")
async def root_meta_data():
    return {
        "name": "To-do API", "version": 1.0, "endpoints": [
            "/health",
            "/tasks",
        ]
    }

@app.get("/tasks")
async def get_tasks(session: Session = Depends(get_session)):
    repo = TaskRepository(session)
    return repo.get_all()


@app.get("/tasks/{id}")
async def get_task_by_id(id: int, session: Session = Depends(get_session)):
    repo = TaskRepository(session)
    task = repo.get_by_id(id)

    if not task:
        return JSONResponse(
            status_code=404,
            content={"error": "Task not found"}
        )

    return JSONResponse(
        status_code=200,
        content={"task": task}
    )

@app.post("/tasks")
async def create_task(title: str, session: Session = Depends(get_session)):
   if title.strip() == "":
       return JSONResponse(status_code=400, content={"error": "Title cannot be empty"})

   if len(title) < 2:
       return JSONResponse(status_code=400, content={"error": "Title must be at least 2 characters long"})

   repo = TaskRepository(session)
   task = repo.create(title)

   if not task:
       return JSONResponse(status_code=500, content={"error": "Failed to create task"})

   return JSONResponse(status_code=201, content={"new_task": task})


@app.put("/tasks/{id}")
async def update_task(id: int, title: str, done: bool = False, session: Session = Depends(get_session)):
    repo = TaskRepository(session)

    if title.strip() == "":
        return JSONResponse(status_code=400, content={"error": "Title cannot be empty"})

    if len(title) < 2:
        return JSONResponse(status_code=400, content={"error": "Title must be at least 2 characters long"})

    updated_task = repo.update(id, title, done)

    if not updated_task:
        return JSONResponse(status_code=404, content={"error": "The task you are trying to update does not exist"})

    return JSONResponse(
        status_code=200,
        content={
             "task": updated_task,
             "message": "Task updated successfully"
             }
    )

@app.delete("/tasks/{id}")
async def delete_task(id: int, session: Session = Depends(get_session)):
    repo = TaskRepository(session)

    deleted = repo.delete(id)

    if not deleted:
        return JSONResponse(status_code=404, content={"error": "Task not found"})

    return Response(status_code=204)