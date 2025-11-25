from fastapi import FastAPI, HTTPException
from .books.routers import book_router
from src.auth.routers import auth_router
from src.db.models import User, Book, Reviews
from src.reviews.routes import reviews_router
from src.tags.routes import tags_router
from .errors import register_error_handlers
# Note: Database migrations are handled by Alembic
# from .middleware import register_middleware  # Uncomment if needed

version = "v1"
app = FastAPI(title="Book management system", description="it manages books in the store", version=version)
register_error_handlers(app)
# register_middleware(app)  # Uncomment if needed
app.include_router(book_router, prefix=f"/api/{version}/books", tags=["books"])
app.include_router(auth_router, prefix=f"/api/{version}/auth", tags=["auth"])
app.include_router(reviews_router, prefix=f"/api/{version}/reviews", tags=["reviews"])
app.include_router(tags_router, prefix=f"/api/{version}/tags", tags=["tags"])