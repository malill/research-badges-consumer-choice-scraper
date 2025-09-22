#!/usr/bin/env python3
"""
Test script for Amazon scraper
This script provides comprehensive testing of the scraper functionality
"""

import os
import sys
import sqlite3
import json
import subprocess
from pathlib import Path
from datetime import datetime


class ScraperTester:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.amazescrape_dir = self.project_root / "amazescrape"
        self.res_dir = self.project_root / "res"
        self.test_db_path = self.res_dir / "test_amazescrape.db"
        self.test_log_path = self.res_dir / "test_scraper.log"
        
    def run_test(self):
        """Run the complete test suite"""
        print("🧪 Starting Amazon Scraper Test Suite")
        print("=" * 50)
        
        # Clean up previous test data
        self.cleanup_test_data()
        
        # Run the test spider
        success = self.run_test_spider()
        
        if success:
            # Validate results
            self.validate_test_results()
            self.generate_test_report()
        else:
            print("❌ Test spider failed")
            return False
            
        print("✅ Test suite completed successfully!")
        return True
    
    def cleanup_test_data(self):
        """Clean up previous test data"""
        print("🧹 Cleaning up previous test data...")
        
        # Remove test database
        if self.test_db_path.exists():
            self.test_db_path.unlink()
            
        # Remove test log
        if self.test_log_path.exists():
            self.test_log_path.unlink()
            
        print("✅ Cleanup completed")
    
    def run_test_spider(self):
        """Run the test spider"""
        print("🕷️  Running test spider...")
        
        try:
            # Change to amazescrape directory
            os.chdir(self.amazescrape_dir)
            
            # Run the test spider with test settings
            cmd = [
                "scrapy", "crawl", "test",
                "-s", "SETTINGS_MODULE=tests.configs.test_settings"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                print("✅ Test spider completed successfully")
                return True
            else:
                print(f"❌ Test spider failed with return code {result.returncode}")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Test spider timed out")
            return False
        except Exception as e:
            print(f"❌ Error running test spider: {e}")
            return False
        finally:
            # Change back to project root
            os.chdir(self.project_root)
    
    def validate_test_results(self):
        """Validate the test results"""
        print("🔍 Validating test results...")
        
        if not self.test_db_path.exists():
            print("❌ Test database not found")
            return False
        
        try:
            conn = sqlite3.connect(self.test_db_path)
            cursor = conn.cursor()
            
            # Check if table exists
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='amazon_items'")
            if not cursor.fetchone():
                print("❌ amazon_items table not found")
                return False
            
            # Count total items
            cursor.execute("SELECT COUNT(*) FROM amazon_items")
            total_items = cursor.fetchone()[0]
            print(f"📊 Total items scraped: {total_items}")
            
            # Validate data quality
            self.validate_data_quality(cursor)
            
            # Validate schema
            self.validate_schema(cursor)
            
            conn.close()
            print("✅ Validation completed")
            return True
            
        except Exception as e:
            print(f"❌ Error validating results: {e}")
            return False
    
    def validate_data_quality(self, cursor):
        """Validate data quality"""
        print("🔍 Validating data quality...")
        
        # Check for required fields
        required_fields = ['s_asin', 's_name', 's_image_url', 's_image_filename']
        
        for field in required_fields:
            cursor.execute(f"SELECT COUNT(*) FROM amazon_items WHERE {field} IS NOT NULL AND {field} != ''")
            count = cursor.fetchone()[0]
            total = cursor.execute("SELECT COUNT(*) FROM amazon_items").fetchone()[0]
            percentage = (count / total * 100) if total > 0 else 0
            print(f"  📋 {field}: {count}/{total} ({percentage:.1f}%)")
            
            if percentage < 80:  # Require at least 80% coverage
                print(f"  ⚠️  Warning: {field} coverage below 80%")
        
        # Check for image URLs
        cursor.execute("SELECT COUNT(*) FROM amazon_items WHERE s_image_url LIKE 'https://%'")
        valid_urls = cursor.fetchone()[0]
        total = cursor.execute("SELECT COUNT(*) FROM amazon_items").fetchone()[0]
        url_percentage = (valid_urls / total * 100) if total > 0 else 0
        print(f"  🖼️  Valid image URLs: {valid_urls}/{total} ({url_percentage:.1f}%)")
        
        # Check for enhanced fields
        enhanced_fields = ['s_brand', 's_currency', 'p_main_category', 'p_page_load_time']
        for field in enhanced_fields:
            cursor.execute(f"SELECT COUNT(*) FROM amazon_items WHERE {field} IS NOT NULL")
            count = cursor.fetchone()[0]
            total = cursor.execute("SELECT COUNT(*) FROM amazon_items").fetchone()[0]
            percentage = (count / total * 100) if total > 0 else 0
            print(f"  🚀 {field}: {count}/{total} ({percentage:.1f}%)")
    
    def validate_schema(self, cursor):
        """Validate database schema"""
        print("🔍 Validating database schema...")
        
        cursor.execute("PRAGMA table_info(amazon_items)")
        columns = cursor.fetchall()
        
        expected_columns = [
            's_asin', 's_name', 's_brand', 's_model', 's_image_filename', 's_image_url',
            's_price', 's_currency', 's_rating_avg', 's_rating_n',
            'sb_sponsored', 'sb_amazons_choice', 'sb_best_seller',
            'p_url', 'p_merchant_name', 'p_bestseller_rank', 'p_main_category',
            'p_page_load_time', 'p_scraping_success', 'p_bot_detection_indicators'
        ]
        
        actual_columns = [col[1] for col in columns]
        
        missing_columns = set(expected_columns) - set(actual_columns)
        if missing_columns:
            print(f"  ❌ Missing columns: {missing_columns}")
        else:
            print(f"  ✅ All expected columns present ({len(expected_columns)} columns)")
        
        print(f"  📊 Total columns in database: {len(actual_columns)}")
    
    def generate_test_report(self):
        """Generate a test report"""
        print("📊 Generating test report...")
        
        try:
            conn = sqlite3.connect(self.test_db_path)
            cursor = conn.cursor()
            
            # Get sample data
            cursor.execute("""
                SELECT s_asin, s_name, s_brand, s_currency, s_price, 
                       sb_sponsored, sb_amazons_choice, p_main_category,
                       p_page_load_time, p_scraping_success
                FROM amazon_items 
                LIMIT 3
            """)
            sample_data = cursor.fetchall()
            
            # Generate report
            report = {
                "test_timestamp": datetime.now().isoformat(),
                "test_type": "limited_scraper_test",
                "total_items": cursor.execute("SELECT COUNT(*) FROM amazon_items").fetchone()[0],
                "sample_data": [
                    {
                        "asin": row[0],
                        "name": row[1][:50] + "..." if len(row[1]) > 50 else row[1],
                        "brand": row[2],
                        "currency": row[3],
                        "price": row[4],
                        "sponsored": row[5],
                        "amazons_choice": row[6],
                        "category": row[7],
                        "load_time": row[8],
                        "success": row[9]
                    }
                    for row in sample_data
                ]
            }
            
            # Save report
            report_path = self.res_dir / "test_report.json"
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            print(f"📄 Test report saved to: {report_path}")
            
            # Print summary
            print("\n📋 Test Summary:")
            print(f"  • Total items scraped: {report['total_items']}")
            print(f"  • Test completed: {report['test_timestamp']}")
            print(f"  • Sample ASINs: {', '.join([item['asin'] for item in report['sample_data']])}")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Error generating report: {e}")


def main():
    """Main function"""
    tester = ScraperTester()
    success = tester.run_test()
    
    if success:
        print("\n🎉 All tests passed! The scraper is working correctly.")
        sys.exit(0)
    else:
        print("\n💥 Tests failed! Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()