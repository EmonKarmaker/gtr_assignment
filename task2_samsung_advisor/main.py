"""
Samsung Phone Advisor - Main FastAPI Application
A unified RAG + Multi-Agent system for Samsung smartphone recommendations.

Author: Emon
"""

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Optional, List
import os
import sys
from dotenv import load_dotenv

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.connection import get_db, engine, init_db
from database.models import Base, SamsungPhone
from agents.data_extractor import DataExtractorAgent
from agents.review_generator import ReviewGeneratorAgent
from rag.retriever import PhoneRetriever
from scraper.gsmarena_scraper import insert_sample_data

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Samsung Phone Advisor",
    description="""
    A smart assistant for Samsung smartphone recommendations.
    
    Features:
    - **RAG Module**: Retrieves structured specifications from PostgreSQL
    - **Multi-Agent System**: Data Extractor + Review Generator agents
    - **Natural Language Queries**: Ask questions naturally
    
    Example queries:
    - "What are the specs of Samsung Galaxy S23 Ultra?"
    - "Compare Galaxy S23 Ultra and S22 Ultra for photography"
    - "Which Samsung phone has the best battery under $1000?"
    """,
    version="1.0.0",
    contact={
        "name": "Emon",
        "email": "emon@example.com"
    }
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============== Pydantic Models ==============

class QuestionRequest(BaseModel):
    """Request model for the /ask endpoint."""
    question: str = Field(
        ...,
        description="Natural language question about Samsung phones",
        min_length=1,
        max_length=500,
        examples=["What are the specs of Samsung Galaxy S23 Ultra?"]
    )


class AnswerResponse(BaseModel):
    """Response model for the /ask endpoint."""
    answer: str = Field(..., description="Natural language answer")
    phones_found: Optional[int] = Field(None, description="Number of relevant phones found")
    query_type: Optional[str] = Field(None, description="Detected query type")


class PhoneResponse(BaseModel):
    """Response model for phone data."""
    id: Optional[int] = None
    model_name: str
    release_date: Optional[str] = None
    display: Optional[str] = None
    display_size: Optional[str] = None
    display_type: Optional[str] = None
    battery: Optional[str] = None
    battery_capacity: Optional[int] = None
    camera: Optional[str] = None
    main_camera_mp: Optional[int] = None
    ram: Optional[str] = None
    ram_gb: Optional[int] = None
    storage: Optional[str] = None
    storage_gb: Optional[int] = None
    price: Optional[float] = None
    price_range: Optional[str] = None
    chipset: Optional[str] = None


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    service: str
    database: str
    phones_count: int


# ============== Main Endpoint ==============

@app.post("/ask", response_model=AnswerResponse, tags=["Main"])
async def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db)
):
    """
    Unified endpoint that handles all types of questions.
    
    Supports:
    - Specification queries
    - Comparisons between phones
    - Recommendations based on criteria
    - General questions about Samsung phones
    
    Examples:
    - {"question": "What are the specs of Samsung Galaxy S23 Ultra?"}
    - {"question": "Compare Galaxy S23 Ultra and S22 Ultra"}
    - {"question": "Which Samsung phone has the best battery under $1000?"}
    """
    question = request.question.strip()
    
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Initialize agents
    data_extractor = DataExtractorAgent(db)
    review_generator = ReviewGeneratorAgent()
    
    # Step 1: Extract relevant data using RAG
    extracted_data = data_extractor.extract_data(question)
    intent = extracted_data["intent"]
    
    # Step 2: Generate response based on intent
    answer = ""
    phones_found = 0
    
    if intent["type"] == "specs" and extracted_data["phones_data"]:
        # Specs query - return detailed specifications
        phone = extracted_data["phones_data"][0]
        answer = review_generator.generate_specs_response(phone)
        phones_found = len(extracted_data["phones_data"])
    
    elif intent["type"] == "comparison" and len(extracted_data["phones_data"]) >= 2:
        # Comparison query
        phone1, phone2 = extracted_data["phones_data"][:2]
        focus = intent.get("category")
        answer = review_generator.generate_comparison(phone1, phone2, focus)
        phones_found = 2
    
    elif intent["type"] == "recommendation":
        # Recommendation query
        answer = review_generator.generate_recommendation(
            best_phone=extracted_data.get("best_match"),
            alternatives=extracted_data.get("all_matches", []),
            category=intent.get("category"),
            max_price=intent["criteria"].get("max_price")
        )
        phones_found = 1 if extracted_data.get("best_match") else len(extracted_data.get("all_matches", []))
    
    elif intent["type"] == "list":
        # List all phones
        phones = extracted_data.get("all_matches", [])
        phone_names = [p["model_name"] for p in phones]
        answer = f"**Available Samsung Phones ({len(phones)} models):**\n\n"
        
        # Group by price range
        flagship = [p for p in phones if p.get("price_range") == "flagship"]
        midrange = [p for p in phones if p.get("price_range") == "mid-range"]
        budget = [p for p in phones if p.get("price_range") == "budget"]
        
        if flagship:
            answer += "**Flagship:**\n" + "\n".join(f"- {p['model_name']} (${p.get('price', 'N/A')})" for p in flagship[:5]) + "\n\n"
        if midrange:
            answer += "**Mid-Range:**\n" + "\n".join(f"- {p['model_name']} (${p.get('price', 'N/A')})" for p in midrange[:5]) + "\n\n"
        if budget:
            answer += "**Budget:**\n" + "\n".join(f"- {p['model_name']} (${p.get('price', 'N/A')})" for p in budget[:5])
        
        phones_found = len(phones)
    
    else:
        # General query or fallback
        if extracted_data["phones_data"]:
            phone = extracted_data["phones_data"][0]
            answer = review_generator.generate_specs_response(phone)
            phones_found = len(extracted_data["phones_data"])
        elif extracted_data["all_matches"]:
            phones = extracted_data["all_matches"]
            answer = f"I found {len(phones)} relevant phones. "
            answer += "Top matches: " + ", ".join(p["model_name"] for p in phones[:3])
            answer += ". Please ask about a specific model for more details."
            phones_found = len(phones)
        else:
            answer = "I couldn't find any phones matching your query. Please try asking about a specific Samsung Galaxy model (e.g., 'What are the specs of Galaxy S24 Ultra?')."
            phones_found = 0
    
    return AnswerResponse(
        answer=answer,
        phones_found=phones_found,
        query_type=intent["type"]
    )


