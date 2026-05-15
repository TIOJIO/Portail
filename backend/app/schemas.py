from pydantic import BaseModel
from typing import Optional


class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str]

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str
    status: str = "TODO"
    assigned_to: Optional[int] = None


class TaskOut(BaseModel):
    id: int
    title: str
    status: str
    project_id: int

    class Config:
        from_attributes = True