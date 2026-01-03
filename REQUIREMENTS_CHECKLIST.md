# ✅ GTR Python Tasks - Requirements Checklist

## 📋 Task 1: Algorithmic Trading Adventure

| # | Requirement | Status | Implementation |
|---|-------------|--------|----------------|
| 1 | **Initializing Class** - Create a class with parameters (symbol, from_date, to_date) | ✅ DONE | `TradingStrategy("AAPL","2018-01-01","2023-12-31")` in `trading_strategy.py` line 22-39 |
| 2 | **Setting the Stage** - Install yfinance library | ✅ DONE | `requirements.txt` includes `yfinance>=0.2.36` |
| 3 | **Data Acquisition** - Download historical data for specified symbol/dates | ✅ DONE | `fetch_data()` method, lines 41-64 |
| 4 | **Data Cleanup** - Filter duplicates and handle NaN with forward fill | ✅ DONE | `clean_data()` method, lines 66-96 |
| 5 | **Analytical Insights** - Compute 50-day and 200-day moving averages | ✅ DONE | `compute_moving_averages()` method, lines 98-131 |
| 6 | **Golden Opportunity** - Identify golden cross (bullish) and take buying position | ✅ DONE | `identify_signals()` lines 133-167, `execute_strategy()` lines 207-234 |
| 7 | **Investment Strategy** - Determine max shares within $5000 budget | ✅ DONE | Line 210: `shares_to_buy = int(self.budget // close_price)` |
| 8 | **Timely Actions** - Sell when golden cross reverses; can't buy while in position | ✅ DONE | Lines 237-263: Sell on death cross; Line 208: `if signal == 1 and self.position == 0` |
| 9 | **Final Touches** - Force close position on last row if still open | ✅ DONE | Lines 265-291: Force sell on `is_last_row` |
| 10 | **Evaluation** - Calculate profits/losses | ✅ DONE | `evaluate_performance()` method, lines 295-353 |

---

## 📋 Task 2: Samsung Phone Advisor

| # | Requirement | Status | Implementation |
|---|-------------|--------|----------------|
| 1 | **Data Collection** - Scrape Samsung phone data (20-30 models) from GSMArena | ✅ DONE | `gsmarena_scraper.py` - 25 phone URLs, `insert_sample_data()` with 24 phones |
| 2 | **PostgreSQL Storage** - Store model name, release date, display, battery, camera, RAM, storage, price | ✅ DONE | `models.py` - `SamsungPhone` model with all required fields |
| 3 | **User Interaction** - Natural language questions | ✅ DONE | `POST /ask` endpoint in `main.py` |
| 4 | **Example Query 1** - "What are the specs of Samsung Galaxy S23 Ultra?" | ✅ DONE | Handled by `specs` query type |
| 5 | **Example Query 2** - "Compare Galaxy S23 Ultra and S22 Ultra for photography" | ✅ DONE | Handled by `comparison` query type |
| 6 | **Example Query 3** - "Which Samsung phone has the best battery under $1000?" | ✅ DONE | Handled by `recommendation` query type |
| 7 | **RAG Module** - Retrieves structured specs from PostgreSQL | ✅ DONE | `rag/retriever.py` - `PhoneRetriever` class |
| 8 | **Agent 1 - Data Extractor** - Pulls relevant phone data based on query | ✅ DONE | `agents/data_extractor.py` - `DataExtractorAgent` class |
| 9 | **Agent 2 - Review Generator** - Generates comparative analysis/recommendations | ✅ DONE | `agents/review_generator.py` - `ReviewGeneratorAgent` class |
| 10 | **Response Composition** - Unify outputs from RAG and agents | ✅ DONE | `main.py` `/ask` endpoint combines both |
| 11 | **FastAPI Endpoint** - `/ask` returns specs, reviews, or comparisons | ✅ DONE | `main.py` line 108-178 |
| 12 | **Input Format** - `{"question": "..."}` | ✅ DONE | `QuestionRequest` Pydantic model |
| 13 | **Output Format** - `{"answer": "..."}` | ✅ DONE | `AnswerResponse` Pydantic model |

---

## 📋 Submission Requirements

| # | Requirement | Status | Notes |
|---|-------------|--------|-------|
| 1 | Must submit both tasks | ✅ DONE | Both Task 1 and Task 2 complete |
| 2 | Public GitHub repository with clear README | ⏳ PENDING | README.md created, need to push to GitHub |
| 3 | Google Drive link to video demonstration | ⏳ PENDING | Need to record demo video |
| 4 | Repository contains all required files/scripts/datasets | ✅ DONE | All files included in zip |
| 5 | Both tasks run successfully and independently | ✅ DONE | Each task has own requirements.txt |
| 6 | Submit GitHub link and video link together | ⏳ PENDING | After creating repo and video |

---

## 🗂️ Project Files Checklist

### Task 1: Algorithmic Trading
- [x] `task1_algorithmic_trading/requirements.txt`
- [x] `task1_algorithmic_trading/trading_strategy.py`
- [x] `task1_algorithmic_trading/main.py`

### Task 2: Samsung Phone Advisor
- [x] `task2_samsung_advisor/requirements.txt`
- [x] `task2_samsung_advisor/.env.example`
- [x] `task2_samsung_advisor/main.py`
- [x] `task2_samsung_advisor/database/__init__.py`
- [x] `task2_samsung_advisor/database/connection.py`
- [x] `task2_samsung_advisor/database/models.py`
- [x] `task2_samsung_advisor/scraper/__init__.py`
- [x] `task2_samsung_advisor/scraper/gsmarena_scraper.py`
- [x] `task2_samsung_advisor/rag/__init__.py`
- [x] `task2_samsung_advisor/rag/retriever.py`
- [x] `task2_samsung_advisor/agents/__init__.py`
- [x] `task2_samsung_advisor/agents/data_extractor.py`
- [x] `task2_samsung_advisor/agents/review_generator.py`

### Root
- [x] `README.md`

---

## ⚠️ Remaining Actions for You

1. **Create GitHub Repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: GTR Python Tasks"
   git remote add origin https://github.com/YOUR_USERNAME/GTR-Python-Tasks.git
   git push -u origin main
   ```

2. **Record Demo Video** showing:
   - Task 1: Running `python main.py` and showing trading results
   - Task 2: Starting FastAPI server, visiting `/docs`, making API calls

3. **Upload Video to Google Drive** and get shareable link

4. **Update README.md** with:
   - Your actual GitHub username
   - Your email
   - Google Drive video link

5. **Submit** both links for evaluation
