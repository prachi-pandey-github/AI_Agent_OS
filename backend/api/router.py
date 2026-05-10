from fastapi import APIRouter
from .routers import chat, agents

api_router = APIRouter()

# Include routers
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])

# Additional routers will be added here as they're implemented
# api_router.include_router(memory.router, prefix="/memory", tags=["memory"])
# api_router.include_router(rag.router, prefix="/rag", tags=["rag"])
# api_router.include_router(graph.router, prefix="/graph", tags=["graph"])