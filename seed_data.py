"""
Seed script to populate the database with sample tools
Run this after starting the FastAPI application
"""

import requests
import json
import time

API_URL = "http://localhost:8000"

# Sample tools data
SAMPLE_TOOLS = [
    {
        "tool_name": "Python",
        "description": "High-level programming language known for its simplicity and versatility. Widely used in data science, web development, automation, and machine learning with a rich ecosystem of libraries.",
        "tags": ["programming", "data-science", "web-development", "scripting"],
        "metadata": {"version": "3.11", "type": "language", "license": "PSF"}
    },
    {
        "tool_name": "Pandas",
        "description": "Powerful data manipulation and analysis library for Python providing DataFrame structures for handling structured data with SQL-like operations.",
        "tags": ["python", "data-analysis", "dataframe", "csv"],
        "metadata": {"version": "2.0", "type": "library"}
    },
    {
        "tool_name": "TensorFlow",
        "description": "Open-source machine learning framework developed by Google for building and training neural networks and deep learning models at scale.",
        "tags": ["machine-learning", "deep-learning", "neural-networks", "ai"],
        "metadata": {"version": "2.13", "type": "framework", "company": "Google"}
    },
    {
        "tool_name": "PyTorch",
        "description": "Machine learning framework that provides tensor computation and deep neural networks built on a tape-based autograd system, popular in research.",
        "tags": ["machine-learning", "deep-learning", "neural-networks", "research"],
        "metadata": {"version": "2.0", "type": "framework", "company": "Meta"}
    },
    {
        "tool_name": "Docker",
        "description": "Platform for developing, shipping, and running applications in lightweight containers that package software with all dependencies.",
        "tags": ["containerization", "devops", "deployment", "microservices"],
        "metadata": {"version": "24.0", "type": "platform"}
    },
    {
        "tool_name": "PostgreSQL",
        "description": "Advanced open-source relational database system known for reliability, robustness, and performance with strong ACID compliance.",
        "tags": ["database", "sql", "relational", "acid"],
        "metadata": {"version": "15", "type": "database", "license": "PostgreSQL"}
    },
    {
        "tool_name": "FastAPI",
        "description": "Modern, fast Python web framework for building APIs with automatic OpenAPI documentation and built-in data validation.",
        "tags": ["python", "web", "api", "rest"],
        "metadata": {"version": "0.109", "type": "framework"}
    },
    {
        "tool_name": "Scikit-learn",
        "description": "Machine learning library for Python featuring classification, regression, clustering algorithms, and model selection tools.",
        "tags": ["machine-learning", "python", "classification", "regression"],
        "metadata": {"version": "1.3", "type": "library"}
    },
    {
        "tool_name": "NumPy",
        "description": "Fundamental package for scientific computing in Python providing multidimensional array objects and mathematical functions.",
        "tags": ["python", "scientific-computing", "arrays", "mathematics"],
        "metadata": {"version": "1.26", "type": "library"}
    },
    {
        "tool_name": "Jupyter Notebook",
        "description": "Web-based interactive development environment for creating and sharing documents containing live code, equations, and visualizations.",
        "tags": ["python", "data-science", "interactive", "visualization"],
        "metadata": {"version": "7.0", "type": "tool"}
    },
    {
        "tool_name": "Kubernetes",
        "description": "Open-source container orchestration platform for automating deployment, scaling, and management of containerized applications.",
        "tags": ["containers", "orchestration", "devops", "cloud"],
        "metadata": {"version": "1.28", "type": "platform"}
    },
    {
        "tool_name": "Redis",
        "description": "In-memory data structure store used as database, cache, message broker, and streaming engine with exceptional performance.",
        "tags": ["database", "cache", "nosql", "in-memory"],
        "metadata": {"version": "7.2", "type": "database"}
    },
    {
        "tool_name": "Apache Spark",
        "description": "Unified analytics engine for large-scale data processing with built-in modules for streaming, SQL, machine learning, and graph processing.",
        "tags": ["big-data", "distributed-computing", "data-processing", "analytics"],
        "metadata": {"version": "3.5", "type": "framework"}
    },
    {
        "tool_name": "Git",
        "description": "Distributed version control system for tracking changes in source code during software development with powerful branching capabilities.",
        "tags": ["version-control", "devops", "collaboration"],
        "metadata": {"version": "2.42", "type": "tool"}
    },
    {
        "tool_name": "Matplotlib",
        "description": "Comprehensive library for creating static, animated, and interactive visualizations in Python with MATLAB-like interface.",
        "tags": ["python", "visualization", "plotting", "data-science"],
        "metadata": {"version": "3.8", "type": "library"}
    }
]

def check_api_health():
    """Check if the API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def create_tool(tool_data):
    """Create a single tool"""
    try:
        response = requests.post(
            f"{API_URL}/tools",
            json=tool_data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 201:
            result = response.json()
            print(f"✅ Created: {result['tool_name']} (ID: {result['id']})")
            return True
        else:
            print(f"❌ Failed to create {tool_data['tool_name']}: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error creating {tool_data['tool_name']}: {str(e)}")
        return False

def test_semantic_search():
    """Test semantic search with sample queries"""
    print("\n" + "="*60)
    print("Testing Semantic Search")
    print("="*60)
    
    test_queries = [
        "tools for data analysis and statistics",
        "machine learning frameworks for neural networks",
        "database systems for storing data",
        "containerization and deployment tools",
        "Python libraries for scientific computing"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Query: '{query}'")
        try:
            response = requests.post(
                f"{API_URL}/search",
                json={"query": query, "limit": 3}
            )
            if response.status_code == 200:
                results = response.json()
                print(f"   Found {len(results)} results:")
                for i, result in enumerate(results, 1):
                    score = result['similarity_score']
                    print(f"   {i}. {result['tool_name']} (similarity: {score:.3f})")
            else:
                print(f"   ❌ Search failed: {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
        
        time.sleep(0.5)  # Small delay between searches

def main():
    print("="*60)
    print("Tool Management API - Data Seeding Script")
    print("="*60)
    
    # Check API health
    print("\n🔍 Checking API status...")
    if not check_api_health():
        print("❌ API is not running!")
        print("   Please start the API first:")
        print("   python main.py")
        return
    
    print("✅ API is running!")
    
    # Create tools
    print(f"\n📝 Creating {len(SAMPLE_TOOLS)} sample tools...")
    print("-" * 60)
    
    success_count = 0
    for tool in SAMPLE_TOOLS:
        if create_tool(tool):
            success_count += 1
        time.sleep(0.2)  # Small delay to avoid overwhelming the API
    
    print("-" * 60)
    print(f"\n✨ Successfully created {success_count}/{len(SAMPLE_TOOLS)} tools!")
    
    # Test semantic search
    test_semantic_search()
    
    # Show API endpoints
    print("\n" + "="*60)
    print("🎉 Seeding Complete!")
    print("="*60)
    print("\n📚 You can now:")
    print(f"   • View all tools: GET {API_URL}/tools")
    print(f"   • Search tools: POST {API_URL}/search")
    print(f"   • View API docs: {API_URL}/docs")
    print(f"   • View search history: GET {API_URL}/search-history")
    print("\n" + "="*60)

if __name__ == "__main__":
    main()