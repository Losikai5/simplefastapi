from src.db.models import Book
from sqlalchemy.ext.asyncio import AsyncEngine,create_async_engine,async_sessionmaker
from src.config import Config
from sqlmodel import SQLModel
from sqlalchemy.orm import sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession

engine:AsyncEngine = create_async_engine(url=Config.DATABASE_URL ,echo = True)
async def init_db():
     async with engine.begin() as conn:
          await conn.run_sync(SQLModel.metadata.create_all)

async_session = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)

async def get_session():
     async with async_session() as session:
          yield session

    