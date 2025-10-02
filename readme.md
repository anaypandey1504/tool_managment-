# 🛠️ Tool Management & Semantic Search API

A production-ready FastAPI backend service with PostgreSQL and Qdrant vector database for semantic search and tool management with RAG capabilities.

## 📋 Features

- ✅ **CRUD Operations** for tool management (Create, Read, Update, Delete)
- 🔍 **Semantic Search** using vector embeddings and Qdrant
- 📊 **PostgreSQL** for relational data storage
- 🎯 **Qdrant Vector Database** for similarity search
- 📝 **Search History** tracking with timestamps
- 🚀 **FastAPI** with automatic API documentation
- 🐳 **Docker** containerization for databases
- 🔐 **Type-safe** with Pydantic schemas

## 🏗️ Architecture

```
┌─────────────┐
│   FastAPI   │
│  Application│
└──────┬──────┘
       │
       ├─────────────┬─────────────┐
       │             │             │
       ▼             ▼             ▼
┌───────────┐ ┌───────────┐ ┌──────────────┐
│PostgreSQL │ │  Qdrant   │ │Sentence      │
│ Database  │ │  Vector   │ │Transformers  │
│           │ │    DB     │ │  (Embeddings)│
└───────────┘ └───────────┘ └──────────────┘
```

## 📦 Tech Stack

- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Relational database
- **Qdrant** - Vector similarity search engine
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Sentence Transformers** - Generate embeddings (all-MiniLM-L6-v2)
- **Docker** - Containerization

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Docker and Docker Compose
- pip (Python package manager)

### Installation

1. **Clone or create the project directory**

```bash
mkdir tool-management-api
cd tool-management-api
```

2. **Create all necessary files**

Place the following files in your project directory:
- `main.py` - FastAPI application
- `requirements.txt` - Python dependencies
- `docker-compose.yml` - Docker services configuration
- `.env` - Environment variables
- `README.md` - This file

3. **Start Docker containers** (PostgreSQL & Qdrant)

```bash
docker-compose up -d
```

Wait for containers to be healthy (about 10-15 seconds):

```bash
docker-compose ps
```

You should see both services running:
```
NAME                IMAGE                    STATUS
tools_postgres      postgres:15-alpine       Up (healthy)
tools_qdrant        qdrant/qdrant:latest     Up
```

4. **Create Python virtual environment**

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

5. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

6. **Run the FastAPI application**

```bash
python main.py
```

The API will be available at: **http://localhost:8000**

## 📚 API Documentation

Once running, access the interactive API documentation at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### Tool Management

#### 1. Create Tool
```http
POST /tools
Content-Type: application/json

{
  "tool_name": "PostgreSQL",
  "description": "A powerful, open-source relational database system",
  "tags": ["database", "sql", "relational"],
  "metadata": {
    "version": "15",
    "license": "PostgreSQL License"
  }
}
```

#### 2. Get All Tools
```http
GET /tools?skip=0&limit=100
```

#### 3. Get Tool by ID
```http
GET /tools/{tool_id}
```

#### 4. Update Tool
```http
PUT /tools/{tool_id}
Content-Type: application/json

{
  "description": "Updated description",
  "tags": ["updated", "tags"]
}
```

#### 5. Delete Tool
```http
DELETE /tools/{tool_id}
```

### Semantic Search

#### 6. Search Tools
```http
POST /search
Content-Type: application/json

{
  "query": "tools for data analysis and machine learning",
  "limit": 5
}
```

**Response:**
```json
[
  {
    "id": 1,
    "tool_name": "Pandas",
    "description": "Data analysis library",
    "tags": ["python", "data-analysis"],
    "metadata": {},
    "similarity_score": 0.87
  }
]
```

#### 7. Get Search History
```http
GET /search-history?skip=0&limit=50
```

### Health Check

#### 8. Health Check
```http
GET /health
```

## 💡 Usage Examples

### Example 1: Adding Multiple Tools

```bash
# Add Python tool
curl -X POST "http://localhost:8000/tools" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "Python",
    "description": "High-level programming language for general-purpose programming with extensive libraries for data science, web development, and automation",
    "tags": ["programming", "data-science", "web-development"],
    "metadata": {"version": "3.11", "type": "language"}
  }'

# Add Pandas tool
curl -X POST "http://localhost:8000/tools" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "Pandas",
    "description": "Powerful data analysis and manipulation library for Python, providing data structures like DataFrame for handling structured data",
    "tags": ["python", "data-analysis", "dataframe"],
    "metadata": {"version": "2.0", "type": "library"}
  }'

# Add TensorFlow tool
curl -X POST "http://localhost:8000/tools" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "TensorFlow",
    "description": "Open-source machine learning framework for deep learning and neural networks developed by Google",
    "tags": ["machine-learning", "deep-learning", "neural-networks"],
    "metadata": {"version": "2.13", "type": "framework"}
  }'

# Add Docker tool
curl -X POST "http://localhost:8000/tools" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "Docker",
    "description": "Platform for developing, shipping, and running applications in containers",
    "tags": ["containerization", "devops", "deployment"],
    "metadata": {"version": "24.0", "type": "platform"}
  }'
```

