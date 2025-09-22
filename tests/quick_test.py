#!/usr/bin/env python3
"""
Quick test script for Amazon scraper
This script runs a minimal test to verify basic functionality
"""

import os
import sys
import subprocess
from pathlib import Path


def quick_test():
    """Run a quick test of the scraper"""
    print("⚡ Quick Test - Amazon Scraper")
    print("=" * 40)
    
    project_root = Path(__file__).parent.parent
    amazescrape_dir = project_root / "amazescrape"
    
    # Change to amazescrape directory
    os.chdir(amazescrape_dir)
    
    try:
        print("🕷️  Running test spider (limited scope)...")
        
        # Run with minimal settings
        cmd = [
            "scrapy", "crawl", "test",
            "-s", "SETTINGS_MODULE=tests.configs.test_settings",
            "-s", "DOWNLOAD_DELAY=0.5",
            "-s", "LOG_LEVEL=WARNING"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        
        if result.returncode == 0:
            print("✅ Quick test passed!")
            
            # Check if test database was created
            test_db = project_root / "res" / "test_amazescrape.db"
            if test_db.exists():
                print(f"📊 Test database created: {test_db}")
                
                # Quick database check
                import sqlite3
                conn = sqlite3.connect(test_db)
                cursor = conn.cursor()
                count = cursor.execute("SELECT COUNT(*) FROM amazon_items").fetchone()[0]
                conn.close()
                
                print(f"📈 Items scraped: {count}")
                
                if count > 0:
                    print("🎉 Quick test successful!")
                    return True
                else:
                    print("⚠️  No items were scraped")
                    return False
            else:
                print("❌ Test database not found")
                return False
        else:
            print(f"❌ Quick test failed (return code: {result.returncode})")
            if result.stderr:
                print("Error output:", result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Quick test timed out")
        return False
    except Exception as e:
        print(f"❌ Error during quick test: {e}")
        return False
    finally:
        # Change back to project root
        os.chdir(project_root)


if __name__ == "__main__":
    success = quick_test()
    sys.exit(0 if success else 1)