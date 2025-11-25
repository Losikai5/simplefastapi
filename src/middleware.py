'''from fastapi import FastAPI
from fastapi.requests import Request
import time
import logging
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
logger = logging.getLogger("uvicorn.access")
logger.disabled = True
def register_middleware(app: FastAPI):
    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()
        print("before", start_time)
        response = await call_next(request)
        process_time = time.time() - start_time
        message = f"{request.client.host}:{request.client.port}:{request.method} {request.url.path} completed_in={process_time:.2f}s status_code={response.status_code}"
        logger.info(message)
        print(" process after", process_time)
        # response.headers["X-Process-Time"] = str(process_time)
        return response
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1"],
    )'''