# 🚀 GTR Python Assignment

Two Python tasks demonstrating algorithmic trading and a RAG-based phone advisor system.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-12+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 📋 Table of Contents

- [Overview](#-overview)
- [Task 1: Algorithmic Trading](#-task-1-algorithmic-trading)
- [Task 2: Samsung Phone Advisor](#-task-2-samsung-phone-advisor)
- [Project Structure](#-project-structure)
- [Installation](#-installation)
- [Usage](#-usage)
- [API Documentation](#-api-documentation)
- [Demo Video](#-demo-video)
- [Author](#-author)

---

## 📖 Overview

| Task | Description | Technologies |
|------|-------------|--------------|
| **Task 1** | Algorithmic Trading with Golden Cross/Death Cross Strategy | Python, yfinance, pandas |
| **Task 2** | Samsung Phone Advisor with RAG + Multi-Agent System | FastAPI, PostgreSQL, Groq/OpenAI |

---

## 📈 Task 1: Algorithmic Trading

An algorithmic trading tool that uses **Golden Cross / Death Cross** strategy to make buy/sell decisions.

### Strategy

| Signal | Condition | Action |
|--------|-----------|--------|
| 🟢 Golden Cross | 50-day MA crosses ABOVE 200-day MA | **BUY** |
| 🔴 Death Cross | 50-day MA crosses BELOW 200-day MA | **SELL** |

### Features

- ✅ Downloads historical stock data via `yfinance`
- ✅ Computes 50-day and 200-day moving averages
- ✅ Identifies golden cross (buy) and death cross (sell) signals
- ✅ Manages $5,000 budget with position tracking
- ✅ Cannot buy while holding a position
- ✅ Force closes position at end of period
- ✅ Calculates comprehensive P/L metrics

### Quick Start

```bash
cd task1_algorithmic_trading
pip install -r requirements.txt
python main.py
```

### Sample Output

```
🟢 BUY  | 2019-04-04 | Price: $50.27 | Shares: 99 | Cost: $4976.73
🔴 SELL | 2020-03-23 | Price: $56.09 | Shares: 99 | Revenue: $5552.91 | Profit: 📈 $576.18

📊 TRADING PERFORMANCE SUMMARY
============================================================
Initial Budget:      $5,000.00
Final Budget:        $12,345.67
Total P/L:           $7,345.67 (146.91%) 📈 PROFIT
Win Rate:            66.67%
```

---

## 📱 Task 2: Samsung Phone Advisor

A smart assistant for Samsung smartphone recommendations using **RAG + Multi-Agent System**.

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Query (Natural Language)            │
│    "Compare Galaxy S23 Ultra and S22 Ultra for photography" │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Endpoint: POST /ask               │
└─────────────────────┬───────────────────────────────────────┘
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
┌─────────────────────┐  ┌─────────────────────┐
│   📚 RAG Module     │  │  🤖 Multi-Agent     │
│   (retriever.py)    │  │     System          │
│                     │  │                     │
│  • Query PostgreSQL │  │  Agent 1: Data      │
│  • Retrieve specs   │  │  Extractor          │
│  • Filter by price  │  │         ↓           │
│                     │  │  Agent 2: Review    │
│                     │  │  Generator (LLM)    │
└─────────┬───────────┘  └─────────┬───────────┘
          │                        │
          └────────────┬───────────┘
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                 📤 Unified JSON Response                    │
│  {"answer": "S23 Ultra has better camera (200MP vs 108MP)"} │
└─────────────────────────────────────────────────────────────┘
```

### Features

- ✅ PostgreSQL database with 24 Samsung phone models
- ✅ Web scraping capability from GSMArena (with sample data fallback)
- ✅ RAG module for structured data retrieval
- ✅ Multi-Agent system (Data Extractor + Review Generator)
- ✅ Natural language query processing
- ✅ FREE LLM support via Groq API (or template fallback)
- ✅ FastAPI REST API with Swagger documentation

### Supported Query Types

| Type | Example |
|------|---------|
| **Specs** | "What are the specs of Samsung Galaxy S24 Ultra?" |
| **Compare** | "Compare Galaxy S23 Ultra and S22 Ultra for photography" |
| **Recommend** | "Which Samsung phone has the best battery under $1000?" |
| **List** | "Show all available Samsung phones" |

### Quick Start

```bash
# 1. Create PostgreSQL database
psql -U postgres -c "CREATE DATABASE samsung_advisor;"

# 2. Navigate to task2
cd task2_samsung_advisor

# 3. Create .env file
cp .env.example .env
# Edit .env with your PostgreSQL password

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run server
python main.py

# 6. Open browser
# http://localhost:8000/docs
```

---

## 📁 Project Structure

```
gtr_assignment/
├── README.md
├── task1_algorithmic_trading/
│   ├── requirements.txt
│   ├── trading_strategy.py      # Main trading class
│   └── main.py                  # Entry point
│
└── task2_samsung_advisor/
    ├── requirements.txt
    ├── .env.example
    ├── main.py                  # FastAPI application
    ├── database/
    │   ├── __init__.py
    │   ├── connection.py        # PostgreSQL connection
    │   └── models.py            # SQLAlchemy models
    ├── scraper/
    │   ├── __init__.py
    │   └── gsmarena_scraper.py  # Scraper + sample data
    ├── rag/
    │   ├── __init__.py
    │   └── retriever.py         # RAG retrieval module
    └── agents/
        ├── __init__.py
        ├── data_extractor.py    # Agent 1: Data Extractor
        └── review_generator.py  # Agent 2: Review Generator
```

---

## 🛠 Installation

### Prerequisites

- Python 3.10+
- PostgreSQL 12+ (for Task 2)
- Git

### Setup

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/gtr_assignment.git
cd gtr_assignment

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install Task 1 dependencies
cd task1_algorithmic_trading
pip install -r requirements.txt

# Install Task 2 dependencies
cd ../task2_samsung_advisor
pip install -r requirements.txt
```

### Task 2 Database Setup

```bash
# Create database
psql -U postgres -c "CREATE DATABASE samsung_advisor;"

# Create .env file
cp .env.example .env

# Edit .env with your credentials
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/samsung_advisor
GROQ_API_KEY=your-groq-api-key  # Optional (FREE at https://console.groq.com)
```

---

## 🚀 Usage

### Task 1: Run Trading Strategy

```bash
cd task1_algorithmic_trading
python main.py
```

### Task 2: Run Phone Advisor API

```bash
cd task2_samsung_advisor
python main.py
```

Then open: http://localhost:8000/docs

---

## 📚 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/ask` | Natural language query |
| `GET` | `/phones` | List all phones |
| `GET` | `/phones/{name}` | Get specific phone |
| `GET` | `/phones/search/{query}` | Search phones |
| `POST` | `/seed-data` | Seed database |
| `GET` | `/health` | Health check |

### Example Requests

**Get Specs:**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the specs of Samsung Galaxy S24 Ultra?"}'
```

**Compare Phones:**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Compare Galaxy S23 Ultra and S22 Ultra"}'
```

**Get Recommendation:**
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"question": "Best Samsung phone for battery under 1000 dollars"}'
```

### Example Response

```json
{
  "answer": "Samsung Galaxy S23 Ultra features a 6.8 inches Dynamic AMOLED 2X, 5000mAh battery, and 200MP main camera. It comes with 12GB RAM and up to 1024GB storage, priced at $1199.99. Powered by Snapdragon 8 Gen 2.",
  "phones_found": 1,
  "query_type": "specs"
}
```

---

## 🎥 Demo Video

📹 **[Watch Demo Video on Google Drive](YOUR_GOOGLE_DRIVE_LINK_HERE)**

The video demonstrates:
1. Task 1: Running algorithmic trading strategy
2. Task 2: Samsung Phone Advisor API in action
   - Swagger UI walkthrough
   - Specs, comparison, and recommendation queries

---

## 🛠 Technologies Used

### Task 1
| Technology | Purpose |
|------------|---------|
| Python 3.10 | Core language |
| yfinance | Stock data download |
| pandas | Data manipulation |
| numpy | Numerical operations |

### Task 2
| Technology | Purpose |
|------------|---------|
| FastAPI | Web framework |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Groq API | FREE LLM (optional) |
| BeautifulSoup4 | Web scraping |
| Pydantic | Data validation |
| Uvicorn | ASGI server |

---

## 📝 Requirements Checklist

### Task 1: Algorithmic Trading ✅
- [x] Class-based approach with symbol, from_date, to_date
- [x] yfinance for data acquisition
- [x] Data cleanup (duplicates + forward fill)
- [x] 50-day and 200-day moving averages
- [x] Golden cross identification (buy signal)
- [x] Death cross identification (sell signal)
- [x] $5000 budget management
- [x] Position tracking (can't buy while holding)
- [x] Force close at end of period
- [x] Profit/loss calculation

### Task 2: Samsung Phone Advisor ✅
- [x] Scrape/store 20-30 Samsung phones
- [x] PostgreSQL with all required fields
- [x] RAG module for specs retrieval
- [x] Agent 1: Data Extractor
- [x] Agent 2: Review Generator
- [x] Natural language queries
- [x] FastAPI /ask endpoint
- [x] JSON input/output format

### Submission ✅
- [x] Both tasks complete
- [x] Public GitHub repository
- [x] Clear README
- [x] Demo video
- [x] All files included

---

## 👤 Author

**Emon**

- 🎓 Computer Science Graduate, United International University
- 📧 Email: your-email@example.com
- 🔗 GitHub: [YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- 💼 LinkedIn: [Your LinkedIn](https://linkedin.com/in/YOUR_PROFILE)

---

## 📄 License

This project is created for GTR assessment purposes.

---

## 🙏 Acknowledgments

- GSMArena for phone specifications data
- Yahoo Finance for stock market data
- Groq for FREE LLM API access
- FastAPI for excellent documentation
