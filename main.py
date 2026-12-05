from fastapi import FastAPI, Depends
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
async def create_task(title: str):
    if not title.strip():
        return JSONResponse(
            status_code=400,
            content={
                "error": "Title cannot be empty"
            }
        )

    if len(tasks) == 0:
        task_id = 1
    else:
        task_id = tasks[-1]["id"] + 1

    new_task = {"id": task_id, "title": title, "done": False}
    tasks.append(new_task)

    return JSONResponse(
        status_code=201,
        content={
            "new_task": new_task
        }
    )

@app.put("/tasks/{id}")
async def update_task(id: int, title: str, done: bool):
    if not title.strip():
        return JSONResponse(status_code=400, content={"error": "Title cannot be empty"})

    for task in tasks:
        if task["id"] == id:
            task["title"] = title
            task["done"] = done

            return JSONResponse(status_code=200, content={"updated_task": task})

    return JSONResponse(status_code=404, content={"error": "Task not found"})

@app.delete("/tasks/{id}")
async def delete_task(id: int):
    for task in tasks:
        if task["id"] == id:
            tasks.remove(task)

            return JSONResponse(status_code=204, content={})

    return JSONResponse(status_code=404, content={"error": "Task does not exist"})