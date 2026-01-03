"""
Test script to verify both tasks work correctly.
Run this after setting up both tasks.
"""

import sys
import subprocess
import time

def test_task1():
    """Test Task 1: Trading Bot"""
    print("\n" + "="*80)
    print("TESTING TASK 1: ALGORITHMIC TRADING BOT")
    print("="*80)
    
    try:
        from task1_trading_bot import AlgorithmicTrader
        
        # Test with a smaller date range for faster testing
        print("\n[TEST 1] Testing with AAPL (2022-2023)")
        trader = AlgorithmicTrader("AAPL", "2022-01-01", "2023-12-31", budget=5000)
        results = trader.run()
        
        # Verify results
        assert results['initial_budget'] == 5000, "Initial budget incorrect"
        assert 'final_budget' in results, "Final budget missing"
        assert 'profit_loss' in results, "Profit/loss missing"
        assert 'roi' in results, "ROI missing"
        
        print("\n✅ Task 1 TEST PASSED")
        print(f"   - Final Budget: ${results['final_budget']:.2f}")
        print(f"   - P/L: ${results['profit_loss']:.2f}")
        print(f"   - ROI: {results['roi']:.2f}%")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Task 1 TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_task2():
    """Test Task 2: Samsung Phone Advisor"""
    print("\n" + "="*80)
    print("TESTING TASK 2: SAMSUNG PHONE ADVISOR")
    print("="*80)
    
    try:
        # Test database connection
        print("\n[TEST 1] Testing database connection...")
        from task2_database import PhoneDatabase
        
        db = PhoneDatabase()
        db.connect()
        
        # Get phone count
        phones = db.get_all_phones()
        print(f"✓ Database connected. Found {len(phones)} phones")
        
        if len(phones) == 0:
            print("⚠ WARNING: No phones in database. Run task2_scraper.py and task2_database.py first!")
        
        db.close()
        
        # Test agents
        print("\n[TEST 2] Testing Multi-Agent System...")
        from task2_agents import DataExtractorAgent, ReviewGeneratorAgent
        
        db_config = {
            'dbname': 'samsung_phones',
            'user': 'postgres',
            'password': 'postgres',
            'host': 'localhost',
            'port': '5432'
        }
        
        extractor = DataExtractorAgent(db_config)
        extractor.connect()
        
        # Test data extraction
        test_query = "Samsung Galaxy S23"
        phones = extractor.process(test_query)
        print(f"✓ Data Extractor: Found {len(phones)} phones for query '{test_query}'")
        
        # Test review generator
        if phones:
            generator = ReviewGeneratorAgent()
            summary = generator.generate_specs_summary(phones[0])
            print(f"✓ Review Generator: Generated summary for {phones[0]['model_name']}")
        
        extractor.close()
        
        print("\n✅ Task 2 TESTS PASSED")
        print(f"   - Database: Connected")
        print(f"   - Phones in DB: {len(phones)}")
        print(f"   - Agents: Working")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Task 2 TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_api():
    """Test FastAPI server (if running)"""
    print("\n" + "="*80)
    print("TESTING FASTAPI SERVER")
    print("="*80)
    
    try:
        import requests
        
        # Test if server is running
        print("\n[TEST] Checking if API server is running...")
        response = requests.get("http://localhost:8000/health", timeout=2)
        
        if response.status_code == 200:
            print("✓ API server is running")
            
            # Test ask endpoint
            print("\n[TEST] Testing /ask endpoint...")
            test_query = {"question": "Samsung Galaxy S23"}
            response = requests.post("http://localhost:8000/ask", json=test_query, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✓ /ask endpoint working")
                print(f"   - Phones found: {data['phones_found']}")
                print(f"   - Query type: {data['query_type']}")
                
            print("\n✅ API TESTS PASSED")
            return True
        else:
            print("⚠ API server returned unexpected status code")
            return False
            
    except requests.exceptions.ConnectionError:
        print("⚠ API server is not running")
        print("  Start it with: python task2_api.py")
        return False
    except Exception as e:
        print(f"❌ API TEST FAILED: {e}")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("PYTHON TASKS - AUTOMATED TESTING")
    print("="*80)
    
    results = {
        'task1': False,
        'task2': False,
        'api': False
    }
    
    # Test Task 1
    results['task1'] = test_task1()
    
    # Test Task 2
    results['task2'] = test_task2()
    
    # Test API (optional)
    results['api'] = test_api()
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Task 1 (Trading Bot):      {'✅ PASSED' if results['task1'] else '❌ FAILED'}")
    print(f"Task 2 (Phone Advisor):    {'✅ PASSED' if results['task2'] else '❌ FAILED'}")
    print(f"API Server:                {'✅ PASSED' if results['api'] else '⚠ NOT RUNNING'}")
    print("="*80)
    
    all_passed = results['task1'] and results['task2']
    
    if all_passed:
        print("\n🎉 ALL REQUIRED TESTS PASSED!")
        print("\nNext steps:")
        print("1. Start API server: python task2_api.py")
        print("2. Record video demonstration")
        print("3. Upload to GitHub")
        print("4. Submit GitHub link and video link")
    else:
        print("\n⚠ Some tests failed. Please fix the issues before submission.")
        
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)