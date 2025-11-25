from fastapi import HTTPException,APIRouter,Depends 
from .schemas import createModel,updateModel,BookSchema ,BookReviewSchema
from src.db.main import get_session
from src.books.service import BookService
from sqlmodel.ext.asyncio.session import AsyncSession 
from src.auth.dependencies import AccessTokenBearer, RoleChecker
from datetime import datetime
from src.errors import BookNotFound

book_service = BookService()
book_router = APIRouter()
acccess_token_bearer = AccessTokenBearer()
role_checker = Depends(RoleChecker(["admin", "user"]))

@book_router.get("/",response_model=list[BookSchema], dependencies=[role_checker])
async def index(session:AsyncSession=Depends(get_session) ,token_details=Depends(acccess_token_bearer),):
    return await book_service.get_books(session)

@book_router.get("/user/{user_id}",response_model=list[BookSchema], dependencies=[role_checker])
async def get_book_submissions(user_id: str, session:AsyncSession=Depends(get_session) ,token_details=Depends(acccess_token_bearer),):
    return await book_service.get_user_books(user_id, session)


@book_router.get("/{book_id}",response_model=BookReviewSchema, dependencies=[role_checker])
async def get_book_by_id(book_id:str, session:AsyncSession=Depends(get_session),token_details=Depends(acccess_token_bearer),):
      book = await book_service.get_books_by_id(book_id,session)
      if not book:
        raise BookNotFound()
      return book


@book_router.post("",response_model=BookSchema, dependencies=[role_checker])
async def create_book(book:createModel, session:AsyncSession=Depends(get_session),token_details=Depends(acccess_token_bearer),):
    user_uid = token_details.get("user")["uid"]
    new_book = await book_service.create_book(book,user_uid,session)
    return new_book



@book_router.put("/{book_id}",response_model=BookSchema, dependencies=[role_checker])
async def update_book(book_id:str,updated_book:updateModel,session:AsyncSession=Depends(get_session),token_details=Depends(acccess_token_bearer),):
    book = await book_service.update_book(book_id,updated_book,session)
    if book:
        return book
    raise BookNotFound()  



@book_router.delete("/{book_id}", status_code=204, dependencies=[role_checker])
async def remove_book(book_id: str,session: AsyncSession = Depends(get_session),token_details=Depends(acccess_token_bearer),):
    deleted = await book_service.remove_book(book_id, session)
    if not deleted:
        raise BookNotFound()
    