# ============== Phone Endpoints ==============

@app.get("/phones", response_model=List[PhoneResponse], tags=["Phones"])
async def list_phones(
    db: Session = Depends(get_db),
    limit: int = Query(default=20, ge=1, le=100),
    price_range: Optional[str] = Query(default=None, description="Filter by price range: budget, mid-range, flagship")
):
    """List all available Samsung phones in the database."""
    query = db.query(SamsungPhone)
    
    if price_range:
        query = query.filter(SamsungPhone.price_range == price_range)
    
    phones = query.order_by(SamsungPhone.price.desc()).limit(limit).all()
    return [PhoneResponse(**p.to_dict()) for p in phones]


@app.get("/phones/{model_name}", response_model=PhoneResponse, tags=["Phones"])
async def get_phone(
    model_name: str,
    db: Session = Depends(get_db)
):
    """Get specifications for a specific phone model."""
    retriever = PhoneRetriever(db)
    phone = retriever.get_phone_by_exact_name(model_name)
    
    if not phone:
        raise HTTPException(
            status_code=404,
            detail=f"Phone '{model_name}' not found. Try searching with partial name like 'S24 Ultra'."
        )
    
    return PhoneResponse(**phone.to_dict())


@app.get("/phones/search/{query}", response_model=List[PhoneResponse], tags=["Phones"])
async def search_phones(
    query: str,
    db: Session = Depends(get_db),
    limit: int = Query(default=5, ge=1, le=20)
):
    """Search phones by name."""
    retriever = PhoneRetriever(db)
    phones = retriever.search_by_name(query, limit=limit)
    
    if not phones:
        raise HTTPException(
            status_code=404,
            detail=f"No phones found matching '{query}'"
        )
    
    return [PhoneResponse(**p.to_dict()) for p in phones]


# ============== Utility Endpoints ==============

@app.post("/seed-data", tags=["Utility"])
async def seed_database():
    """Seed the database with sample Samsung phone data."""
    try:
        count = insert_sample_data()
        return {
            "message": "Database seeded successfully",
            "phones_added": count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health", response_model=HealthResponse, tags=["Utility"])
async def health_check(db: Session = Depends(get_db)):
    """Health check endpoint."""
    try:
        count = db.query(SamsungPhone).count()
        db_status = "connected"
    except Exception as e:
        count = 0
        db_status = f"error: {str(e)}"
    
    return HealthResponse(
        status="healthy",
        service="Samsung Phone Advisor",
        database=db_status,
        phones_count=count
    )


@app.get("/", tags=["Utility"])
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Samsung Phone Advisor API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "ask": "POST /ask - Ask natural language questions",
            "phones": "GET /phones - List all phones",
            "search": "GET /phones/search/{query} - Search phones",
            "health": "GET /health - Health check"
        }
    }


# ============== Startup Event ==============

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    print("\n" + "=" * 50)
    print("🚀 Starting Samsung Phone Advisor API")
    print("=" * 50)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    print("✓ Database tables created")
    
    # Check if data exists
    db = next(get_db())
    count = db.query(SamsungPhone).count()
    
    if count == 0:
        print("📱 No phone data found. Seeding database...")
        insert_sample_data()
    else:
        print(f"✓ Database contains {count} phones")
    
    print("=" * 50)
    print("✅ API Ready! Visit /docs for documentation")
    print("=" * 50 + "\n")


# ============== Run Application ==============

if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=True
    )
