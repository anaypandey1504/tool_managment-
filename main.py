from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from fastembed import TextEmbedding
import uuid
import os

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://tooluser:toolpass@localhost:5432/toolsdb")
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))

# SQLAlchemy Setup
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Initialize FastAPI
app = FastAPI(title="Tool Management & Semantic Search API", version="1.0.0")

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize FastEmbed for embeddings
from fastembed import TextEmbedding
embedding_model = TextEmbedding()
VECTOR_SIZE = 384  # Dimension of default FastEmbed model

# Initialize Qdrant Client
qdrant_client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

# SQLAlchemy Models
class ToolModel(Base):
    __tablename__ = "tools"
    
    id = Column(Integer, primary_key=True, index=True)
    tool_name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=False)
    tags = Column(JSON, nullable=True)
    tool_metadata = Column(JSON, nullable=True)  # Renamed from 'metadata' (reserved in SQLAlchemy)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SearchHistoryModel(Base):
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True, index=True)
    query = Column(Text, nullable=False)
    results = Column(JSON, nullable=True)
    search_datetime = Column(DateTime, default=datetime.utcnow)

# Pydantic Schemas
class ToolCreate(BaseModel):
    tool_name: str = Field(..., description="Name of the tool")
    description: str = Field(..., description="Description of the tool")
    tags: Optional[List[str]] = Field(default=[], description="Tags associated with the tool")
    metadata: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")

class ToolUpdate(BaseModel):
    tool_name: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None

class ToolResponse(BaseModel):
    id: int
    tool_name: str
    description: str
    tags: Optional[List[str]]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        
    @classmethod
    def from_orm(cls, obj):
        return cls(
            id=obj.id,
            tool_name=obj.tool_name,
            description=obj.description,
            tags=obj.tags,
            metadata=obj.tool_metadata,  # Map tool_metadata to metadata
            created_at=obj.created_at,
            updated_at=obj.updated_at
        )

class SearchQuery(BaseModel):
    query: str = Field(..., description="Search query for semantic search")
    limit: Optional[int] = Field(default=5, description="Number of results to return")

class SearchResult(BaseModel):
    id: int
    tool_name: str
    description: str
    tags: Optional[List[str]]
    metadata: Optional[Dict[str, Any]]
    similarity_score: float

class SearchHistoryResponse(BaseModel):
    id: int
    query: str
    results: Optional[List[Dict[str, Any]]]
    search_datetime: datetime
    
    class Config:
        from_attributes = True

# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize Database and Qdrant Collection
@app.on_event("startup")
async def startup_event():
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create Qdrant collection if not exists
    try:
        collections = qdrant_client.get_collections().collections
        collection_names = [collection.name for collection in collections]
        
        if "tools" not in collection_names:
            qdrant_client.create_collection(
                collection_name="tools",
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE)
            )
            print("✅ Created new Qdrant collection 'tools'")
        else:
            print("✅ Qdrant collection 'tools' already exists")
    except Exception as e:
        print(f"⚠️  Warning setting up Qdrant: {str(e)}")
    
    print("✅ Database and Qdrant initialized successfully!")

# Helper Functions
def generate_embedding(text: str) -> List[float]:
    """Generate embedding for text using FastEmbed"""
    embeddings = list(embedding_model.embed([text]))
    return embeddings[0].tolist()

def store_in_qdrant(tool_id: int, tool_name: str, description: str, tags: List[str]):
    """Store tool embedding in Qdrant"""
    # Combine name, description, and tags for better semantic search
    text_to_embed = f"{tool_name}. {description}. Tags: {', '.join(tags or [])}"
    embedding = generate_embedding(text_to_embed)
    
    qdrant_client.upsert(
        collection_name="tools",
        points=[
            PointStruct(
                id=tool_id,
                vector=embedding,
                payload={
                    "tool_name": tool_name,
                    "description": description,
                    "tags": tags or []
                }
            )
        ]
    )

def delete_from_qdrant(tool_id: int):
    """Delete tool from Qdrant"""
    qdrant_client.delete(
        collection_name="tools",
        points_selector=[tool_id]
    )

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Tool Management & Semantic Search API",
        "version": "1.0.0",
        "endpoints": {
            "POST /tools": "Create a new tool",
            "GET /tools": "Get all tools",
            "GET /tools/{id}": "Get tool by ID",
            "PUT /tools/{id}": "Update tool",
            "DELETE /tools/{id}": "Delete tool",
            "POST /search": "Semantic search for tools",
            "GET /search-history": "Get search history"
        }
    }

