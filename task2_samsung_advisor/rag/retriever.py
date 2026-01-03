"""
RAG Retriever Module
Retrieves structured specifications from PostgreSQL database.
Answers direct factual questions about Samsung phones.
"""

from sqlalchemy.orm import Session
from sqlalchemy import or_, and_, func
from typing import List, Optional, Dict
import re
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import SamsungPhone


class PhoneRetriever:
    """
    RAG module for retrieving phone specifications from PostgreSQL.
    Provides various search and filtering methods for phone data.
    """
    
    def __init__(self, db: Session):
        """
        Initialize retriever with database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db
    
    def search_by_name(self, query: str, limit: int = 10) -> List[SamsungPhone]:
        """
        Search phones by model name using fuzzy matching.
        
        Args:
            query: Search query string
            limit: Maximum number of results
            
        Returns:
            List of matching SamsungPhone objects
        """
        search_term = f"%{query.lower()}%"
        
        return self.db.query(SamsungPhone).filter(
            func.lower(SamsungPhone.model_name).like(search_term)
        ).limit(limit).all()
    
    def extract_phone_names(self, query: str) -> List[str]:
        """
        Extract Samsung phone model names from a natural language query.
        
        Args:
            query: User's natural language query
            
        Returns:
            List of extracted phone model name patterns
        """
        # Common patterns for Samsung phones
        patterns = [
            r'(?:samsung\s+)?galaxy\s+[sz]\d+\s*(?:ultra|plus|\+)?(?:\s*5g)?',
            r'(?:samsung\s+)?galaxy\s+[az]\d+\s*(?:5g)?',
            r'(?:samsung\s+)?galaxy\s+[mf]\d+\s*(?:5g)?',
            r'(?:samsung\s+)?galaxy\s+z\s*(?:fold|flip)\s*\d+',
        ]
        
        found_phones = []
        query_lower = query.lower()
        
        for pattern in patterns:
            matches = re.findall(pattern, query_lower, re.IGNORECASE)
            found_phones.extend(matches)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_phones = []
        for phone in found_phones:
            phone_clean = phone.strip()
            if phone_clean not in seen:
                seen.add(phone_clean)
                unique_phones.append(phone_clean)
        
        return unique_phones
    
    def get_phone_by_exact_name(self, name: str) -> Optional[SamsungPhone]:
        """
        Get a phone by exact or close model name match.
        
        Args:
            name: Phone model name to search
            
        Returns:
            SamsungPhone object or None if not found
        """
        # Clean the input name
        name_clean = name.lower().strip()
        
        # Try exact match first
        phone = self.db.query(SamsungPhone).filter(
            func.lower(SamsungPhone.model_name) == name_clean
        ).first()
        
        if phone:
            return phone
        
        # Try fuzzy match
        return self.db.query(SamsungPhone).filter(
            func.lower(SamsungPhone.model_name).like(f"%{name_clean}%")
        ).first()
    
    def get_phones_by_criteria(
        self,
        max_price: Optional[float] = None,
        min_price: Optional[float] = None,
        min_battery: Optional[int] = None,
        min_camera_mp: Optional[int] = None,
        min_ram: Optional[int] = None,
        price_range: Optional[str] = None,
        display_type: Optional[str] = None,
        limit: int = 10
    ) -> List[SamsungPhone]:
        """
        Get phones matching specific criteria.
        
        Args:
            max_price: Maximum price filter
            min_price: Minimum price filter
            min_battery: Minimum battery capacity in mAh
            min_camera_mp: Minimum camera megapixels
            min_ram: Minimum RAM in GB
            price_range: Price category (budget, mid-range, flagship)
            display_type: Display technology filter
            limit: Maximum number of results
            
        Returns:
            List of matching SamsungPhone objects
        """
        query = self.db.query(SamsungPhone)
        
        if max_price is not None:
            query = query.filter(SamsungPhone.price <= max_price)
        if min_price is not None:
            query = query.filter(SamsungPhone.price >= min_price)
        if min_battery is not None:
            query = query.filter(SamsungPhone.battery_capacity >= min_battery)
        if min_camera_mp is not None:
            query = query.filter(SamsungPhone.main_camera_mp >= min_camera_mp)
        if min_ram is not None:
            query = query.filter(SamsungPhone.ram_gb >= min_ram)
        if price_range is not None:
            query = query.filter(SamsungPhone.price_range == price_range)
        if display_type is not None:
            query = query.filter(
                func.lower(SamsungPhone.display_type).like(f"%{display_type.lower()}%")
            )
        
        return query.limit(limit).all()
    
    def get_best_for_category(
        self,
        category: str,
        max_price: Optional[float] = None
    ) -> Optional[SamsungPhone]:
        """
        Get the best phone for a specific category (e.g., battery, camera).
        
        Args:
            category: The category to optimize for
            max_price: Optional price constraint
            
        Returns:
            Best matching SamsungPhone or None
        """
        query = self.db.query(SamsungPhone)
        
        # Apply price filter if specified
        if max_price is not None:
            query = query.filter(SamsungPhone.price <= max_price)
        
        # Order by category-specific metric
        category_lower = category.lower()
        
        if category_lower in ["battery", "battery life", "long lasting"]:
            return query.order_by(SamsungPhone.battery_capacity.desc()).first()
        
        elif category_lower in ["camera", "photo", "photography", "picture"]:
            return query.order_by(SamsungPhone.main_camera_mp.desc()).first()
        
        elif category_lower in ["ram", "performance", "gaming", "fast", "speed"]:
            return query.order_by(SamsungPhone.ram_gb.desc()).first()
        
        elif category_lower in ["storage", "space", "memory"]:
            return query.order_by(SamsungPhone.storage_gb.desc()).first()
        
        elif category_lower in ["budget", "cheap", "affordable", "value"]:
            return query.filter(SamsungPhone.price.isnot(None)).order_by(
                SamsungPhone.price.asc()
            ).first()
        
        elif category_lower in ["display", "screen"]:
            # Prioritize AMOLED displays
            return query.filter(
                func.lower(SamsungPhone.display_type).like("%amoled%")
            ).order_by(SamsungPhone.price.desc()).first()
        
        elif category_lower in ["flagship", "premium", "best"]:
            return query.order_by(SamsungPhone.price.desc()).first()
        
        # Default: return highest-priced phone
        return query.order_by(SamsungPhone.price.desc()).first()
    
    def get_phones_in_price_range(
        self,
        min_price: float,
        max_price: float,
        limit: int = 10
    ) -> List[SamsungPhone]:
        """
        Get phones within a specific price range.
        
        Args:
            min_price: Minimum price
            max_price: Maximum price
            limit: Maximum number of results
            
        Returns:
            List of SamsungPhone objects
        """
        return self.db.query(SamsungPhone).filter(
            and_(
                SamsungPhone.price >= min_price,
                SamsungPhone.price <= max_price
            )
        ).order_by(SamsungPhone.price.desc()).limit(limit).all()
    
    def get_all_phones(self, limit: int = 100) -> List[SamsungPhone]:
        """
        Get all phones in the database.
        
        Args:
            limit: Maximum number of results
            
        Returns:
            List of all SamsungPhone objects
        """
        return self.db.query(SamsungPhone).order_by(
            SamsungPhone.price.desc()
        ).limit(limit).all()
    
    def get_phone_count(self) -> int:
        """
        Get total number of phones in database.
        
        Returns:
            Count of phones
        """
        return self.db.query(SamsungPhone).count()
    
    def format_specs(self, phone: SamsungPhone) -> str:
        """
        Format phone specifications as a readable string.
        
        Args:
            phone: SamsungPhone object
            
        Returns:
            Formatted specification string
        """
        specs = f"""
