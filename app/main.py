from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.schemas.task import TaskCreate, TaskRead
from app.models.task import ProcessingTask
from app.tasks import process_media_task
from contextlib import asynccontextmanager
from app.database import async_engine
from app.models.base import Base

    
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app = FastAPI(title="Media Processor API 🎥", lifespan=lifespan)

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


@app.post("/tasks", response_model=TaskRead)
async def create_task(task_data: TaskCreate, db: AsyncSession = Depends(get_db)):
    """
    Creating new tasks
    """
    new_task = ProcessingTask(file_url=str(task_data.file_url))
    
    db.add(new_task)
    await db.commit()
    await db.refresh(new_task) 
    process_media_task.delay(str(new_task.id))
    
    return new_task

@app.get("/tasks/{task_id}", response_model=TaskRead)
async def get_task(task_id: UUID, db: AsyncSession = Depends(get_db)):
    """
    Get task by id
    """
    task = await db.get(ProcessingTask, task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found 🔍")
        
    return task

@app.get("/tasks/{task_id}/status")
async def get_task_status(task_id: UUID, db: AsyncSession = Depends(get_db)):
    """
    Get task status by id
    """
    query = select(ProcessingTask).where(ProcessingTask.id == task_id)
    result = await db.execute(query)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found 🔍")

    return {"status": task.status}