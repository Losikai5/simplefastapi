from fastapi import APIRouter, Depends, HTTPException, status
from src.reviews.schemes import ReviewCreateModel
from sqlmodel.ext.asyncio.session import AsyncSession
from src.db.main import get_session
from src.auth.dependencies import get_current_user
from .service import ReviewCreate
from src.db.models import User

review_service = ReviewCreate()
reviews_router = APIRouter()

@reviews_router.post("/reviews/{book_uid}")
async def create_review(book_uid: str,
                        review_data: ReviewCreateModel,
                        current_user: User = Depends(get_current_user),
                        session: AsyncSession = Depends(get_session)):
    new_review = await review_service.create_review(
        user_email=current_user.email,
        book_uid=book_uid,
        review_data=review_data,
        session=session
    )
    return new_review