**{phone.model_name}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📅 Release: {phone.release_date or 'N/A'}
📱 Display: {phone.display_size or 'N/A'} {phone.display_type or ''}
🔋 Battery: {phone.battery or 'N/A'}
📷 Camera: {phone.camera or 'N/A'}
💾 RAM: {phone.ram or 'N/A'}
💿 Storage: {phone.storage or 'N/A'}
💰 Price: ${phone.price:.2f if phone.price else 'N/A'}
⚙️ Chipset: {phone.chipset or 'N/A'}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        return specs.strip()
    
    def format_comparison_table(
        self,
        phone1: SamsungPhone,
        phone2: SamsungPhone
    ) -> str:
        """
        Format a comparison table for two phones.
        
        Args:
            phone1: First phone to compare
            phone2: Second phone to compare
            
        Returns:
            Formatted comparison string
        """
        def safe_str(val, suffix=""):
            if val is None:
                return "N/A"
            return f"{val}{suffix}"
        
        comparison = f"""
┌────────────────┬──────────────────────────┬──────────────────────────┐
│ Feature        │ {phone1.model_name[:24]:<24} │ {phone2.model_name[:24]:<24} │
├────────────────┼──────────────────────────┼──────────────────────────┤
│ Display        │ {safe_str(phone1.display_size)[:24]:<24} │ {safe_str(phone2.display_size)[:24]:<24} │
│ Battery        │ {safe_str(phone1.battery_capacity, ' mAh')[:24]:<24} │ {safe_str(phone2.battery_capacity, ' mAh')[:24]:<24} │
│ Camera         │ {safe_str(phone1.main_camera_mp, ' MP')[:24]:<24} │ {safe_str(phone2.main_camera_mp, ' MP')[:24]:<24} │
│ RAM            │ {safe_str(phone1.ram_gb, ' GB')[:24]:<24} │ {safe_str(phone2.ram_gb, ' GB')[:24]:<24} │
│ Storage        │ {safe_str(phone1.storage_gb, ' GB')[:24]:<24} │ {safe_str(phone2.storage_gb, ' GB')[:24]:<24} │
│ Price          │ ${safe_str(phone1.price)[:23]:<23} │ ${safe_str(phone2.price)[:23]:<23} │
└────────────────┴──────────────────────────┴──────────────────────────┘
        """
        return comparison.strip()
