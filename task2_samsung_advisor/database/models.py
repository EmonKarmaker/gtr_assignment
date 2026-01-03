"""
Database Models for Samsung Phone Advisor
Defines the SamsungPhone model for PostgreSQL storage
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from sqlalchemy.sql import func
from database.connection import Base


class SamsungPhone(Base):
    """
    SQLAlchemy model for Samsung phone specifications.
    Stores comprehensive phone data including specs, pricing, and metadata.
    """
    
    __tablename__ = "samsung_phones"
    
    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Basic info
    model_name = Column(String(255), unique=True, nullable=False, index=True)
    release_date = Column(String(100))
    
    # Display specifications
    display = Column(Text)
    display_size = Column(String(50))
    display_type = Column(String(100))
    display_resolution = Column(String(100))
    
    # Battery specifications
    battery = Column(String(100))
    battery_capacity = Column(Integer)  # in mAh
    
    # Camera specifications
    camera = Column(Text)
    main_camera_mp = Column(Integer)  # Main camera megapixels
    front_camera_mp = Column(Integer)  # Front camera megapixels
    
    # Memory specifications
    ram = Column(String(100))
    ram_gb = Column(Integer)  # Max RAM in GB
    storage = Column(String(200))
    storage_gb = Column(Integer)  # Max storage in GB
    
    # Pricing
    price = Column(Float)  # USD
    price_range = Column(String(50))  # budget, mid-range, flagship
    
    # Performance
    chipset = Column(String(200))
    
    # Additional info
    os_version = Column(String(100))
    network = Column(String(100))
    url = Column(String(500))
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def to_dict(self) -> dict:
        """
        Convert model instance to dictionary.
        Useful for JSON serialization.
        """
        return {
            "id": self.id,
            "model_name": self.model_name,
            "release_date": self.release_date,
            "display": self.display,
            "display_size": self.display_size,
            "display_type": self.display_type,
            "display_resolution": self.display_resolution,
            "battery": self.battery,
            "battery_capacity": self.battery_capacity,
            "camera": self.camera,
            "main_camera_mp": self.main_camera_mp,
            "front_camera_mp": self.front_camera_mp,
            "ram": self.ram,
            "ram_gb": self.ram_gb,
            "storage": self.storage,
            "storage_gb": self.storage_gb,
            "price": self.price,
            "price_range": self.price_range,
            "chipset": self.chipset,
            "os_version": self.os_version,
            "network": self.network
        }
    
    def __repr__(self):
        return f"<SamsungPhone(id={self.id}, model='{self.model_name}', price=${self.price})>"
