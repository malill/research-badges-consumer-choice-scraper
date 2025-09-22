"""
TEST SPIDER - For testing purposes only
This spider is designed for testing and should not be used in production.
It has limited scope and is optimized for fast testing.
"""

import sys
from pathlib import Path

# Add the project root to Python path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from amazescrape.spiders.BaseAmazonSpider import BaseAmazonSpider
from amazescrape.items import AmazonScrapingInfo
import csv


class TestSpider(BaseAmazonSpider):
    """Test spider with limited scope for fast testing."""
    name = "test"
    
    # Test configuration - LIMITED SCOPE FOR TESTING
    MAX_SEARCH_RESULTS = 3  # Only scrape first 3 search results
    MAX_PRODUCT_PAGES = 2   # Only scrape first 2 product detail pages

    def __init__(self, *args, **kwargs):
        '''Initializes the test spider.'''
        super().__init__(*args, **kwargs)
        self.product_pages_processed = 0

    def read_scraping_infos(self):
        '''Reads the test scraping infos from the test CSV file.'''
        filepath = "../tests/fixtures/test_urls.csv"
        try:
            with open(filepath, "r") as f:
                csv_reader = csv.reader(f, delimiter=';')
                next(csv_reader)
                return [AmazonScrapingInfo(*row) for row in csv_reader if row]
        except IOError as e:
            self.logger.error(f"Error reading test file: {e}")
            return []

    def limit_search_results(self, search_results, response):
        '''Limits search results for testing.'''
        limited_results = search_results[:self.MAX_SEARCH_RESULTS]
        self.logger.info(f"TEST: Processing {len(limited_results)} search results (limited from {len(search_results)})")
        return limited_results

    def should_follow_product_page(self, product_url, amazon_item):
        '''Controls whether to follow product pages based on test limits.'''
        if product_url and self.product_pages_processed < self.MAX_PRODUCT_PAGES:
            self.product_pages_processed += 1
            return True
        else:
            self.logger.info(f"TEST: Skipping product page for {amazon_item.s_asin} (limit reached or no URL)")
            return False