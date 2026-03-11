# PerplexityClone Backend API

A sophisticated AI-powered search application backend that implements intelligent query routing, web search via Tavily, and Gemini LLM summarization with both streaming and non-streaming capabilities.

## � How It Works

The PerplexityClone backend follows an intelligent, multi-stage process to deliver accurate, well-cited responses:

1. **Query Analysis**: When a user submits a query, the system first analyzes it using an intelligent router that determines the optimal processing path
2. **Strategy Selection**: The router chooses between three approaches:
   - **Search**: Requires web browsing for current information and citations
   - **Direct**: Answerable directly by AI without external sources
   - **Clarify**: Query needs user clarification for better results
3. **Web Search** (if needed): For search queries, Tavily API fetches relevant web sources with configurable depth and result limits
4. **Content Processing**: Raw search results are extracted, cleaned, and structured for optimal LLM processing
5. **AI Summarization**: Google Gemini 2.5 Flash analyzes the processed content and generates a structured, citation-rich response
6. **Response Formatting**: The AI output is formatted into a structured JSON with numbered citations, references, and metadata
7. **Session Storage**: All interactions are saved to maintain conversation context and enable follow-up questions

The system supports both standard HTTP responses and real-time streaming for enhanced user experience, with built-in caching and comprehensive error handling throughout the pipeline.

## �🚀 Features

- **Intelligent Query Routing**: Automatically decides between web search, direct LLM answers, or clarification requests
- **Web Search Integration**: Powered by Tavily API for comprehensive web search
- **AI Summarization**: Uses Google Gemini 2.5 Flash for intelligent content summarization
- **Streaming Support**: Real-time streaming responses for better user experience
- **Session Management**: Persistent conversation history and context
- **Citation System**: Proper source attribution and reference management
- **Agentic Search**: Advanced graph-based search with LangGraph integration
- **RESTful API**: Clean, well-structured API endpoints

## 📁 Project Structure

```
backend/
├── main.py                           # Main FastAPI application (non-streaming)
├── main_streaming.py                 # FastAPI application for streaming
├── requirements.txt                  # Python dependencies
├── .env                             # Environment variables (gitignored)
├── src/
│   └── app/
│       ├── api/                     # API routes and endpoints
│       │   └── routes/
│       │       └── v1/
│       │           ├── agentic_graph_search_router.py    # Graph-based search
│       │           ├── get_library_recent_router.py     # Recent library items
│       │           ├── get_session_history_all_router.py # All session history
│       │           ├── get_session_history_router.py    # Session history
│       │           ├── search_router_langchain.py       # LangChain search
│       │           ├── search_router_langchain_streaming.py # Streaming search
│       │           ├── tavily_search_extract_save_fields_router.py # Field extraction
│       │           ├── tavily_search_router.py          # Tavily search
│       │           ├── user_search_session_router.py     # User sessions
│       │           └── user_service_router.py           # User services
│       ├── exceptions/              # Custom exception handlers
│       ├── logger/                  # Logging configuration
│       │   ├── logs/               # Log files directory
│       │   └── setup.py            # Logging setup utilities
│       ├── models/                  # Database models (empty)
│       ├── output/                  # Output formatting utilities
│       ├── schemas/                 # Pydantic schemas (empty)
│       ├── services/                # Business logic services
│       │   ├── searchSession/       # Session management
│       │   ├── tavilyResearch/      # Research utilities
│       │   ├── tavilySearch/        # Core search functionality
│       │   │   ├── agent/          # Search agent logic
│       │   │   │   ├── controller.py        # Main search controller
│       │   │   │   ├── controller_streaming.py # Streaming controller
│       │   │   │   ├── router.py            # Query routing logic
│       │   │   │   └── utils/              # Agent utilities
│       │   │   ├── pipeline/        # Search pipelines
│       │   │   │   ├── pipeline.py          # Standard pipeline
│       │   │   │   └── pipeline_streaming.py # Streaming pipeline
│       │   │   └── services/        # Core services
│       │   │       ├── controller.ipynb     # Development notebook
│       │   │       ├── extract_fields.py    # Field extraction
│       │   │       ├── get_library_recent.py # Recent library items
│       │   │       ├── get_session_history.py # Session history
│       │   │       ├── get_session_history_all.py # All history
│       │   │       ├── learning.ipynb       # Learning notebook
│       │   │       ├── save_tavily_result.py # Result saving
│       │   │       ├── sse.py               # Server-sent events
│       │   │       ├── summarizer.py        # Content summarization
│       │   │       ├── summarizer_streaming.py # Streaming summarization
│       │   │       └── tavily_search.py     # Tavily API wrapper
│       │   ├── tavilySearchLanggraph/ # LangGraph integration
│       │   │   ├── agentic_graph_search.py # Graph search engine
│       │   │   └── utils/              # Graph utilities
│       │   └── users/               # User services
│       └── utils/                   # General utilities
└── config/                         # Configuration files
└── data/                          # Data storage
```

