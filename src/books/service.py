from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.models import Book
from sqlmodel import select, desc
from .schemas import createModel, updateModel

class BookService:
    async def get_books(self, session: AsyncSession):
        statement = select(Book).order_by(desc(Book.created_at))
        result = await session.exec(statement)
        return result.all()

    async def get_user_books(self, user_id: str, session: AsyncSession):
        statement = select(Book).where(Book.user_uid == user_id).order_by(desc(Book.created_at))
        result = await session.exec(statement)
        return result.all()

    async def get_books_by_id(self, uid: str, session: AsyncSession):
        statement = select(Book).where(Book.uid == uid)  
        result = await session.exec(statement)
        return result.first()  # ← Returns None if not found

    async def create_book(self, book_data: createModel, user_uid: str, session: AsyncSession):
        new_dict = book_data.model_dump()
        new_book = Book(**new_dict)
        new_book.user_uid = user_uid
        session.add(new_book)
        await session.commit()
        await session.refresh(new_book)  # ← Critical!
        return new_book

    async def update_book(self, uid: str, book_update: updateModel, session: AsyncSession):
        book_to_update = await self.get_books_by_id(uid, session)  # ← Fixed method name
        if book_to_update is not None:
            updated_data = book_update.model_dump()
            for k, v in updated_data.items():
                setattr(book_to_update, k, v)
            await session.commit()
            await session.refresh(book_to_update)  # ← Critical!
            return book_to_update
        else:
            return None

    async def remove_book(self, uid: str, session: AsyncSession):
        book_to_delete = await self.get_books_by_id(uid, session)  # ← Fixed method name
        if book_to_delete is not None:
            await session.delete(book_to_delete)
            await session.commit()
            return {}
        else:
            return None