@app.post("/tools", response_model=ToolResponse, status_code=201)
async def create_tool(tool: ToolCreate, db: Session = Depends(get_db)):
    """Insert a new tool into PostgreSQL and Qdrant"""
    try:
        # Create tool in PostgreSQL
        db_tool = ToolModel(
            tool_name=tool.tool_name,
            description=tool.description,
            tags=tool.tags,
            tool_metadata=tool.metadata
        )
        db.add(db_tool)
        db.commit()
        db.refresh(db_tool)
        
        # Store in Qdrant
        store_in_qdrant(
            tool_id=db_tool.id,
            tool_name=db_tool.tool_name,
            description=db_tool.description,
            tags=db_tool.tags or []
        )
        
        return ToolResponse.from_orm(db_tool)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating tool: {str(e)}")

@app.get("/tools", response_model=List[ToolResponse])
async def get_all_tools(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all tools from database"""
    tools = db.query(ToolModel).offset(skip).limit(limit).all()
    return [ToolResponse.from_orm(tool) for tool in tools]

@app.get("/tools/{tool_id}", response_model=ToolResponse)
async def get_tool(tool_id: int, db: Session = Depends(get_db)):
    """Get a specific tool by ID"""
    tool = db.query(ToolModel).filter(ToolModel.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    return ToolResponse.from_orm(tool)

@app.put("/tools/{tool_id}", response_model=ToolResponse)
async def update_tool(tool_id: int, tool_update: ToolUpdate, db: Session = Depends(get_db)):
    """Update an existing tool"""
    tool = db.query(ToolModel).filter(ToolModel.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    try:
        # Update fields if provided
        if tool_update.tool_name is not None:
            tool.tool_name = tool_update.tool_name
        if tool_update.description is not None:
            tool.description = tool_update.description
        if tool_update.tags is not None:
            tool.tags = tool_update.tags
        if tool_update.metadata is not None:
            tool.tool_metadata = tool_update.metadata
        
        tool.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(tool)
        
        # Update in Qdrant
        store_in_qdrant(
            tool_id=tool.id,
            tool_name=tool.tool_name,
            description=tool.description,
            tags=tool.tags or []
        )
        
        return ToolResponse.from_orm(tool)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error updating tool: {str(e)}")

@app.delete("/tools/{tool_id}")
async def delete_tool(tool_id: int, db: Session = Depends(get_db)):
    """Delete a tool from both databases"""
    tool = db.query(ToolModel).filter(ToolModel.id == tool_id).first()
    if not tool:
        raise HTTPException(status_code=404, detail="Tool not found")
    
    try:
        # Delete from Qdrant
        delete_from_qdrant(tool_id)
        
        # Delete from PostgreSQL
        db.delete(tool)
        db.commit()
        
        return {"message": f"Tool {tool_id} deleted successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting tool: {str(e)}")

@app.post("/search", response_model=List[SearchResult])
async def semantic_search(search: SearchQuery, db: Session = Depends(get_db)):
    """Perform semantic search on tools"""
    try:
        # Generate embedding for query
        query_embedding = generate_embedding(search.query)
        
        # Search in Qdrant
        search_results = qdrant_client.search(
            collection_name="tools",
            query_vector=query_embedding,
            limit=search.limit
        )
        
        # Format results
        results = []
        for result in search_results:
            tool = db.query(ToolModel).filter(ToolModel.id == result.id).first()
            if tool:
                results.append(SearchResult(
                    id=tool.id,
                    tool_name=tool.tool_name,
                    description=tool.description,
                    tags=tool.tags,
                    metadata=tool.tool_metadata,  # Map tool_metadata to metadata
                    similarity_score=result.score
                ))
        
        # Store search history
        search_history = SearchHistoryModel(
            query=search.query,
            results=[{
                "id": r.id,
                "tool_name": r.tool_name,
                "similarity_score": r.similarity_score
            } for r in results]
        )
        db.add(search_history)
        db.commit()
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error performing search: {str(e)}")

@app.get("/search-history", response_model=List[SearchHistoryResponse])
async def get_search_history(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    """Get search history"""
    history = db.query(SearchHistoryModel).order_by(
        SearchHistoryModel.search_datetime.desc()
    ).offset(skip).limit(limit).all()
    return history

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)