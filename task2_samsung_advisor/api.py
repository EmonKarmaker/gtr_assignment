from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, List
import uvicorn
from task2_agents import DataExtractorAgent, ReviewGeneratorAgent, RAGModule

# Initialize FastAPI app
app = FastAPI(
    title="Samsung Phone Advisor API",
    description="AI-powered Samsung phone recommendation system",
    version="1.0.0"
)

# Database configuration
DB_CONFIG = {
    'dbname': 'samsung_phones',
    'user': 'postgres',
    'password': 'postgres',
    'host': 'localhost',
    'port': '5432'
}

# Initialize agents
data_extractor = DataExtractorAgent(DB_CONFIG)
review_generator = ReviewGeneratorAgent()
rag_module = RAGModule(data_extractor)


class QuestionRequest(BaseModel):
    """Request model for questions."""
    question: str


class AnswerResponse(BaseModel):
    """Response model for answers."""
    answer: str
    phones_found: int
    query_type: str


@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup."""
    data_extractor.connect()
    print("✓ API Server started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Close connections on shutdown."""
    data_extractor.close()
    print("✓ API Server shut down")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Samsung Phone Advisor API",
        "endpoints": {
            "/ask": "POST - Ask questions about Samsung phones",
            "/phones": "GET - List all phones",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "Samsung Phone Advisor"}


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Main endpoint for asking questions about Samsung phones.
    
    Examples:
    - "What are the specs of Samsung Galaxy S23 Ultra?"
    - "Compare Galaxy S23 Ultra and S22 Ultra"
    - "Which Samsung phone has the best battery under $1000?"
    """
    try:
        query = request.question.strip()
        
        if not query:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")
        
        # Step 1: RAG Module - Retrieve relevant phones
        phones = rag_module.retrieve(query)
        
        if not phones:
            return AnswerResponse(
                answer="I couldn't find any Samsung phones matching your query. Please try rephrasing your question.",
                phones_found=0,
                query_type="no_results"
            )
        
        # Determine query type
        query_lower = query.lower()
        
        if 'compare' in query_lower:
            query_type = "comparison"
            # Step 2: Multi-Agent System - Generate comparison
            answer = review_generator.compare_phones(phones[0], phones[1] if len(phones) > 1 else phones[0])
            
        elif 'specs' in query_lower or 'specifications' in query_lower or 'what are' in query_lower:
            query_type = "specifications"
            # RAG factual answer + Agent enhancement
            factual = rag_module.generate_factual_answer(phones, query)
            summary = review_generator.generate_specs_summary(phones[0])
            answer = f"{factual}\n\nSummary: {summary}"
            
        elif 'best' in query_lower or 'recommend' in query_lower or 'which' in query_lower:
            query_type = "recommendation"
            # Multi-Agent System - Generate recommendation
            answer = review_generator.generate_recommendation(phones, query)
            
        else:
            query_type = "general"
            # Default: provide factual info + summary
            factual = rag_module.generate_factual_answer(phones, query)
            if len(phones) == 1:
                summary = review_generator.generate_specs_summary(phones[0])
                answer = f"{factual}\n\nSummary: {summary}"
            else:
                answer = factual
        
        print(f"\nAnswer generated successfully")
        print(f"Phones found: {len(phones)}")
        print(f"Query type: {query_type}")
        
        return AnswerResponse(
            answer=answer,
            phones_found=len(phones),
            query_type=query_type
        )
        
    except Exception as e:
        print(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.get("/phones")
async def list_phones():
    """List all available Samsung phones in the database."""
    try:
        query = "SELECT model_name, release_date, price FROM samsung_phones ORDER BY model_name;"
        data_extractor.cursor.execute(query)
        results = data_extractor.cursor.fetchall()
        
        phones = []
        for row in results:
            phones.append({
                "model_name": row[0],
                "release_date": row[1],
                "price": row[2]
            })
        
        return {
            "total_phones": len(phones),
            "phones": phones
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching phones: {str(e)}")


@app.get("/phones/{model_name}")
async def get_phone_details(model_name: str):
    """Get detailed specifications for a specific phone."""
    try:
        query = "SELECT * FROM samsung_phones WHERE model_name ILIKE %s;"
        data_extractor.cursor.execute(query, (f'%{model_name}%',))
        
        columns = [desc[0] for desc in data_extractor.cursor.description]
        result = data_extractor.cursor.fetchone()
        
        if not result:
            raise HTTPException(status_code=404, detail=f"Phone '{model_name}' not found")
        
        phone = dict(zip(columns, result))
        return phone
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching phone: {str(e)}")


if __name__ == "__main__":
    print("=" * 60)
    print("Starting Samsung Phone Advisor API Server")
    print("=" * 60)
    print("API Documentation: http://localhost:8000/docs")
    print("=" * 60)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)