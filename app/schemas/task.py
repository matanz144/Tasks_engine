from pydantic import BaseModel, HttpUrl
from uuid import UUID
from datetime import datetime
from app.models.task import TaskStatus

class TaskCreate(BaseModel):
    file_url: HttpUrl  

class TaskRead(BaseModel):
    id: UUID
    status: TaskStatus
    created_at: datetime
    error_log: str | None = None

    class Config:
        from_attributes = True # Let SQLAlchemy work with Pydentic