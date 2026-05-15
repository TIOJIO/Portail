from sqlalchemy.orm import Session
from . import models


def get_or_create_user(db: Session, sub: str, email: str, full_name: str):
    user = db.query(models.User).filter(models.User.sub == sub).first()
    if user:
        return user

    user = models.User(sub=sub, email=email, full_name=full_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def create_project(db: Session, name: str, description: str, created_by: int):
    project = models.Project(name=name, description=description, created_by=created_by)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_projects(db: Session, user_id: int):
    return db.query(models.Project).filter(models.Project.created_by == user_id).all()


def delete_project(db: Session, project_id: int, user_id: int):
    project = db.query(models.Project).filter(
        models.Project.id == project_id,
        models.Project.created_by == user_id
    ).first()

    if not project:
        return None

    db.delete(project)
    db.commit()
    return project


def create_task(db: Session, title: str, status: str, project_id: int, assigned_to: int):
    task = models.Task(
        title=title,
        status=status,
        project_id=project_id,
        assigned_to=assigned_to
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_tasks_by_project(db: Session, project_id: int):
    return db.query(models.Task).filter(models.Task.project_id == project_id).all()