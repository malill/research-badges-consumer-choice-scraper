# AmazeScrape Service Specifications

## Overview

AmazeScrape is a Python-based web scraping service designed to extract comprehensive product information from Amazon's search results and product detail pages. The service is built using the Scrapy framework and is specifically designed for research purposes, focusing on consumer choice analysis through badge collection and product data extraction.

## Architecture

### Core Components

The service consists of several key components working together:

1. **Spider Engine** (`AmazonSpider.py`) - Main scraping logic
2. **Data Models** (`items.py`) - Structured data definitions
3. **Processing Pipelines** (`pipelines.py`) - Data transformation and storage
4. **Middleware** (`middlewares.py`) - Request/response processing
5. **Configuration** (`settings.py`) - Service settings and behavior
6. **Data Loader** (`itemloader.py`) - Data extraction utilities
7. **Feed Export** (`feed.py`) - Custom CSV export formatting

### Technology Stack

- **Python 3.11** - Core runtime
- **Scrapy 2.11.0** - Web scraping framework
- **SQLite** - Local database storage
- **Pillow 10.1.0** - Image processing
- **lxml** - HTML/XML parsing

## Service Workflow

### 1. Initialization Phase

The service starts by reading scraping configuration from `res/mock_urls.csv`, which contains:
- Search terms
- Target domains (e.g., amazon.de)
- Search URLs to scrape

### 2. Search Page Processing

For each configured search URL, the spider:

1. **Makes HTTP Request** with randomized user agent
2. **Parses Search Results** using XPath selectors to extract:
   - Product ASIN (Amazon Standard Identification Number)
   - Product name
   - Image URLs
   - Ratings (average and count)
   - Pricing information
   - Delivery details
   - Stock availability
   - Various promotional badges (Prime, Lightning Deals, etc.)
   - Search ranking position

3. **Follows Product Links** to individual product pages for detailed information

### 3. Product Detail Page Processing

For each product page, the spider extracts:

- **Merchant Information**: Seller ID, merchant name, fulfiller details
- **Best Seller Rankings**: Category-specific rankings
- **Rating Distribution**: Percentage breakdown by star ratings (1-5 stars)
- **Customer Reviews**: Top 3 reviews with ratings, titles, and text content
- **Additional Product Details**: Various product-specific attributes

### 4. Data Processing Pipeline

The extracted data flows through three processing stages:

#### Stage 1: Image Pipeline (`AmazonImagePipeline`)
- Downloads product images from URLs
- Stores images in `res/images/` directory
- Generates filename mappings for database storage

#### Stage 2: Item Processing (`AmazonItemPipeline`)
- Cleans and normalizes data (extracts digits from text fields)
- Processes JSON data (badge properties)
- Validates required fields (ASIN presence)
- Handles HTML content extraction (best seller rankings)

#### Stage 3: Database Storage (`SQLitePipeline`)
- Creates SQLite database schema if not exists
- Stores all processed data in `amazescrape.db`
- Handles data serialization (datetime objects)
- Manages database connections and transactions

## Data Model

### AmazonScrapingInfo
Contains metadata about the scraping process:
- `search_term`: The search query used
- `domain`: Target domain (e.g., "de" for Amazon Germany)
- `s_url`: The search URL that was scraped
- `s_timestamp`: When the search was performed

### AmazonItem
Comprehensive product data structure with 50+ fields organized into categories:

#### Search Page Data (PSP)
- **Basic Info**: ASIN, name, display type
- **Visual**: Image URLs and filenames
- **Ratings**: Average rating, review count
- **Pricing**: Current price, strike-through price
- **Ranking**: Search result position
- **Availability**: Delivery info, stock levels
- **Offers**: Alternative pricing, offer counts
- **Badges**: 10+ promotional badges (Prime, Lightning Deals, Coupons, etc.)

#### Product Detail Page Data (PDP)
- **Merchant Info**: Seller details, fulfiller information
- **Rankings**: Best seller category rankings
- **Rating Distribution**: Star rating percentages
- **Reviews**: Top 3 customer reviews with full content

## Anti-Detection Mechanisms

### User Agent Rotation
- Maintains a pool of 6 realistic browser user agents
- Randomly selects different user agents for each request
- Includes Windows, macOS, and Linux browser signatures

### Request Timing
- Implements 2-second delay between requests
- Prevents aggressive scraping patterns
- Reduces likelihood of rate limiting

### Request Configuration
- Disables cookies to avoid session tracking
- Ignores robots.txt (controlled scraping)
- Uses custom headers and request fingerprinting

## Data Storage

### SQLite Database
- **Location**: `res/amazescrape.db`
- **Schema**: Single `amazon_items` table with 50+ columns
- **Data Types**: Optimized for text storage with integer fields for numeric data
- **Indexing**: Automatic primary key management

### CSV Export
- **Location**: `res/feed/amazon_item.csv`
- **Format**: Custom semicolon-separated values
- **Encoding**: UTF-8 for international character support
- **Overwrite**: Each run replaces previous data

