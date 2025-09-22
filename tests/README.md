# Tests Directory

This directory contains all test-related files for the Amazon scraper project, organized according to Python best practices.

## Directory Structure

```
tests/
├── __init__.py                 # Test package initialization
├── README.md                   # This file
├── quick_test.py              # Quick test script (30 seconds)
├── test_scraper.py            # Comprehensive test suite
├── configs/                   # Test configuration files
│   ├── __init__.py
│   └── test_settings.py       # Scrapy test settings
├── fixtures/                  # Test data and fixtures
│   ├── __init__.py
│   └── test_urls.csv          # Test search URLs
└── spiders/                   # Test spiders
    ├── __init__.py
    └── TestSpider.py          # Limited-scope test spider
```

## Usage

### From Project Root
```bash
# Quick test (30 seconds)
python run_tests.py quick

# Comprehensive test (2 minutes)
python run_tests.py

# Or directly
python tests/quick_test.py
python tests/test_scraper.py
```

### From amazescrape Directory
```bash
cd amazescrape

# Run test spider directly
scrapy crawl test -s SETTINGS_MODULE=tests.configs.test_settings

# With custom settings
scrapy crawl test -s SETTINGS_MODULE=tests.configs.test_settings -s DOWNLOAD_DELAY=0.5
```

## Test Features

- **Limited Scope**: Only scrapes 3 search results and 2 product pages
- **Fast Execution**: Completes in ~30 seconds vs ~3 minutes for full scraper
- **Comprehensive Coverage**: Tests all 60+ enhanced data fields
- **Isolated Environment**: Uses separate test database and configuration
- **Validation**: Checks data quality, schema integrity, and performance

## Test Data

Test data is stored in `fixtures/test_urls.csv`:
```csv
search_term;domain;url
test_product;de;https://www.amazon.de/s?k=test+product
```

## Configuration

Test settings are in `configs/test_settings.py` and include:
- Optimized delays for testing
- Separate test database
- Test-specific logging
- Disabled unnecessary features

## Best Practices Followed

1. **Separation of Concerns**: Test code is completely separate from production code
2. **Proper Imports**: Uses relative imports and proper Python path management
3. **Organized Structure**: Tests are organized by type (spiders, configs, fixtures)
4. **Isolated Environment**: Tests don't interfere with production data
5. **Clear Documentation**: Each component is documented and easy to understand