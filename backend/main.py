from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.app.logger.setup import setup_logging

# Routers
from src.app.api.routes.v1.user_service_router import router as user_service_router
from src.app.api.routes.v1.user_search_session_router import (
    router as user_session_router,
)
from src.app.api.routes.v1.tavily_search_router import (
    router as tavily_search_router,
)
from src.app.api.routes.v1.search_router_langchain import (
    router as search_router,
)
from src.app.api.routes.v1.search_router_langchain_streaming import (
    router as search_router_streaming,
)
from src.app.api.routes.v1.get_session_history_router import (
    router as session_history_router,
)
from src.app.api.routes.v1.get_session_history_all_router import (
    router as session_history_all_router,
)
from src.app.api.routes.v1.get_library_recent_router import (
    router as library_recent_router,
)
from src.app.api.routes.v1.agentic_graph_search_router import (
    router as agentic_graph_search_router,
)



setup_logging()

app = FastAPI(title="PerplexityClone API", version="1.0.0")

# Basic CORS (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev only
    allow_credentials=False,  # must be False when allow_origins=["*"]
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
    max_age=3600,
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# API v1
app.include_router(user_service_router, prefix="/api/v1")
app.include_router(user_session_router, prefix="/api/v1")
app.include_router(tavily_search_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")
app.include_router(search_router_streaming, prefix="/api/v1")
app.include_router(session_history_router, prefix="/api/v1")
app.include_router(session_history_all_router, prefix="/api/v1")
app.include_router(library_recent_router, prefix="/api/v1")
app.include_router(agentic_graph_search_router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_includes=["**/*.py"],
        reload_excludes=[
            "**/*.log",
            "**/*.log.*",
            "src/app/logger/logs/*",
            "src\\app\\logger\\logs\\*",
        ],
    )
