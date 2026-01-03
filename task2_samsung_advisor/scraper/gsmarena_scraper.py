"""
GSMArena Scraper Module
Scrapes Samsung phone specifications from GSMArena.com
Includes sample data fallback if scraping is blocked.
"""

import requests
from bs4 import BeautifulSoup
import time
import re
from typing import Optional, List, Dict
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import SessionLocal, engine
from database.models import Base, SamsungPhone


class GSMArenaScraper:
    """
    Web scraper for GSMArena Samsung phone specifications.
    Implements respectful scraping with delays between requests.
    """
    
    BASE_URL = "https://www.gsmarena.com"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Connection": "keep-alive",
    }
    
    # Pre-defined Samsung phone URL slugs (GSMArena URLs are predictable)
    PHONE_URLS = [
        "samsung_galaxy_s24_ultra-12771",
        "samsung_galaxy_s24+-12774",
        "samsung_galaxy_s24-12773",
        "samsung_galaxy_s23_ultra-12024",
        "samsung_galaxy_s23+-12082",
        "samsung_galaxy_s23-12083",
        "samsung_galaxy_s22_ultra_5g-11251",
        "samsung_galaxy_s22+-11253",
        "samsung_galaxy_s22_5g-11252",
        "samsung_galaxy_s21_ultra_5g-10596",
        "samsung_galaxy_s21+-10625",
        "samsung_galaxy_s21_5g-10626",
        "samsung_galaxy_z_fold5-12418",
        "samsung_galaxy_z_flip5-12417",
        "samsung_galaxy_z_fold4-11737",
        "samsung_galaxy_z_flip4-11738",
        "samsung_galaxy_a54_5g-12070",
        "samsung_galaxy_a34_5g-12074",
        "samsung_galaxy_a14_5g-11986",
        "samsung_galaxy_a73_5g-11272",
        "samsung_galaxy_a53_5g-11268",
        "samsung_galaxy_a33_5g-11429",
        "samsung_galaxy_m54_5g-12114",
        "samsung_galaxy_m34_5g-12252",
        "samsung_galaxy_f54_5g-12240",
    ]
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)
    
    def extract_number(self, text: str) -> Optional[int]:
        """Extract first number from text."""
        if not text:
            return None
        match = re.search(r'\d+', text.replace(',', ''))
        return int(match.group()) if match else None
    
    def extract_price(self, text: str) -> Optional[float]:
        """Extract price in USD from text."""
        if not text:
            return None
        # Look for USD/EUR price patterns
        match = re.search(r'[\$€]?\s*(\d+(?:,\d{3})*(?:\.\d{2})?)', text)
        if match:
            return float(match.group(1).replace(',', ''))
        return None
    
    def scrape_phone(self, phone_slug: str) -> Optional[Dict]:
        """
        Scrape a single phone's specifications from GSMArena.
        
        Args:
            phone_slug: The URL slug for the phone (e.g., 'samsung_galaxy_s24_ultra-12771')
            
        Returns:
            Dictionary with phone specifications or None if failed
        """
        url = f"{self.BASE_URL}/{phone_slug}.php"
        
        try:
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Get phone name
            name_elem = soup.select_one('h1.specs-phone-name-title')
            if not name_elem:
                print(f"  ✗ Could not find phone name for {phone_slug}")
                return None
            
            phone_data = {
                "model_name": name_elem.text.strip(),
                "url": url
            }
            
            # Parse specifications table
            spec_tables = soup.select('table')
            
            for table in spec_tables:
                rows = table.select('tr')
                for row in rows:
                    header = row.select_one('td.ttl, th.ttl')
                    value = row.select_one('td.nfo')
                    
                    if header and value:
                        header_text = header.text.strip().lower()
                        value_text = value.text.strip()
                        
                        # Map specifications to model fields
                        if 'announced' in header_text or 'released' in header_text:
                            phone_data['release_date'] = value_text
                        elif 'display' in header_text or 'size' in header_text:
                            if 'display' not in phone_data:
                                phone_data['display'] = value_text
                                phone_data['display_size'] = value_text.split(',')[0] if ',' in value_text else value_text
                        elif 'type' in header_text and 'display_type' not in phone_data:
                            phone_data['display_type'] = value_text
                        elif 'resolution' in header_text:
                            phone_data['display_resolution'] = value_text
                        elif 'battery' in header_text:
                            phone_data['battery'] = value_text
                            phone_data['battery_capacity'] = self.extract_number(value_text)
                        elif any(cam in header_text for cam in ['camera', 'single', 'dual', 'triple', 'quad']):
                            if 'camera' not in phone_data:
                                phone_data['camera'] = value_text
                                phone_data['main_camera_mp'] = self.extract_number(value_text.split(',')[0])
                        elif 'selfie' in header_text or 'front' in header_text:
                            phone_data['front_camera_mp'] = self.extract_number(value_text)
                        elif 'ram' in header_text or 'internal' in header_text:
                            phone_data['ram'] = value_text
                            # Extract max RAM
                            ram_matches = re.findall(r'(\d+)\s*GB\s*RAM', value_text)
                            if ram_matches:
                                phone_data['ram_gb'] = max(int(r) for r in ram_matches)
                            # Extract max storage
                            storage_matches = re.findall(r'(\d+)\s*GB(?!\s*RAM)', value_text)
                            if storage_matches:
                                phone_data['storage_gb'] = max(int(s) for s in storage_matches)
                            phone_data['storage'] = value_text
                        elif 'price' in header_text:
                            phone_data['price'] = self.extract_price(value_text)
                        elif 'chipset' in header_text:
                            phone_data['chipset'] = value_text
                        elif 'os' in header_text:
                            phone_data['os_version'] = value_text
                        elif 'network' in header_text:
                            phone_data['network'] = value_text
            
            # Determine price range based on price
            price = phone_data.get('price')
            if price:
                if price < 400:
                    phone_data['price_range'] = 'budget'
                elif price < 800:
                    phone_data['price_range'] = 'mid-range'
                else:
                    phone_data['price_range'] = 'flagship'
            
            return phone_data
            
        except requests.exceptions.RequestException as e:
            print(f"  ✗ Request error for {phone_slug}: {e}")
            return None
        except Exception as e:
            print(f"  ✗ Error scraping {phone_slug}: {e}")
            return None
    
    def scrape_all_phones(self) -> List[Dict]:
        """
        Scrape all phones in the predefined list.
        
        Returns:
            List of phone data dictionaries
        """
        phones = []
        total = len(self.PHONE_URLS)
        
        print(f"\n{'='*60}")
        print("SCRAPING SAMSUNG PHONES FROM GSMARENA")
        print(f"{'='*60}")
        print(f"Total phones to scrape: {total}\n")
        
        for i, slug in enumerate(self.PHONE_URLS, 1):
            print(f"[{i}/{total}] Scraping: {slug}")
            phone_data = self.scrape_phone(slug)
            
            if phone_data:
                phones.append(phone_data)
                print(f"  ✓ Success: {phone_data['model_name']}")
            
            # Respectful delay between requests (2 seconds)
            if i < total:
                time.sleep(2)
        
        print(f"\n{'='*60}")
        print(f"Scraping completed: {len(phones)}/{total} phones successful")
        print(f"{'='*60}")
        
        return phones
    
    def save_to_database(self, phones: List[Dict]) -> int:
        """
        Save scraped phones to PostgreSQL database.
        
        Args:
            phones: List of phone data dictionaries
            
        Returns:
            Number of phones saved
        """
        # Ensure tables exist
        Base.metadata.create_all(bind=engine)
        
        db = SessionLocal()
        saved_count = 0
        
        try:
            for phone_data in phones:
                # Check if phone already exists
                existing = db.query(SamsungPhone).filter(
                    SamsungPhone.model_name == phone_data['model_name']
                ).first()
                
                if existing:
                    # Update existing record
                    for key, value in phone_data.items():
                        if hasattr(existing, key) and value is not None:
                            setattr(existing, key, value)
                    print(f"  ↻ Updated: {phone_data['model_name']}")
                else:
                    # Create new record
                    phone = SamsungPhone(**phone_data)
                    db.add(phone)
                    print(f"  + Added: {phone_data['model_name']}")
                
                saved_count += 1
            
            db.commit()
            print(f"\n✓ Saved {saved_count} phones to database")
            
        except Exception as e:
            db.rollback()
            print(f"✗ Error saving to database: {e}")
            raise
        finally:
            db.close()
        
        return saved_count
    
    def run(self) -> List[Dict]:
        """
        Run the complete scraping process.
        
        Returns:
            List of scraped phone data
        """
        print("\n" + "🌐" * 30)
        print("STARTING GSMARENA SCRAPER")
        print("🌐" * 30)
        
        phones = self.scrape_all_phones()
        
        if phones:
            self.save_to_database(phones)
        else:
            print("✗ No phones scraped!")
        
        return phones


