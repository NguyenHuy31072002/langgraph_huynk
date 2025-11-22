from fastapi import FastAPI
from app.routers.developments import rag_basic
from .core.middle_ware.timer_middleware import TimerMiddleware
from loggers.System_logging import SystemLogger
import time 


app = FastAPI(title="LangGraph QA")

app.include_router(rag_basic.router, prefix="/qa", tags=["QA"])


app.add_middleware(TimerMiddleware)
app.add_middleware(
    TimerMiddleware,
    logger=SystemLogger(),  # giờ đã hợp lệ
)


# @app.on_event("startup")
# async def startup_event():
#     start = time.perf_counter()
#     init_qdrant_service()
#     end = time.perf_counter()
#     get_qdrant_service()  


#     print("Starting up...")
#     SystemLogger.success(f"Start up done after: {round(time.perf_counter() - start,1)}s")
