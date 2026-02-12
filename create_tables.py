import asyncio
from app.database import engine, Base
# חשוב לייבא את המודלים כדי ש-SQLAlchemy יכיר אותם לפני יצירת הטבלאות
from app.models.task import ProcessingTask 

async def create_db():
    async with engine.begin() as conn:
        # פקודה זו יוצרת את כל הטבלאות שמוגדרות תחת Base
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully! 🎉")

if __name__ == "__main__":
    asyncio.run(create_db())