def insert_sample_data() -> int:
    """
    Insert sample Samsung phone data for testing.
    Use this when scraping is blocked or unavailable.
    
    Returns:
        Number of phones inserted
    """
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Comprehensive sample data with 20+ Samsung phones
    sample_phones = [
        {
            "model_name": "Samsung Galaxy S24 Ultra",
            "release_date": "January 2024",
            "display": "6.8 inches, Dynamic AMOLED 2X, 120Hz, 3120x1440",
            "display_size": "6.8 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "3120x1440",
            "battery": "5000 mAh, 45W fast charging",
            "battery_capacity": 5000,
            "camera": "200MP + 50MP + 12MP + 10MP",
            "main_camera_mp": 200,
            "front_camera_mp": 12,
            "ram": "12GB RAM",
            "ram_gb": 12,
            "storage": "256GB/512GB/1TB",
            "storage_gb": 1024,
            "price": 1299.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 3",
            "os_version": "Android 14, One UI 6.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S24+",
            "release_date": "January 2024",
            "display": "6.7 inches, Dynamic AMOLED 2X, 120Hz, 3120x1440",
            "display_size": "6.7 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "3120x1440",
            "battery": "4900 mAh, 45W fast charging",
            "battery_capacity": 4900,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 12,
            "ram": "12GB RAM",
            "ram_gb": 12,
            "storage": "256GB/512GB",
            "storage_gb": 512,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Exynos 2400 / Snapdragon 8 Gen 3",
            "os_version": "Android 14, One UI 6.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S24",
            "release_date": "January 2024",
            "display": "6.2 inches, Dynamic AMOLED 2X, 120Hz, 2340x1080",
            "display_size": "6.2 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2340x1080",
            "battery": "4000 mAh, 25W fast charging",
            "battery_capacity": 4000,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 12,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB/512GB",
            "storage_gb": 512,
            "price": 799.99,
            "price_range": "flagship",
            "chipset": "Exynos 2400 / Snapdragon 8 Gen 3",
            "os_version": "Android 14, One UI 6.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S23 Ultra",
            "release_date": "February 2023",
            "display": "6.8 inches, Dynamic AMOLED 2X, 120Hz, 3088x1440",
            "display_size": "6.8 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "3088x1440",
            "battery": "5000 mAh, 45W fast charging",
            "battery_capacity": 5000,
            "camera": "200MP + 10MP + 10MP + 12MP",
            "main_camera_mp": 200,
            "front_camera_mp": 12,
            "ram": "8/12GB RAM",
            "ram_gb": 12,
            "storage": "256GB/512GB/1TB",
            "storage_gb": 1024,
            "price": 1199.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 2",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S23+",
            "release_date": "February 2023",
            "display": "6.6 inches, Dynamic AMOLED 2X, 120Hz, 2340x1080",
            "display_size": "6.6 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2340x1080",
            "battery": "4700 mAh, 45W fast charging",
            "battery_capacity": 4700,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 12,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "256GB/512GB",
            "storage_gb": 512,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 2",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S23",
            "release_date": "February 2023",
            "display": "6.1 inches, Dynamic AMOLED 2X, 120Hz, 2340x1080",
            "display_size": "6.1 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2340x1080",
            "battery": "3900 mAh, 25W fast charging",
            "battery_capacity": 3900,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 12,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB/512GB",
            "storage_gb": 512,
            "price": 799.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 2",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S22 Ultra",
            "release_date": "February 2022",
            "display": "6.8 inches, Dynamic AMOLED 2X, 120Hz, 3088x1440",
            "display_size": "6.8 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "3088x1440",
            "battery": "5000 mAh, 45W fast charging",
            "battery_capacity": 5000,
            "camera": "108MP + 10MP + 10MP + 12MP",
            "main_camera_mp": 108,
            "front_camera_mp": 40,
            "ram": "8/12GB RAM",
            "ram_gb": 12,
            "storage": "128GB/256GB/512GB/1TB",
            "storage_gb": 1024,
            "price": 1199.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 1 / Exynos 2200",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S22+",
            "release_date": "February 2022",
            "display": "6.6 inches, Dynamic AMOLED 2X, 120Hz, 2340x1080",
            "display_size": "6.6 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2340x1080",
            "battery": "4500 mAh, 45W fast charging",
            "battery_capacity": 4500,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 1 / Exynos 2200",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S22",
            "release_date": "February 2022",
            "display": "6.1 inches, Dynamic AMOLED 2X, 120Hz, 2340x1080",
            "display_size": "6.1 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2340x1080",
            "battery": "3700 mAh, 25W fast charging",
            "battery_capacity": 3700,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 799.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 1 / Exynos 2200",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy Z Fold5",
            "release_date": "July 2023",
            "display": "7.6 inches main, 6.2 inches cover, Dynamic AMOLED 2X, 120Hz",
            "display_size": "7.6 inches",
            "display_type": "Foldable Dynamic AMOLED 2X",
            "display_resolution": "2176x1812 (main)",
            "battery": "4400 mAh, 25W fast charging",
            "battery_capacity": 4400,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 10,
            "ram": "12GB RAM",
            "ram_gb": 12,
            "storage": "256GB/512GB/1TB",
            "storage_gb": 1024,
            "price": 1799.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 2",
            "os_version": "Android 13, One UI 5.1.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy Z Flip5",
            "release_date": "July 2023",
            "display": "6.7 inches main, 3.4 inches cover, Dynamic AMOLED 2X, 120Hz",
            "display_size": "6.7 inches",
            "display_type": "Foldable Dynamic AMOLED 2X",
            "display_resolution": "2640x1080",
            "battery": "3700 mAh, 25W fast charging",
            "battery_capacity": 3700,
            "camera": "12MP + 12MP",
            "main_camera_mp": 12,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "256GB/512GB",
            "storage_gb": 512,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8 Gen 2",
            "os_version": "Android 13, One UI 5.1.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy Z Fold4",
            "release_date": "August 2022",
            "display": "7.6 inches main, 6.2 inches cover, Dynamic AMOLED 2X, 120Hz",
            "display_size": "7.6 inches",
            "display_type": "Foldable Dynamic AMOLED 2X",
            "display_resolution": "2176x1812 (main)",
            "battery": "4400 mAh, 25W fast charging",
            "battery_capacity": 4400,
            "camera": "50MP + 12MP + 10MP",
            "main_camera_mp": 50,
            "front_camera_mp": 10,
            "ram": "12GB RAM",
            "ram_gb": 12,
            "storage": "256GB/512GB/1TB",
            "storage_gb": 1024,
            "price": 1799.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8+ Gen 1",
            "os_version": "Android 12L, One UI 4.1.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy Z Flip4",
            "release_date": "August 2022",
            "display": "6.7 inches main, 1.9 inches cover, Dynamic AMOLED 2X, 120Hz",
            "display_size": "6.7 inches",
            "display_type": "Foldable Dynamic AMOLED 2X",
            "display_resolution": "2640x1080",
            "battery": "3700 mAh, 25W fast charging",
            "battery_capacity": 3700,
            "camera": "12MP + 12MP",
            "main_camera_mp": 12,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB/512GB",
            "storage_gb": 512,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Snapdragon 8+ Gen 1",
            "os_version": "Android 12, One UI 4.1.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A54 5G",
            "release_date": "March 2023",
            "display": "6.4 inches, Super AMOLED, 120Hz, 2340x1080",
            "display_size": "6.4 inches",
            "display_type": "Super AMOLED",
            "display_resolution": "2340x1080",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "50MP + 12MP + 5MP",
            "main_camera_mp": 50,
            "front_camera_mp": 32,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 449.99,
            "price_range": "mid-range",
            "chipset": "Exynos 1380",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A34 5G",
            "release_date": "March 2023",
            "display": "6.6 inches, Super AMOLED, 120Hz, 2340x1080",
            "display_size": "6.6 inches",
            "display_type": "Super AMOLED",
            "display_resolution": "2340x1080",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "48MP + 8MP + 5MP",
            "main_camera_mp": 48,
            "front_camera_mp": 13,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 399.99,
            "price_range": "budget",
            "chipset": "MediaTek Dimensity 1080",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A14 5G",
            "release_date": "January 2023",
            "display": "6.6 inches, PLS LCD, 90Hz, 2408x1080",
            "display_size": "6.6 inches",
            "display_type": "PLS LCD",
            "display_resolution": "2408x1080",
            "battery": "5000 mAh, 15W fast charging",
            "battery_capacity": 5000,
            "camera": "50MP + 2MP + 2MP",
            "main_camera_mp": 50,
            "front_camera_mp": 13,
            "ram": "4/6GB RAM",
            "ram_gb": 6,
            "storage": "64GB/128GB",
            "storage_gb": 128,
            "price": 199.99,
            "price_range": "budget",
            "chipset": "MediaTek Dimensity 700",
            "os_version": "Android 13, One UI Core 5.0",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A73 5G",
            "release_date": "April 2022",
            "display": "6.7 inches, Super AMOLED Plus, 120Hz, 2400x1080",
            "display_size": "6.7 inches",
            "display_type": "Super AMOLED Plus",
            "display_resolution": "2400x1080",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "108MP + 12MP + 5MP + 5MP",
            "main_camera_mp": 108,
            "front_camera_mp": 32,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 499.99,
            "price_range": "mid-range",
            "chipset": "Snapdragon 778G",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A53 5G",
            "release_date": "March 2022",
            "display": "6.5 inches, Super AMOLED, 120Hz, 2400x1080",
            "display_size": "6.5 inches",
            "display_type": "Super AMOLED",
            "display_resolution": "2400x1080",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "64MP + 12MP + 5MP + 5MP",
            "main_camera_mp": 64,
            "front_camera_mp": 32,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 449.99,
            "price_range": "mid-range",
            "chipset": "Exynos 1280",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy A33 5G",
            "release_date": "April 2022",
            "display": "6.4 inches, Super AMOLED, 90Hz, 2400x1080",
            "display_size": "6.4 inches",
            "display_type": "Super AMOLED",
            "display_resolution": "2400x1080",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "48MP + 8MP + 5MP + 2MP",
            "main_camera_mp": 48,
            "front_camera_mp": 13,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 369.99,
            "price_range": "budget",
            "chipset": "Exynos 1280",
            "os_version": "Android 12, One UI 4.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy M54 5G",
            "release_date": "April 2023",
            "display": "6.7 inches, Super AMOLED Plus, 120Hz, 2400x1080",
            "display_size": "6.7 inches",
            "display_type": "Super AMOLED Plus",
            "display_resolution": "2400x1080",
            "battery": "6000 mAh, 25W fast charging",
            "battery_capacity": 6000,
            "camera": "108MP + 8MP + 2MP",
            "main_camera_mp": 108,
            "front_camera_mp": 32,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 399.99,
            "price_range": "budget",
            "chipset": "Exynos 1380",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy M34 5G",
            "release_date": "July 2023",
            "display": "6.5 inches, Super AMOLED, 120Hz, 2340x1080",
            "display_size": "6.5 inches",
            "display_type": "Super AMOLED",
            "display_resolution": "2340x1080",
            "battery": "6000 mAh, 25W fast charging",
            "battery_capacity": 6000,
            "camera": "50MP + 8MP + 2MP",
            "main_camera_mp": 50,
            "front_camera_mp": 13,
            "ram": "6/8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 299.99,
            "price_range": "budget",
            "chipset": "Exynos 1280",
            "os_version": "Android 13, One UI 5.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S21 Ultra 5G",
            "release_date": "January 2021",
            "display": "6.8 inches, Dynamic AMOLED 2X, 120Hz, 3200x1440",
            "display_size": "6.8 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "3200x1440",
            "battery": "5000 mAh, 25W fast charging",
            "battery_capacity": 5000,
            "camera": "108MP + 10MP + 10MP + 12MP",
            "main_camera_mp": 108,
            "front_camera_mp": 40,
            "ram": "12/16GB RAM",
            "ram_gb": 16,
            "storage": "128GB/256GB/512GB",
            "storage_gb": 512,
            "price": 1199.99,
            "price_range": "flagship",
            "chipset": "Exynos 2100 / Snapdragon 888",
            "os_version": "Android 11, One UI 3.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S21+ 5G",
            "release_date": "January 2021",
            "display": "6.7 inches, Dynamic AMOLED 2X, 120Hz, 2400x1080",
            "display_size": "6.7 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2400x1080",
            "battery": "4800 mAh, 25W fast charging",
            "battery_capacity": 4800,
            "camera": "12MP + 64MP + 12MP",
            "main_camera_mp": 64,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 999.99,
            "price_range": "flagship",
            "chipset": "Exynos 2100 / Snapdragon 888",
            "os_version": "Android 11, One UI 3.1",
            "network": "5G"
        },
        {
            "model_name": "Samsung Galaxy S21 5G",
            "release_date": "January 2021",
            "display": "6.2 inches, Dynamic AMOLED 2X, 120Hz, 2400x1080",
            "display_size": "6.2 inches",
            "display_type": "Dynamic AMOLED 2X",
            "display_resolution": "2400x1080",
            "battery": "4000 mAh, 25W fast charging",
            "battery_capacity": 4000,
            "camera": "12MP + 64MP + 12MP",
            "main_camera_mp": 64,
            "front_camera_mp": 10,
            "ram": "8GB RAM",
            "ram_gb": 8,
            "storage": "128GB/256GB",
            "storage_gb": 256,
            "price": 799.99,
            "price_range": "flagship",
            "chipset": "Exynos 2100 / Snapdragon 888",
            "os_version": "Android 11, One UI 3.1",
            "network": "5G"
        },
    ]
    
    print(f"\n{'='*60}")
    print("INSERTING SAMPLE SAMSUNG PHONE DATA")
    print(f"{'='*60}")
    print(f"Total phones: {len(sample_phones)}\n")
    
    inserted_count = 0
    updated_count = 0
    
    try:
        for phone_data in sample_phones:
            existing = db.query(SamsungPhone).filter(
                SamsungPhone.model_name == phone_data['model_name']
            ).first()
            
            if existing:
                # Update existing record
                for key, value in phone_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
                print(f"  ↻ Updated: {phone_data['model_name']}")
                updated_count += 1
            else:
                # Create new record
                phone = SamsungPhone(**phone_data)
                db.add(phone)
                print(f"  + Added: {phone_data['model_name']}")
                inserted_count += 1
        
        db.commit()
        
        print(f"\n{'='*60}")
        print(f"✓ Sample data inserted successfully!")
        print(f"  - New phones added: {inserted_count}")
        print(f"  - Existing phones updated: {updated_count}")
        print(f"{'='*60}")
        
        return inserted_count + updated_count
        
    except Exception as e:
        db.rollback()
        print(f"✗ Error: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    # Try scraping first, fall back to sample data
    print("\n" + "=" * 60)
    print("SAMSUNG PHONE DATA COLLECTION")
    print("=" * 60)
    
    try:
        scraper = GSMArenaScraper()
        scraper.run()
    except Exception as e:
        print(f"\n⚠️  Scraping failed: {e}")
        print("→ Inserting sample data instead...\n")
        insert_sample_data()
