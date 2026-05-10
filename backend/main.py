from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

try:
    from backend.services.database import db_manager
    from backend.orchestrator.orchestrator import orchestrator
    from backend.api.router import api_router
except ImportError:
    from services.database import db_manager
    from orchestrator.orchestrator import orchestrator
    from api.router import api_router

logger = logging.getLogger(__name__)

app = FastAPI(title="AI Agent OS", description="An intelligent AI operating system with multi-agent orchestration", version="0.1.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router)

@app.on_event("startup")
async def startup_event():
    """Initialize connections and start services on application startup."""
    print("[STARTUP] Starting AI Agent OS...")
    try:
        # Connect to databases
        print("[STARTUP] Connecting to databases...")
        await db_manager.connect_all()
        print("[STARTUP] Database connection attempt completed")
        
        # Start all agents with timeout
        print("[STARTUP] Starting agents...")
        try:
            import asyncio
            await asyncio.wait_for(orchestrator.start_all_agents(), timeout=10.0)
            print("[STARTUP] All agents started")
        except asyncio.TimeoutError:
            print("[STARTUP] Agent startup timed out after 10 seconds")
            logger.warning("Agent startup timed out. The API will continue with degraded functionality.")
        except Exception as e:
            print(f"[STARTUP] Failed to start agents: {e}")
            logger.warning(f"Failed to start agents: {e}. The API will continue with degraded functionality.")
        
        print("[STARTUP] Startup complete")
    except Exception as e:
        print(f"[STARTUP] Error during startup: {e}")
        logger.error(f"Failed to start AI Agent OS: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on application shutdown."""
    logger.info("Shutting down AI Agent OS...")
    try:
        # Stop all agents
        try:
            await orchestrator.stop_all_agents()
            logger.info("All agents stopped")
        except Exception as e:
            logger.warning(f"Error stopping agents: {e}")
        
        # Close database connections
        try:
            await db_manager.close_all()
            logger.info("Database connections closed")
        except Exception as e:
            logger.warning(f"Error closing database connections: {e}")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")

@app.get("/")
async def root():
    return {"message": "Welcome to AI Agent OS"}

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    # Check if we can connect to databases
    db_status = {
        "postgres": db_manager.postgres is not None,
        "redis": db_manager.redis is not None,
        "qdrant": db_manager.qdrant is not None,
        "neo4j": db_manager.neo4j is not None
    }
    
    # Check if agents are running
    agents_status = orchestrator.list_agents()
    
    return {
        "status": "healthy",
        "databases": db_status,
        "agents": [{"id": agent["agent_id"], "name": agent["name"], "active": agent["is_active"]} for agent in agents_status]
    }