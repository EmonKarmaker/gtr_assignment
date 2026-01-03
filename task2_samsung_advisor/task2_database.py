import psycopg2
from psycopg2 import sql
import json
import os
from typing import List, Dict

class PhoneDatabase:
    """Manages PostgreSQL database for Samsung phones."""
    
    def __init__(self, dbname='samsung_phones', user='postgres', 
                 password='postgres', host='localhost', port='5432'):
        """Initialize database connection."""
        self.dbname = dbname
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Connect to PostgreSQL database."""
        try:
            self.conn = psycopg2.connect(
                dbname=self.dbname,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port
            )
            self.cursor = self.conn.cursor()
            print(f"✓ Connected to database: {self.dbname}")
        except psycopg2.OperationalError:
            # Database doesn't exist, create it
            print(f"Database '{self.dbname}' not found. Creating...")
            self.create_database()
            
    def create_database(self):
        """Create the database if it doesn't exist."""
        try:
            # Connect to default postgres database
            conn = psycopg2.connect(
                dbname='postgres',
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port
            )
            conn.autocommit = True
            cursor = conn.cursor()
            
            cursor.execute(sql.SQL("CREATE DATABASE {}").format(
                sql.Identifier(self.dbname)
            ))
            
            cursor.close()
            conn.close()
            
            print(f"✓ Database '{self.dbname}' created")
            
            # Now connect to the new database
            self.connect()
            
        except Exception as e:
            print(f"Error creating database: {e}")
            
    def create_tables(self):
        """Create tables for storing phone data."""
        create_table_query = """
        CREATE TABLE IF NOT EXISTS samsung_phones (
            id SERIAL PRIMARY KEY,
            model_name VARCHAR(255) NOT NULL UNIQUE,
            release_date VARCHAR(100),
            display TEXT,
            battery TEXT,
            camera TEXT,
            ram TEXT,
            storage TEXT,
            price TEXT,
            chipset TEXT,
            os TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        
        try:
            self.cursor.execute(create_table_query)
            self.conn.commit()
            print("✓ Table 'samsung_phones' created/verified")
        except Exception as e:
            print(f"Error creating table: {e}")
            self.conn.rollback()
            
    def insert_phone(self, phone_data: Dict):
        """Insert a single phone record."""
        insert_query = """
        INSERT INTO samsung_phones 
        (model_name, release_date, display, battery, camera, ram, storage, price, chipset, os)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (model_name) DO UPDATE SET
            release_date = EXCLUDED.release_date,
            display = EXCLUDED.display,
            battery = EXCLUDED.battery,
            camera = EXCLUDED.camera,
            ram = EXCLUDED.ram,
            storage = EXCLUDED.storage,
            price = EXCLUDED.price,
            chipset = EXCLUDED.chipset,
            os = EXCLUDED.os;
        """
        
        try:
            self.cursor.execute(insert_query, (
                phone_data.get('model_name'),
                phone_data.get('release_date'),
                phone_data.get('display'),
                phone_data.get('battery'),
                phone_data.get('camera'),
                phone_data.get('ram'),
                phone_data.get('storage'),
                phone_data.get('price'),
                phone_data.get('chipset'),
                phone_data.get('os')
            ))
            self.conn.commit()
            return True
        except Exception as e:
            print(f"Error inserting phone {phone_data.get('model_name')}: {e}")
            self.conn.rollback()
            return False
            
    def insert_phones_bulk(self, phones_data: List[Dict]):
        """Insert multiple phone records."""
        success_count = 0
        for phone in phones_data:
            if self.insert_phone(phone):
                success_count += 1
                
        print(f"✓ Inserted {success_count}/{len(phones_data)} phones")
        return success_count
        
    def load_from_json(self, json_file='samsung_phones.json'):
        """Load phone data from JSON file and insert into database."""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                phones = json.load(f)
                
            print(f"Loaded {len(phones)} phones from {json_file}")
            self.insert_phones_bulk(phones)
            
        except FileNotFoundError:
            print(f"File {json_file} not found")
        except Exception as e:
            print(f"Error loading from JSON: {e}")
            
    def get_all_phones(self):
        """Retrieve all phones from database."""
        query = "SELECT * FROM samsung_phones ORDER BY id;"
        
        try:
            self.cursor.execute(query)
            columns = [desc[0] for desc in self.cursor.description]
            results = self.cursor.fetchall()
            
            phones = []
            for row in results:
                phone = dict(zip(columns, row))
                phones.append(phone)
                
            return phones
        except Exception as e:
            print(f"Error fetching phones: {e}")
            return []
            
    def search_phones(self, search_term):
        """Search phones by model name."""
        query = """
        SELECT * FROM samsung_phones 
        WHERE model_name ILIKE %s
        ORDER BY model_name;
        """
        
        try:
            self.cursor.execute(query, (f'%{search_term}%',))
            columns = [desc[0] for desc in self.cursor.description]
            results = self.cursor.fetchall()
            
            phones = []
            for row in results:
                phone = dict(zip(columns, row))
                phones.append(phone)
                
            return phones
        except Exception as e:
            print(f"Error searching phones: {e}")
            return []
            
    def get_phone_by_name(self, model_name):
        """Get specific phone by exact model name."""
        query = "SELECT * FROM samsung_phones WHERE model_name ILIKE %s;"
        
        try:
            self.cursor.execute(query, (model_name,))
            columns = [desc[0] for desc in self.cursor.description]
            result = self.cursor.fetchone()
            
            if result:
                return dict(zip(columns, result))
            return None
        except Exception as e:
            print(f"Error getting phone: {e}")
            return None
            
    def close(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("✓ Database connection closed")
        

def setup_database():
    """Complete database setup process."""
    print("=" * 60)
    print("SAMSUNG PHONE DATABASE SETUP")
    print("=" * 60)
    
    # Initialize database
    db = PhoneDatabase()
    db.connect()
    
    # Create tables
    db.create_tables()
    
    # Load data from JSON (if exists)
    if os.path.exists('samsung_phones.json'):
        db.load_from_json('samsung_phones.json')
    else:
        print("No samsung_phones.json file found. Run scraper first.")
        
    # Display summary
    phones = db.get_all_phones()
    print(f"\nTotal phones in database: {len(phones)}")
    
    if phones:
        print("\nSample phones:")
        for phone in phones[:3]:
            print(f"  - {phone['model_name']}")
            
    db.close()
    print("=" * 60)
    

if __name__ == "__main__":
    setup_database()