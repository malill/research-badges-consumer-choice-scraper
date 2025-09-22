# Test settings for Amazon scraper
# These settings optimize the scraper for testing purposes

# Scrapy settings
BOT_NAME = 'amazescrape'
SPIDER_MODULES = ['amazescrape.spiders']
NEWSPIDER_MODULE = 'amazescrape.spiders'

# Test-specific settings
DOWNLOAD_DELAY = 1  # Faster for testing
RANDOMIZE_DOWNLOAD_DELAY = 0.5
CONCURRENT_REQUESTS = 1  # Sequential for testing
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# Disable cookies for testing
COOKIES_ENABLED = False

# Test database
TEST_DATABASE_PATH = '../res/test_amazescrape.db'

# Test pipelines - override the default pipelines completely
ITEM_PIPELINES = {
    'amazescrape.pipelines.AmazonImagePipeline': 200,
    'amazescrape.pipelines.AmazonItemPipeline': 300,
    'amazescrape.pipelines.TestSQLitePipeline': 400,
}

# Logging for testing
LOG_LEVEL = 'INFO'
LOG_FILE = '../res/test_scraper.log'

# Disable some features for testing
TELNETCONSOLE_ENABLED = False
EXTENSIONS = {
    'scrapy.extensions.telnet.TelnetConsole': None,
}

# Test-specific user agent
USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'