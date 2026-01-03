# app.py
import json
from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

# ---- Data Models ----
class Question(BaseModel):
    question: str

# ---- Mock / Database Loader ----
class PhoneDatabase:
    def __init__(self, filename="samsung_phones.json"):
        self.filename = filename
        try:
            with open(filename, "r", encoding="utf-8") as f:
                self.phones = json.load(f)
        except FileNotFoundError:
            self.phones = []

    def get_phone_by_model(self, model_name):
        model_name = model_name.lower()
        for phone in self.phones:
            if model_name in phone["model_name"].lower():
                return phone
        return None

    def get_all_phones(self):
        return self.phones

# ---- Helper Functions ----
def format_spec(value, spec_type=None):
    if not value:
        return "N/A"
    try:
        if spec_type == "display":
            # Remove any quotes in value before converting
            num_part = value.replace('"', '').split()[0]
            return f'{round(float(num_part), 1)}" AMOLED'
        if spec_type in ["ram", "storage"]:
            return f"{value}"  # Already in GB
        if spec_type == "battery":
            return f"{value}mAh"
        if spec_type == "price":
            return f"${value}" if value else "N/A"
    except:
        return value
    return value


def compare_phones(phone1, phone2):
    specs = ["display", "ram", "storage", "battery", "camera_main", "price"]
    labels = {
        "display": "Display",
        "ram": "RAM",
        "storage": "Storage",
        "battery": "Battery",
        "camera_main": "Camera",
        "price": "Price"
    }
    parts = []
    for spec in specs:
        val1 = format_spec(phone1.get(spec), spec)
        val2 = format_spec(phone2.get(spec), spec)
        parts.append(f"{labels[spec]}: {phone1['model_name']} has {val1}, {phone2['model_name']} has {val2}.")
    return " ".join(parts)

def find_best_battery_under(price_limit, db):
    phones = db.get_all_phones()
    best = None
    for phone in phones:
        p = phone.get("price")
        if p is not None and p <= price_limit:
            if best is None or (phone.get("battery", 0) > best.get("battery", 0)):
                best = phone
    return best

# ---- FastAPI Setup ----
app = FastAPI(title="Samsung Phone Advisor")
db = PhoneDatabase()

@app.post("/ask")
def ask_question(q: Question):
    question = q.question.lower()
    try:
        # 1. Compare two phones
        if "compare" in question:
            words = question.replace(",", "").split()
            models = [w for w in words if "samsung" in w.lower() or "galaxy" in w.lower()]
            if len(models) < 2:
                return {"answer": "Please specify two Samsung models to compare."}
            
            # Try to match in db
            phone1 = db.get_phone_by_model(models[0])
            phone2 = db.get_phone_by_model(models[1])
            if not phone1 or not phone2:
                return {"answer": "One or both phone models not found in the database."}
            return {"answer": compare_phones(phone1, phone2)}

        # 2. Single phone specs
        if "spec" in question or "details" in question:
            for phone in db.get_all_phones():
                if phone["model_name"].lower() in question:
                    specs_text = []
                    for key in ["display","ram","storage","battery","camera_main","price"]:
                        specs_text.append(f"{key.capitalize()}: {format_spec(phone.get(key), key)}")
                    return {"answer": f"{phone['model_name']} specs:\n" + ", ".join(specs_text)}
            return {"answer": "Phone model not found in the database."}

        # 3. Best battery under X dollars
        if "best battery" in question and "$" in question:
            import re
            price_match = re.search(r"\$(\d+)", question)
            if price_match:
                limit = int(price_match.group(1))
                best = find_best_battery_under(limit, db)
                if best:
                    return {"answer": f"Best battery under ${limit}: {best['model_name']} with {best['battery']}mAh battery."}
                else:
                    return {"answer": f"No phones found under ${limit}."}

        return {"answer": "Sorry, I could not understand your question."}
    except Exception as e:
        return {"answer": f"Internal Server Error: {str(e)}"}
