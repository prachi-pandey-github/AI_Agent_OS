# AI Agent OS

An intelligent AI operating system with multi-agent orchestration, persistent memory, advanced RAG pipelines, and a modern frontend.

## Features

- **Multi-Agent System**: Planner, Memory, Research, Critic, Document, and Tool agents
- **Persistent Memory**: Short-term, long-term vector, episodic, semantic, and temporal memory
- **Advanced RAG Pipeline**: Semantic chunking, hybrid retrieval, metadata filtering, reranking, and more
- **Knowledge Graph System**: Entity extraction, relationship mapping, semantic linking, and multi-hop reasoning
- **Multi-Modal Support**: PDF ingestion, OCR, image processing, audio transcription, and document parsing
- **Agent Collaboration**: Shared memory layer, internal communication, task decomposition, and reflection loops
- **Modern Frontend**: ChatGPT-like interface with real-time streaming responses
- **Production Features**: Docker support, environment configuration, logging, error handling, and API rate limiting

## Architecture

```
project/
│
├── backend/
│   ├── agents/           # Agent implementations
│   ├── orchestrator/     # Agent orchestration logic
│   ├── memory/           # Memory management
│   ├── rag/              # Retrieval-Augmented Generation pipeline
│   ├── graph/            # Knowledge graph implementation
│   ├── tools/            # External tool integrations
│   ├── api/              # API endpoints and routers
│   ├── models/           # Data models
│   ├── services/         # Business logic services
│   ├── websocket/        # WebSocket handling
│   └── main.py           # FastAPI application entry point
│
├── frontend/
│   ├── index.html        # Main chat interface
│   ├── chat.html         # Chat workspace
│   ├── dashboard.html    # Agent monitoring dashboard
│   ├── graph.html        # Knowledge graph visualization
│   ├── upload.html       # File upload center
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript files
│   └── assets/           # Static assets
│
├── docker/               # Docker configuration files
├── uploads/              # Uploaded files storage
├── vector_store/         # Vector database storage
├── docker-compose.yml    # Docker Compose configuration
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
```

## Prerequisites

- Docker and Docker Compose
- Python 3.9+ (for local development)
- Git

## Quick Start with Docker

The easiest way to get started is using Docker Compose:

```bash
# Clone the repository
git clone <repository-url>
cd AI_Agent_OS

# Start all services
docker-compose up -d

# The system will be available at:
# - Frontend: http://localhost
# - Backend API: http://localhost:8000
# - API Documentation: http://localhost:8000/docs
```

## Manual Setup (Development)

If you prefer to run the system manually for development:

### Backend Setup

```bash
# Clone the repository
git clone <repository-url>
cd AI_Agent_OS/backend

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration

# Start the backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

The frontend uses plain HTML, TailwindCSS (via CDN), and JavaScript, so no build step is required. Simply open `frontend/index.html` in a web browser.

However, for development, you might want to serve it through a web server:

```bash
cd AI_Agent_OS/frontend
# Using Python's built-in server
python -m http.server 8080

# Or using any other static file server
```

## Environment Variables

Create a `.env` file in the backend directory with the following variables:

```
# Database Configuration
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=ai_agent_os

REDIS_HOST=localhost
REDIS_PORT=6379

QDRANT_HOST=localhost
QDRANT_PORT=6333

NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=password

# Ollama Configuration
OLLAMA_HOST=localhost
OLLAMA_PORT=11434

# Application Configuration
DEBUG=True
SECRET_KEY=your-secret-key-here
```

## API Endpoints

### Chat Endpoints
- `POST /chat/session` - Create a new chat session
- `GET /chat/session/{session_id}` - Get chat history
- `DELETE /chat/session/{session_id}` - Delete a chat session
- `WS /chat/ws/{session_id}` - WebSocket for real-time chat

### Agent Endpoints
- `GET /agents` - List all agents
- `GET /agents/{agent_id}` - Get specific agent details
- `POST /agents/{agent_id}/start` - Start an agent
- `POST /agents/{agent_id}/stop` - Stop an agent
- `POST /agents/workflow/{workflow_name}` - Execute a workflow
- `POST /agents/task` - Process a task

### Health Check
- `GET /health` - System health status
- `GET /` - Welcome message

## Database Services

The system uses four different database technologies:

1. **PostgreSQL** - Structured data storage
2. **Redis** - Caching and short-term memory
3. **Qdrant** - Vector storage for semantic search
4. **Neo4j** - Knowledge graph storage

All services are configured to start automatically with Docker Compose.

## Extending the System

### Adding New Agents

To add a new agent:
1. Create a new class inheriting from `BaseAgent` in `backend/agents/`
2. Implement the `process` method
3. Register the agent in the orchestrator (in `backend/orchestrator/orchestrator.py`)

### Adding New API Endpoints

1. Create a new router file in `backend/api/routers/`
2. Add the router to `backend/api/router.py`
3. The main application will automatically include it

## Production Deployment

For production deployment:

1. Update the CORS middleware in `backend/main.py` to restrict origins
2. Use proper secret keys and passwords
3. Consider using a reverse proxy (nginx) for SSL termination
4. Set up monitoring and logging
5. Configure proper resource limits in Docker Compose

## Troubleshooting

### Common Issues

1. **Database Connection Failures**
   - Ensure all Docker containers are running: `docker-compose ps`
   - Check container logs: `docker-compose logs <service-name>`
   - Verify environment variables in `.env` file

2. **Ollama Model Issues**
   - The Ollama container needs to pull models on first startup
   - You can pre-pull models by accessing the container:
     ```bash
     docker-compose exec ollama ollama pull llama3
     docker-compose exec ollama ollama pull mistral
     ```

3. **Port Conflicts**
   - If ports 8000, 5432, 6379, 6333, or 7474/7687 are in use, either:
     - Stop the conflicting services
     - Modify the port mappings in `docker-compose.yml`

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- FastAPI for the high-performance web framework
- LangGraph for agent orchestration
- Ollama for local LLM inference
- TailwindCSS for the modern frontend UI
- All the open-source databases and libraries used in this project