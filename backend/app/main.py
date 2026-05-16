from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import SessionLocal
from .security import verify_token
from . import crud, schemas
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="GeoTasks API", version="1.0")

# Autoriser ton frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/me", response_model=schemas.UserOut)
def get_me(payload=Depends(verify_token), db: Session = Depends(get_db)):
    sub = payload.get("sub")
    email = payload.get("email")
    full_name = payload.get("name", "")

    if not sub or not email:
        raise HTTPException(status_code=400, detail="Invalid token payload")

    user = crud.get_or_create_user(db, sub=sub, email=email, full_name=full_name)
    return user


@app.post("/projects", response_model=schemas.ProjectOut)
def create_project(
    project: schemas.ProjectCreate,
    payload=Depends(verify_token),
    db: Session = Depends(get_db)
):
    user = crud.get_or_create_user(
        db,
        sub=payload["sub"],
        email=payload["email"],
        full_name=payload.get("name", "")
    )
    return crud.create_project(db, project.name, project.description, user.id)


@app.get("/projects", response_model=list[schemas.ProjectOut])
def list_projects(payload=Depends(verify_token), db: Session = Depends(get_db)):
    user = crud.get_or_create_user(
        db,
        sub=payload["sub"],
        email=payload["email"],
        full_name=payload.get("name", "")
    )
    return crud.list_projects(db, user.id)


@app.delete("/projects/{project_id}")
def delete_project(project_id: int, payload=Depends(verify_token), db: Session = Depends(get_db)):
    user = crud.get_or_create_user(
        db,
        sub=payload["sub"],
        email=payload["email"],
        full_name=payload.get("name", "")
    )

    deleted = crud.delete_project(db, project_id, user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Project not found")

    return {"message": "Project deleted"}


@app.post("/projects/{project_id}/tasks", response_model=schemas.TaskOut)
def create_task(
    project_id: int,
    task: schemas.TaskCreate,
    payload=Depends(verify_token),
    db: Session = Depends(get_db)
):
    user = crud.get_or_create_user(
        db,
        sub=payload["sub"],
        email=payload["email"],
        full_name=payload.get("name", "")
    )

    return crud.create_task(db, task.title, task.status, project_id, user.id)


@app.get("/projects/{project_id}/tasks", response_model=list[schemas.TaskOut])
def list_tasks(project_id: int, payload=Depends(verify_token), db: Session = Depends(get_db)):
    return crud.list_tasks_by_project(db, project_id)