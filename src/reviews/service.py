from src.db.models import Reviews
from fastapi import APIRouter, Depends, HTTPException, status
from src.auth.service import UserService
from src.books.service import BookService
from sqlmodel.ext.asyncio.session import AsyncSession
from src.reviews.schemes import ReviewCreateModel
import logging

book_service = BookService()
user_service = UserService()

class ReviewCreate:
    async def create_review(self, user_email: str, book_uid: str, review_data: ReviewCreateModel, session: AsyncSession) -> Reviews:
        try:
            book = await book_service.get_books_by_id(uid=book_uid, session=session)  # ✅ Fixed method name
            user = await user_service.get_user_by_email(email=user_email, session=session)  # ✅ Fixed parameter name
            review_dict = review_data.model_dump()
            new_review = Reviews(**review_dict)
            if not book:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found.")
            if not user:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
            new_review.book = book
            new_review.user = user
            session.add(new_review)
            await session.commit()
            await session.refresh(new_review)
            return new_review
        except Exception as e:
            logging.exception(e)
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="OOPS! Something went wrong.")