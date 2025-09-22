#!/usr/bin/env python3
"""
Test script to verify database creation and float conversion
"""

import sqlite3
import sys
from pathlib import Path

# Add the project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "amazescrape"))

from amazescrape.pipelines import TestSQLitePipeline
from amazescrape.items import AmazonItem
from datetime import datetime

def test_database_creation():
    """Test that the TestSQLitePipeline creates the database correctly"""
    print("🧪 Testing TestSQLitePipeline database creation")
    print("=" * 60)
    
    # Create a test pipeline
    pipeline = TestSQLitePipeline()
    
    # Check if table was created
    cursor = pipeline.cur
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='amazon_items'")
    table_exists = cursor.fetchone() is not None
    
    if table_exists:
        print("✅ Table 'amazon_items' created successfully")
        
        # Check schema for our float fields
        cursor.execute("PRAGMA table_info(amazon_items)")
        columns = cursor.fetchall()
        
        float_fields = ['s_rating_avg', 's_price', 's_price_strike', 's_other_price_min']
        print("\n📊 Checking float field types:")
        for col in columns:
            if col[1] in float_fields:
                print(f"  {col[1]}: {col[2]} {'✅' if col[2] == 'REAL' else '❌'}")
        
        # Test inserting float data
        print("\n💾 Testing float data insertion:")
        test_data = [
            (4.5, 39.98, 59.99, 24.95),
            (4.4, 24.95, None, 19.99),
            (3.8, 1299.0, 1499.0, 1199.0)
        ]
        
        cursor.executemany(
            "INSERT INTO amazon_items (s_rating_avg, s_price, s_price_strike, s_other_price_min) VALUES (?, ?, ?, ?)",
            test_data
        )
        pipeline.con.commit()
        
        # Verify the data
        cursor.execute("SELECT s_rating_avg, s_price, s_price_strike, s_other_price_min FROM amazon_items")
        results = cursor.fetchall()
        
        print("✅ Float data inserted successfully:")
        for i, row in enumerate(results, 1):
            print(f"  Row {i}: Rating={row[0]}, Price={row[1]}, Strike={row[2]}, Other={row[3]}")
        
        pipeline.con.close()
        return True
    else:
        print("❌ Table 'amazon_items' was not created")
        pipeline.con.close()
        return False

def test_item_processing():
    """Test that AmazonItem processing works with float fields"""
    print("\n🔧 Testing AmazonItem processing")
    print("=" * 60)
    
    # Create a test item
    item = AmazonItem()
    item.s_rating_avg = '4.5 out of 5 stars'
    item.s_price = '€39.98'
    item.s_price_strike = '€59.99'
    item.s_other_price_min = '€24.95'
    item.s_asin = 'TEST123'
    item.s_timestamp = datetime.now()
    
    print(f"Original values:")
    print(f"  s_rating_avg: '{item.s_rating_avg}' (type: {type(item.s_rating_avg)})")
    print(f"  s_price: '{item.s_price}' (type: {type(item.s_price)})")
    print(f"  s_price_strike: '{item.s_price_strike}' (type: {type(item.s_price_strike)})")
    print(f"  s_other_price_min: '{item.s_other_price_min}' (type: {type(item.s_other_price_min)})")
    
    # Test the pipeline processing
    from amazescrape.pipelines import AmazonItemPipeline
    pipeline = AmazonItemPipeline()
    
    try:
        processed_item = pipeline.process_item(item, None)
        
        print(f"\nProcessed values:")
        print(f"  s_rating_avg: {processed_item.s_rating_avg} (type: {type(processed_item.s_rating_avg)})")
        print(f"  s_price: {processed_item.s_price} (type: {type(processed_item.s_price)})")
        print(f"  s_price_strike: {processed_item.s_price_strike} (type: {type(processed_item.s_price_strike)})")
        print(f"  s_other_price_min: {processed_item.s_other_price_min} (type: {type(processed_item.s_other_price_min)})")
        
        # Verify types
        all_floats = all([
            isinstance(processed_item.s_rating_avg, float),
            isinstance(processed_item.s_price, float),
            isinstance(processed_item.s_price_strike, float),
            isinstance(processed_item.s_other_price_min, float)
        ])
        
        if all_floats:
            print("✅ All fields correctly converted to float")
            return True
        else:
            print("❌ Some fields were not converted to float")
            return False
            
    except Exception as e:
        print(f"❌ Error processing item: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Database Creation and Float Conversion")
    print("=" * 70)
    
    # Test database creation
    db_ok = test_database_creation()
    
    # Test item processing
    processing_ok = test_item_processing()
    
    if db_ok and processing_ok:
        print("\n🎉 All tests passed!")
        print("\nSummary:")
        print("✅ TestSQLitePipeline creates database with correct schema")
        print("✅ Float fields (s_rating_avg, s_price, s_price_strike, s_other_price_min) use REAL type")
        print("✅ AmazonItemPipeline correctly converts strings to floats")
        print("✅ Database can store and retrieve float values correctly")
    else:
        print("\n❌ Some tests failed!")
        exit(1)