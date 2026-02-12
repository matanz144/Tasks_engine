from app.celery_app import celery_app
from app.database import SessionLocal
from app.models.task import ProcessingTask, TaskStatus
from sqlalchemy import select
import time
import traceback

@celery_app.task(bind=True, name="process_media_task", max_retries=3, default_retry_delay=60)
def process_media_task(self, task_id: str):
    db = SessionLocal()
    task = None
    try:
        stmt = select(ProcessingTask).where(ProcessingTask.id == task_id)
        result = db.execute(stmt)
        task = result.scalar_one_or_none()

        if not task:
            print(f"Task {task_id} not found in DB, retrying...")
            raise self.retry(countdown=5)

        task.status = TaskStatus.PROCESSING
        db.commit()

        # This is just to simulate some work on the file
        print(f"Working on task {task_id} with URL: {task.file_url}")
        time.sleep(10) 

        task.status = TaskStatus.COMPLETED
        db.commit()
        
        return f"Task {task_id} finished successfully"
    
    except Exception as e:
        if task:
            task.status = TaskStatus.FAILED
            full_error = traceback.format_exc()
            task.error_log = full_error
            db.commit()
            
        raise self.retry(exc=e)
    finally:
        db.close()