### Example 2: Semantic Search

```bash
# Search for data analysis tools
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "I need tools for analyzing large datasets and building statistical models",
    "limit": 3
  }'

# Search for machine learning tools
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "deep learning framework for neural networks",
    "limit": 5
  }'
```

### Example 3: Update and Delete

```bash
# Update a tool (ID = 1)
curl -X PUT "http://localhost:8000/tools/1" \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Python is a versatile high-level programming language",
    "tags": ["programming", "scripting", "versatile"]
  }'

# Delete a tool (ID = 1)
curl -X DELETE "http://localhost:8000/tools/1"
```

## 🔧 Configuration

### Environment Variables

Edit `.env` file to configure:

```bash
# PostgreSQL
DATABASE_URL=postgresql://tooluser:toolpass@localhost:5432/toolsdb

# Qdrant
QDRANT_HOST=localhost
QDRANT_PORT=6333

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Database Ports

- **PostgreSQL**: 5432
- **Qdrant REST API**: 6333
- **Qdrant gRPC**: 6334
- **FastAPI**: 8000

## 🧪 Testing the API

### Using Python requests

```python
import requests

# Create a tool
response = requests.post(
    "http://localhost:8000/tools",
    json={
        "tool_name": "FastAPI",
        "description": "Modern Python web framework for building APIs",
        "tags": ["python", "web", "api"],
        "metadata": {"version": "0.109"}
    }
)
print(response.json())

# Search for tools
search_response = requests.post(
    "http://localhost:8000/search",
    json={"query": "web development framework", "limit": 5}
)
print(search_response.json())
```

### Using the Interactive Docs

1. Open http://localhost:8000/docs
2. Click "Try it out" on any endpoint
3. Fill in the parameters
4. Click "Execute"

## 🗄️ Database Schema

### Tools Table (PostgreSQL)

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| tool_name | VARCHAR(255) | Tool name |
| description | TEXT | Tool description |
| tags | JSON | Array of tags |
| metadata | JSON | Additional metadata |
| created_at | TIMESTAMP | Creation timestamp |
| updated_at | TIMESTAMP | Last update timestamp |

### Search History Table (PostgreSQL)

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary key |
| query | TEXT | Search query |
| results | JSON | Search results |
| search_datetime | TIMESTAMP | Search timestamp |

### Qdrant Collection

- **Collection Name**: `tools`
- **Vector Size**: 384 (all-MiniLM-L6-v2)
- **Distance**: Cosine similarity
- **Payload**: tool_name, description, tags

## 🛑 Stopping the Services

```bash
# Stop FastAPI (Ctrl+C in the terminal)

# Stop Docker containers
docker-compose down

# Stop and remove volumes (deletes all data)
docker-compose down -v
```

## 🐛 Troubleshooting

### Issue: "Connection refused" to PostgreSQL

**Solution**: Wait for PostgreSQL to be fully ready
```bash
docker-compose ps
# Wait until status shows "healthy"
```

### Issue: "Collection not found" in Qdrant

**Solution**: The collection is automatically created on first run. Restart the FastAPI app:
```bash
python main.py
```

### Issue: Port already in use

**Solution**: Change ports in `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # Changed from 5432
```

And update `.env`:
```bash
DATABASE_URL=postgresql://tooluser:toolpass@localhost:5433/toolsdb
```

### Issue: Slow first search

**Solution**: First embedding generation downloads the model (~80MB). Subsequent searches will be faster.

## 📊 Performance Notes

- **Embedding Model**: all-MiniLM-L6-v2 (384 dimensions, ~80MB)
- **First run**: Downloads model automatically (~30 seconds)
- **Semantic search**: ~50-200ms per query
- **Vector insertion**: ~100-300ms per tool

## 🔒 Security Considerations

For production use:

1. **Change database credentials** in `docker-compose.yml`
2. **Use environment variables** for secrets
3. **Add authentication** (JWT, OAuth2)
4. **Enable HTTPS** with reverse proxy (nginx, Caddy)
5. **Implement rate limiting**
6. **Add input validation and sanitization**

## 📈 Scaling

For high-traffic scenarios:

1. Use connection pooling for PostgreSQL
2. Deploy Qdrant cluster for distributed search
3. Add Redis for caching
4. Use async database operations
5. Deploy with Kubernetes or Docker Swarm

## 🤝 Contributing

This is a technical assessment project. For production use, consider:

- Adding authentication and authorization
- Implementing pagination for all list endpoints
- Adding comprehensive error handling
- Writing unit and integration tests
- Setting up CI/CD pipeline
- Adding monitoring and logging

## 📝 License

This project is created for technical assessment purposes.

## 🆘 Support

For issues or questions:
1. Check the troubleshooting section
2. Review Docker logs: `docker-compose logs`
3. Check FastAPI logs in the terminal

---

**Built with ❤️ using FastAPI, PostgreSQL, and Qdrant**