from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI()

FILE_NAME = "tasks.json"

# ---------------- Helper Functions ----------------
def read_tasks():
    if not os.path.exists(FILE_NAME):
        return []
    with open(FILE_NAME, "r") as file:
        return json.load(file)

def write_tasks(tasks):
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)

# ---------------- Data Model ----------------
class Task(BaseModel):
    id: int
    title: str
    completed: bool = False

# ---------------- APIs ----------------

@app.get("/")
def home():
    return {"message": "API with file storage running"}

# GET all tasks
@app.get("/tasks")
def get_tasks():
    return read_tasks()

# POST create task
@app.post("/tasks")
def create_task(task: Task):
    tasks = read_tasks()

    # check duplicate ID
    for t in tasks:
        if t["id"] == task.id:
            raise HTTPException(status_code=400, detail="Task ID already exists")

    tasks.append(task.dict())
    write_tasks(tasks)

    return {"message": "Task added", "task": task}

# DELETE task
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    tasks = read_tasks()

    new_tasks = [t for t in tasks if t["id"] != task_id]

    if len(tasks) == len(new_tasks):
        raise HTTPException(status_code=404, detail="Task not found")

    write_tasks(new_tasks)
    return {"message": "Task deleted"}

# UPDATE task
@app.put("/tasks/{task_id}")
def update_task(task_id: int, updated_task: Task):
    tasks = read_tasks()
    found = False

    for t in tasks:
        if t["id"] == task_id:
            t["title"] = updated_task.title
            t["completed"] = updated_task.completed
            found = True
            break

    if not found:
        raise HTTPException(status_code=404, detail="Task not found")

    write_tasks(tasks)
    return {"message": "Task updated"}