# database.py
import json
import psycopg2
from psycopg2.extras import RealDictCursor

class PhoneDatabase:
    def __init__(self, db_name="samsung_phones", user="postgres", password="postgres", host="localhost", port=5432):
        self.db_name = db_name
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.connection = None
        self.phones = self.load_json()  # fallback data if DB not connected

        try:
            self.connection = psycopg2.connect(
                dbname=self.db_name,
                user=self.user,
                password=self.password,
                host=self.host,
                port=self.port
            )
        except Exception as e:
            print(f"⚠️ Could not connect to PostgreSQL. Using local JSON data. Error: {e}")

    def load_json(self):
        try:
            with open("samsung_phones.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            return data
        except:
            return []

    def get_phone_by_model(self, model_name: str):
        """
        Fetch a single phone by model name.
        Returns a dictionary of phone specs or None if not found.
        """
        # First try DB
        if self.connection:
            try:
                with self.connection.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute("SELECT * FROM samsung_phones WHERE model_name = %s", (model_name,))
                    result = cur.fetchone()
                    if result:
                        return dict(result)
            except Exception as e:
                print(f"⚠️ DB query failed: {e}")

        # Fallback to JSON
        for phone in self.phones:
            if phone["model_name"].lower() == model_name.lower():
                return phone
        return None
