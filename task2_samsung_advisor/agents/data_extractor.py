"""
Data Extractor Agent (Agent 1)
Pulls relevant phone data from PostgreSQL based on the query.
"""

from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.models import SamsungPhone
from rag.retriever import PhoneRetriever


class DataExtractorAgent:
    """Agent 1: Extracts relevant phone data from PostgreSQL based on query."""
    
    def __init__(self, db: Session):
        self.db = db
        self.retriever = PhoneRetriever(db)
    
    def parse_query_intent(self, query: str) -> Dict[str, Any]:
        """Parse user query to understand intent and extract parameters."""
        query_lower = query.lower()
        
        intent = {
            "type": "unknown",
            "phones": [],
            "criteria": {},
            "category": None,
            "raw_query": query
        }
        
        # Detect query type
        if any(w in query_lower for w in ["compare", "vs", "versus", "difference", "better"]):
            intent["type"] = "comparison"
        elif any(w in query_lower for w in ["specs", "specifications", "details", "what is", "what are", "tell me about"]):
            intent["type"] = "specs"
        elif any(w in query_lower for w in ["best", "recommend", "which", "suggest", "should i"]):
            intent["type"] = "recommendation"
        elif any(w in query_lower for w in ["list", "show all", "all phones", "available"]):
            intent["type"] = "list"
        else:
            intent["type"] = "general"
        
        # Extract phone names
        intent["phones"] = self.retriever.extract_phone_names(query)
        
        # Extract price constraints
        price_patterns = [
            (r'under\s*\$?\s*(\d+)', 'max_price'),
            (r'below\s*\$?\s*(\d+)', 'max_price'),
            (r'less than\s*\$?\s*(\d+)', 'max_price'),
            (r'cheaper than\s*\$?\s*(\d+)', 'max_price'),
            (r'above\s*\$?\s*(\d+)', 'min_price'),
            (r'over\s*\$?\s*(\d+)', 'min_price'),
            (r'more than\s*\$?\s*(\d+)', 'min_price'),
            (r'\$(\d+)', 'max_price'),
        ]
        
        for pattern, key in price_patterns:
            match = re.search(pattern, query_lower)
            if match and key not in intent["criteria"]:
                intent["criteria"][key] = float(match.group(1))
        
        # Extract category interest
        category_keywords = {
            "battery": ["battery", "battery life", "long lasting", "endurance"],
            "camera": ["camera", "photo", "photography", "picture", "selfie"],
            "performance": ["performance", "fast", "gaming", "ram", "speed", "processor"],
            "budget": ["cheap", "budget", "affordable", "value", "inexpensive"],
            "storage": ["storage", "space", "memory", "gb"],
            "display": ["display", "screen", "amoled", "oled"],
            "flagship": ["flagship", "premium", "best", "top", "high-end"]
        }
        
        for category, keywords in category_keywords.items():
            if any(kw in query_lower for kw in keywords):
                intent["category"] = category
                break
        
        return intent
    
    def extract_data(self, query: str) -> Dict[str, Any]:
        """Main method to extract relevant data based on query."""
        intent = self.parse_query_intent(query)
        
        result = {
            "intent": intent,
            "phones_data": [],
            "best_match": None,
            "all_matches": [],
            "success": True,
            "message": ""
        }
        
        try:
            if intent["type"] == "specs" and intent["phones"]:
                for phone_name in intent["phones"]:
                    phone = self.retriever.get_phone_by_exact_name(phone_name)
                    if phone:
                        result["phones_data"].append(phone.to_dict())
                
                if not result["phones_data"]:
                    result["message"] = f"Could not find phones matching: {intent['phones']}"
            
            elif intent["type"] == "comparison" and len(intent["phones"]) >= 2:
                for phone_name in intent["phones"][:2]:
                    phone = self.retriever.get_phone_by_exact_name(phone_name)
                    if phone:
                        result["phones_data"].append(phone.to_dict())
                
                if len(result["phones_data"]) < 2:
                    result["message"] = "Could not find both phones for comparison"
            
            elif intent["type"] == "recommendation":
                max_price = intent["criteria"].get("max_price")
                category = intent["category"] or "camera"
                
                best = self.retriever.get_best_for_category(category, max_price)
                if best:
                    result["best_match"] = best.to_dict()
                
                alternatives = self.retriever.get_phones_by_criteria(
                    max_price=max_price,
                    limit=5
                )
                result["all_matches"] = [p.to_dict() for p in alternatives]
            
            elif intent["type"] == "list":
                all_phones = self.retriever.get_all_phones()
                result["all_matches"] = [p.to_dict() for p in all_phones]
            
            else:
                if intent["phones"]:
                    for phone_name in intent["phones"]:
                        phone = self.retriever.get_phone_by_exact_name(phone_name)
                        if phone:
                            result["phones_data"].append(phone.to_dict())
                
                if not result["phones_data"]:
                    search_results = self.retriever.search_by_name(query)
                    result["all_matches"] = [p.to_dict() for p in search_results[:5]]
        
        except Exception as e:
            result["success"] = False
            result["message"] = str(e)
        
        return result
