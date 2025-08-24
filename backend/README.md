# AI-Powered Hotel Concierge - Backend

FastAPI-based backend service for the AI-Powered Hotel Concierge platform.

## Quick Start

1. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Environment Setup**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run Development Server**
   ```bash
   uvicorn app.main:app --reload
   ```

4. **Access API Documentation**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── api/v1/          # API endpoints
│   ├── core/            # Core configuration
│   ├── models/          # SQLModel database models
│   ├── services/        # Business logic services
│   └── utils/           # Utility functions
├── alembic/             # Database migrations
├── requirements.txt     # Python dependencies
└── .env.example        # Environment variables template
```

## Key Features

- **FastAPI** - Modern, fast web framework
- **SQLModel** - Type-safe database operations
- **ChromaDB** - Vector database for AI knowledge base
- **WebSocket** - Real-time chat functionality
- **JWT Authentication** - Secure user authentication
- **Agent Service** - Multi-provider AI system with Gemini, GROQ, Mistral
- **LangChain Integration** - Advanced AI orchestration and management

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new guest
- `POST /api/v1/auth/login` - Login
- `GET /api/v1/auth/me` - Get current user info

### Chat
- `WS /api/v1/chat/ws/{guest_id}` - WebSocket chat endpoint
- `GET /api/v1/chat/history/{guest_id}` - Get chat history

### Bookings
- `POST /api/v1/bookings/` - Create booking
- `GET /api/v1/bookings/` - Get user bookings
- `PUT /api/v1/bookings/{id}` - Update booking

### Admin (Coming in Phase 5)
- `GET /api/v1/admin/dashboard` - Admin dashboard
- `POST /api/v1/knowledge/upload` - Upload documents

## Agent Service

The backend includes a sophisticated multi-provider AI Agent Service:

### Supported Providers
- **Gemini** (Google AI) - Versatile and reliable
- **GROQ** - Ultra-fast inference platform  
- **Mistral** - European AI with strong performance

### Model Suites
- **Light**: Fast responses for simple queries (Llama 3 8B, Gemini Pro, Mistral Small)
- **Heavy**: Complex reasoning tasks (Llama 3 70B, Gemini Pro, Mistral Large)  
- **Thinking**: Analytical problems (DeepSeek, Gemini Pro, Mistral Medium)

### Usage
```python
from app.services.agent_service import agent_service, ModelSuite

response = await agent_service.generate_response(
    prompt="How can I help you today?",
    suite=ModelSuite.LIGHT,
    context={"guest_name": "John", "room": "504"}
)
```

### Features
- Automatic provider fallbacks
- Response caching and optimization
- Performance monitoring
- Cost tracking
- Hotel-specific context integration

## Development

### Database Migrations
```bash
# Create migration
alembic revision --autogenerate -m "Description"

# Run migrations
alembic upgrade head
```

### Testing
```bash
pytest
```

### Code Formatting
```bash
black app/
isort app/
flake8 app/
```