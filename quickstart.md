# ⚡ Quick Start Guide

Get the Tool Management & Semantic Search API running in **5 minutes**!

## 📋 Prerequisites

- Docker & Docker Compose installed
- Python 3.9+ installed
- Terminal/Command Prompt access

## 🚀 3-Step Setup

### Step 1: Start Databases

```bash
docker-compose up -d
```

Wait ~10 seconds for PostgreSQL to be ready.

### Step 2: Install Python Dependencies

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Start API

```bash
python main.py
```

✅ **Done!** API is running at http://localhost:8000

## 🎯 Quick Test

### Add a Tool
```bash
curl -X POST "http://localhost:8000/tools" \
  -H "Content-Type: application/json" \
  -d '{
    "tool_name": "Python",
    "description": "High-level programming language",
    "tags": ["programming", "scripting"]
  }'
```

### Search for Tools
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "programming language",
    "limit": 5
  }'
```

## 📚 Access Documentation

Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🌱 Add Sample Data (Optional)

In a new terminal:
```bash
python seed_data.py
```

This adds 15 sample tools and tests semantic search.

## 🛑 Stop Services

```bash
# Stop FastAPI: Ctrl+C in terminal
# Stop Docker:
docker-compose down
```

## 📖 Need More Help?

See the full [README.md](README.md) for:
- Detailed API documentation
- Troubleshooting guide
- Advanced configuration
- Production deployment tips

---

**That's it! You're ready to build with semantic search! 🎉**