### Image Storage
- **Location**: `res/images/`
- **Format**: Original image formats (JPEG, PNG, etc.)
- **Naming**: Original filenames preserved
- **Processing**: Automatic download and local storage

## Configuration

### Scrapy Settings
- **Concurrent Requests**: Configurable (default: 16)
- **Download Delay**: 2 seconds between requests
- **User Agent List**: 6 realistic browser signatures
- **Pipeline Order**: Image → Item Processing → Database
- **Feed Export**: CSV with semicolon delimiter

### Custom Middleware
- **RandomUserAgentMiddleware**: Rotates user agents per request
- **Disabled Default**: Scrapy's default user agent middleware

## Deployment

### System Service (Raspberry Pi)
The service is designed to run as a systemd service on Raspberry Pi:

1. **Service Definition**: `/lib/systemd/system/amazescrape.service`
2. **Startup Script**: `start.sh` for environment activation
3. **Auto-restart**: Configured for automatic restart on failure
4. **Background Operation**: Runs continuously without user interaction

### Service Management Commands
- **Status**: `sudo systemctl status amazescrape.service`
- **Start**: `sudo systemctl start amazescrape.service`
- **Stop**: `sudo systemctl stop amazescrape.service`
- **Logs**: `sudo journalctl -f -u amazescrape.service`

## Error Handling

### Request Failures
- **Fallback Mechanism**: Returns search page data if product page fails
- **Error Logging**: Comprehensive error tracking
- **Graceful Degradation**: Continues processing other items on individual failures

### Data Validation
- **ASIN Requirement**: Items without ASIN are dropped
- **Field Processing**: Safe handling of missing or malformed data
- **Database Errors**: Transaction rollback on insertion failures

## Research Applications

### Consumer Choice Analysis
The service is specifically designed for research into consumer decision-making by collecting:

1. **Promotional Badges**: Various Amazon badges that influence purchasing decisions
2. **Pricing Information**: Current and historical pricing data
3. **Review Data**: Customer sentiment and rating distributions
4. **Merchant Information**: Seller reputation and fulfillment details
5. **Search Rankings**: Position-based visibility analysis

### Data Completeness
- **Dual-Source Data**: Both search results and detailed product pages
- **Temporal Tracking**: Timestamps for all data collection
- **Comprehensive Coverage**: 50+ data points per product
- **Image Assets**: Visual product representations

## Performance Characteristics

### Scalability
- **Concurrent Processing**: Configurable request concurrency
- **Memory Efficient**: Streaming data processing
- **Database Optimization**: Single-table design for fast queries

### Reliability
- **Fault Tolerance**: Individual item failures don't stop the process
- **Data Integrity**: Transaction-based database operations
- **Recovery**: Automatic restart capabilities

## Security Considerations

### Rate Limiting
- Respectful request timing to avoid overwhelming target servers
- User agent rotation to distribute load
- No aggressive concurrent request patterns

### Data Privacy
- No personal information collection
- Public product data only
- Local storage with no external data transmission

## Future Enhancements

### Planned Features
- **Proxy Rotation**: IP address rotation for enhanced anonymity
- **Enhanced Badge Detection**: Additional promotional badge types
- **Real-time Monitoring**: Live scraping status and metrics
- **API Interface**: RESTful API for data access

### Scalability Improvements
- **Distributed Scraping**: Multi-machine deployment
- **Database Migration**: PostgreSQL for larger datasets
- **Caching Layer**: Redis for improved performance
- **Queue Management**: Celery for task distribution

## Dependencies

### Core Requirements
```
Pillow==10.1.0
Scrapy==2.11.0
```

### Development Tools
- **Black**: Code formatting
- **Ruff**: Linting and import sorting
- **MyPy**: Type checking
- **PyRight**: Advanced type analysis

## File Structure

```
research-badges-consumer-choice-scraper/
├── amazescrape/                 # Main Scrapy project
│   ├── amazescrape/
│   │   ├── spiders/
│   │   │   └── AmazonSpider.py  # Main scraping logic
│   │   ├── items.py             # Data models
│   │   ├── pipelines.py         # Data processing
│   │   ├── middlewares.py       # Request/response handling
│   │   ├── settings.py          # Configuration
│   │   ├── itemloader.py        # Data extraction utilities
│   │   └── feed.py              # Custom CSV export
│   └── scrapy.cfg               # Scrapy configuration
├── res/                         # Resources and output
│   ├── images/                  # Downloaded product images
│   ├── feed/                    # CSV export files
│   ├── amazescrape.db           # SQLite database
│   └── mock_urls.csv            # Scraping configuration
├── docs/                        # Documentation
├── tests/                       # Test suite
├── requirements.txt             # Python dependencies
├── pyproject.toml              # Project configuration
└── README.md                    # Project overview
```

This service provides a robust, scalable solution for Amazon product data collection with a focus on research applications in consumer choice analysis and promotional badge effectiveness studies.