## 🔧 Environment Setup

### Required Environment Variables

Create a `.env` file in the backend root directory:

```env
# Tavily API for web search
TAVILY_API_KEY=your_tavily_api_key_here
TAVILY_CACHE_TTL_SECONDS=600

# Google Gemini API for AI summarization
GEMINI_API_KEY=your_gemini_api_key_here

# Logging configuration
LOG_LEVEL=INFO
LOG_TO_CONSOLE=1
LOG_CONSOLE_LEVEL=WARNING
LOG_MAX_BYTES=1000000
LOG_BACKUP_COUNT=3
```

### Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Key dependencies include:
- **FastAPI**: Web framework for building APIs
- **Tavily Python**: Web search API client
- **LangChain**: LLM framework and chains
- **LangChain Google GenAI**: Google Gemini integration
- **python-dotenv**: Environment variable management
- **uvicorn**: ASGI server for FastAPI

## 🌐 API Endpoints

### Base URL
- **Non-streaming**: `http://127.0.0.1:8000`
- **Streaming**: `http://127.0.0.1:8001`

### Health Check
```
GET /health
```

### Search Endpoints

#### Agentic Search (Intelligent Routing)
```http
POST /api/v1/agentic-search
Content-Type: application/json

{
  "query": "What are the latest developments in quantum computing?",
  "session_id": "optional-uuid",
  "email": "optional-user-email"
}
```

#### Agentic Graph Search (Advanced)
```http
POST /api/v1/agentic-graph-search
Content-Type: application/json

{
  "query": "Explain the impact of AI on healthcare",
  "session_id": "optional-uuid",
  "email": "optional-user-email"
}
```

#### Streaming Search
```http
POST /api/v1/agentic-search-stream
Content-Type: application/json

{
  "query": "Latest news about climate change",
  "session_id": "optional-uuid",
  "email": "optional-user-email"
}
```

### Session Management

#### Get Session History
```http
GET /api/v1/session-history/{session_id}
```

#### Get All Session History
```http
GET /api/v1/session-history-all/{session_id}
```

#### Get Recent Library Items
```http
GET /api/v1/library-recent
```

### User Services

#### User Operations
```http
POST /api/v1/user-service
GET /api/v1/user-service
```

## 🧠 Core Components

### 1. Query Router (`src/app/services/tavilySearch/agent/router.py`)
Intelligently routes queries to different processing paths:
- **Search**: Requires web browsing and citations
- **Direct**: Answerable directly by LLM without browsing
- **Clarify**: Needs user clarification

### 2. Search Controller (`src/app/services/tavilySearch/agent/controller.py`)
Main orchestrator that:
- Determines search strategy
- Executes Tavily search pipeline
- Manages LLM summarization
- Handles session context

### 3. Summarizer (`src/app/services/tavilySearch/services/summarizer.py`)
AI-powered content summarization using Gemini:
- Structured JSON output with citations
- Multiple content types (paragraphs, headings, bullets, code)
- Text sanitization and formatting

### 4. Tavily Search Service (`src/app/services/tavilySearch/services/tavily_search.py`)
Web search integration with:
- Configurable search depth and result limits
- Built-in caching mechanism
- Error handling and normalization

### 5. Pipeline System (`src/app/services/tavilySearch/pipeline/`)
Modular search pipelines:
- **Standard Pipeline**: Search → Extract → Summarize
- **Streaming Pipeline**: Real-time response streaming

## 🔄 Response Format

