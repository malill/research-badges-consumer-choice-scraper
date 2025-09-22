#!/usr/bin/env python3
"""
Test runner for Amazon scraper
This script provides easy access to the test suite from the project root
"""

import sys
from pathlib import Path

# Add tests directory to path
tests_dir = Path(__file__).parent / "tests"
sys.path.insert(0, str(tests_dir))

def main():
    """Main test runner function"""
    if len(sys.argv) > 1 and sys.argv[1] == "quick":
        # Run quick test
        from quick_test import quick_test
        success = quick_test()
        sys.exit(0 if success else 1)
    else:
        # Run comprehensive test
        from test_scraper import ScraperTester
        tester = ScraperTester()
        success = tester.run_test()
        sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()