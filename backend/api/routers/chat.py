from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from typing import List, Dict, Any
import json
import asyncio

try:
    from backend.orchestrator.orchestrator import orchestrator
    from backend.rag.pipeline import rag_pipeline
    from backend.graph.pipeline import kg_pipeline
except ImportError:
    from orchestrator.orchestrator import orchestrator
    from rag.pipeline import rag_pipeline
    from graph.pipeline import kg_pipeline

router = APIRouter(prefix="/chat", tags=["chat"])

# In-memory storage for chat sessions (in production, use a database)
chat_sessions: Dict[str, List[Dict[str, Any]]] = {}

@router.post("/session")
async def create_chat_session(user_id: str = "default"):
    """Create a new chat session."""
    session_id = f"session_{len(chat_sessions)}_{user_id}"
    chat_sessions[session_id] = []
    return {"session_id": session_id, "message": "Chat session created"}

@router.get("/session/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session."""
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session_id": session_id, "history": chat_sessions[session_id]}

@router.delete("/session/{session_id}")
async def delete_chat_session(session_id: str):
    """Delete a chat session."""
    if session_id not in chat_sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    del chat_sessions[session_id]
    return {"message": "Session deleted"}

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat."""
    await websocket.accept()
    
    # Initialize session if not exists
    if session_id not in chat_sessions:
        chat_sessions[session_id] = []
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Store user message
            user_message = {
                "type": "user",
                "content": message_data.get("content", ""),
                "timestamp": asyncio.get_event_loop().time()
            }
            chat_sessions[session_id].append(user_message)
            
            # Echo back user message (in a real system, we'd process with agents)
            await websocket.send_text(json.dumps(user_message))
            
            # Process with AI agents
            try:
                # Use orchestrator to process the task
                result = await orchestrator.process_task(user_message["content"])
                
                # Create bot response
                bot_message = {
                    "type": "bot",
                    "content": f"I processed your message: '{user_message['content']}'. Here's what I found: {json.dumps(result, indent=2)[:200]}...",
                    "timestamp": asyncio.get_event_loop().time(),
                    "metadata": {
                        "agents_used": ["planner", "researcher", "critic", "memory"],
                        "processing_result": result
                    }
                }
                
                # Store bot message
                chat_sessions[session_id].append(bot_message)
                
                # Send bot response
                await websocket.send_text(json.dumps(bot_message))
                
            except Exception as e:
                error_message = {
                    "type": "bot",
                    "content": f"Sorry, I encountered an error: {str(e)}",
                    "timestamp": asyncio.get_event_loop().time()
                }
                await websocket.send_text(json.dumps(error_message))
                
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()