### Standard Response Structure
```json
{
  "summary_json": {
    "answer": [
      {
        "type": "paragraph",
        "text": "Response content with citations [1][2]",
        "citations": [1, 2]
      }
    ],
    "references": [
      {
        "index": 1,
        "title": "Source title",
        "url": "https://example.com"
      }
    ]
  },
  "images": [],
  "raw_results": [],
  "response_time": 1.23,
  "request_id": "unique-request-id",
  "follow_up_questions": ["Question 1", "Question 2"],
  "used_search": true,
  "query": "original query",
  "session_id": "session-uuid",
  "email": "user-email"
}
```

## 🚀 Running the Application

### Non-Streaming Server
```bash
cd backend
python main.py
```
Server runs on `http://127.0.0.1:8000`

### Streaming Server
```bash
cd backend
python main_streaming.py
```
Server runs on `http://127.0.0.1:8001`

### Development Mode with Auto-reload
Both main files include auto-reload configuration for development.

## 📝 Logging

Comprehensive logging system with:
- **Rotating file handlers**: Automatic log rotation
- **Console output**: Configurable console logging
- **Structured format**: Timestamp, level, module, message
- **Log levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL

Log files are automatically created in `src/app/logger/logs/` with timestamped filenames.

## 🔍 Search Flow

1. **Query Analysis**: Router analyzes query type and requirements
2. **Strategy Selection**: Choose between search, direct, or clarify paths
3. **Web Search** (if needed): Tavily API fetches relevant sources
4. **Content Processing**: Extract and prepare content for LLM
5. **AI Summarization**: Gemini creates structured response with citations
6. **Response Formatting**: Format response with proper structure
7. **Session Storage**: Save interaction for context continuity

## 🎯 Key Features

### Intelligent Routing
- Automatic detection of search vs. direct answer needs
- Context-aware decision making
- Fallback mechanisms for edge cases

### Citation System
- Automatic source attribution
- Numbered reference linking
- Structured reference metadata

### Session Management
- Persistent conversation context
- History retrieval and analysis
- Follow-up question generation

### Streaming Support
- Real-time response delivery
- Server-sent events (SSE)
- Progressive content loading

## 🔧 Configuration

### Search Parameters
- **max_results**: Number of search results (default: 3)
- **search_depth**: "basic" or "advanced" (default: "advanced")
- **include_answer**: Include synthesized answer (default: true)
- **include_images**: Include image results (default: true)

### Cache Settings
- **TAVILY_CACHE_TTL_SECONDS**: Cache duration in seconds (default: 600)

### LLM Settings
- **Model**: Gemini 2.5 Flash
- **Temperature**: 0.2 for consistent responses

## 🛠 Development Notes

### Architecture Patterns
- **Modular Design**: Clear separation of concerns
- **Service Layer**: Business logic isolated from API layer
- **Pipeline Pattern**: Composable search and processing pipelines
- **Agent Pattern**: Intelligent decision-making components

### Error Handling
- Comprehensive exception handling
- Graceful degradation
- Detailed error reporting with tracebacks

### Performance Considerations
- Response caching for repeated queries
- Efficient LLM usage with structured prompts
- Streaming for large responses

## 📚 API Documentation

Once running, visit:
- **Non-streaming**: `http://127.0.0.1:8000/docs`
- **Streaming**: `http://127.0.0.1:8001/docs`

Interactive API documentation provided by FastAPI's built-in Swagger UI.

## 🤝 Integration

This backend is designed to work with:
- **Frontend**: React/Vue/Angular applications
- **Mobile**: iOS/Android apps via HTTP APIs
- **Other Services**: Microservices architecture
- **Webhooks**: Event-driven integrations

## 🔐 Security Considerations

- API keys should be kept secure and never committed to version control
- CORS configuration should be adjusted for production environments
- Rate limiting should be implemented for production use
- Input validation and sanitization are implemented at multiple layers

## 📈 Monitoring

- Health check endpoint for load balancers
- Structured logging for monitoring systems
- Response time tracking
- Error rate monitoring

---

**Developer**: Dr. Partha Majumder

**Note**: This backend is part of the PerplexityClone project, which aims to create a sophisticated AI-powered search application similar to Perplexity.ai.
