from datetime import datetime
import scrapy
from scrapy import Request
from scrapy.http import Response
from amazescrape.itemloader import AmazonItemLoader
from amazescrape.items import AmazonItem, AmazonScrapingInfo
import csv
import time
import re


class AmazonSpider(scrapy.Spider):
    name = "amazon"

    def __init__(self, *args, **kwargs):
        '''Initializes the spider.'''
        super().__init__(*args, **kwargs)
        self.scraping_infos = self.read_scraping_infos()

    def get_xpath_search_mappings(self) -> dict[str, list]:
        '''Returns the mappings of fields to XPath expressions for the search page.

        Returns:
            dict[str, list]: The mappings of fields to XPath expressions for the search page.
        '''
        return {
            # Basic product information
            "s_asin": ["./@data-asin"],
            "s_name": [".//h2//text()"],
            "s_brand": [
                ".//span[@class='a-size-base-plus a-color-base']/text()",
                ".//span[@class='a-size-base a-color-secondary']/text()"
            ],
            "s_model": [
                ".//span[contains(@class, 'a-size-base') and contains(text(), 'Model')]/following-sibling::span/text()"
            ],
            
            # Images
            "image_urls": [".//img[@class='s-image']/@src"],
            
            # Ratings
            "s_rating_avg": [".//span[@class='a-icon-alt']/text()"],
            "s_rating_n": [".//span[@class='a-size-base s-underline-text']/text()"],
            
            # Price information
            "s_price": [".//span[@class='a-price']/span[@class='a-offscreen']/text()"],
            "s_price_strike": [".//span[@data-a-strike='true']/span/text()"],
            "s_price_per_unit": [
                ".//span[@class='a-size-base a-color-secondary']/text()[contains(., 'per')]"
            ],
            "s_currency": [
                ".//span[@class='a-price-symbol']/text()",
                ".//span[@class='a-price']//text()[contains(., '€') or contains(., '$') or contains(., '£')]"
            ],
            
            # Ranking
            "s_rank": ["./@data-index"],
            
            # Enhanced delivery information
            "s_delivery": [".//div[@class='a-row a-size-base a-color-secondary s-align-children-center']//@aria-label"],
            "s_delivery_speed": [
                ".//span[contains(@class, 'a-color-base') and contains(text(), 'delivery')]/text()",
                ".//span[contains(text(), 'Same') or contains(text(), 'Next') or contains(text(), 'Free')]/text()"
            ],
            "s_free_shipping_threshold": [
                ".//span[contains(text(), 'free shipping') or contains(text(), 'versandkostenfrei')]/text()"
            ],
            "s_delivery_date": [
                ".//span[@class='a-color-base']/text()[contains(., 'delivered') or contains(., 'geliefert')]"
            ],
            
            # Enhanced stock and availability
            "s_left_in_stock": [".//span[@class='a-size-base a-color-price']"],
            "s_stock_status": [
                ".//span[contains(@class, 'a-color-base') and (contains(text(), 'In Stock') or contains(text(), 'Out of Stock') or contains(text(), 'Auf Lager') or contains(text(), 'Nicht auf Lager'))]/text()"
            ],
            "s_availability_message": [
                ".//span[@class='a-size-base a-color-secondary']/text()[contains(., 'stock') or contains(., 'lager')]"
            ],
            
            # Other offers
            "s_other_price_min": [
                ".//div[@class='a-section a-spacing-none a-spacing-top-mini']//div[@class='a-row a-size-base a-color-secondary']//span[@class='a-color-base']//text()"
            ],
            "s_other_n": [
                ".//div[@class='a-section a-spacing-none a-spacing-top-mini']//div[@class='a-row a-size-base a-color-secondary']//span[@class='a-declarative']//a//text()"
            ],
            
            # Enhanced badges
            "sb_status_prop": [".//span[@data-component-type='s-status-badge-component']//@data-component-props"],
            "sb_status_text": [".//span[@data-component-type='s-status-badge-component']//@data-csa-c-badge-text"],
            "sb_sponsored": [
                ".//a[contains(@class, 'puis-sponsored-label-text')]//span[@class='a-color-secondary']/text()"
            ],
            "sb_bought_last_month": [
                ".//span[@class='a-size-base a-color-secondary' and contains(text(), '+')]/text()"
            ],
            "sb_lightning_deal": [
                ".//span[@data-a-badge-color='sx-lightning-deal-red']//span[@class='a-badge-text']//text()"
            ],
            "sb_promotion": [
                ".//span[@class='a-size-base s-highlighted-text-padding aok-inline-block s-promotion-highlight-color']/text()"
            ],
            "sb_prime": [
                ".//i[contains(@class, 'a-icon-prime')]/@aria-label",
                ".//span[contains(@class, 'a-icon-prime')]/@aria-label"
            ],
            "sb_coupon": [
                ".//span[@class='s-coupon-unclipped']//span[contains(@class, 's-coupon-highlight-color')]/text()"
            ],
            "sb_amazons_choice": [
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Amazon') and contains(text(), 'Choice')]/text()",
                ".//span[@data-component-type='s-status-badge-component']//span[contains(text(), 'Amazon') and contains(text(), 'Choice')]/text()"
            ],
            "sb_best_seller": [
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Best Seller')]/text()",
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Bestseller')]/text()"
            ],
            "sb_new": [
                ".//span[contains(@class, 'a-badge') and contains(text(), 'New')]/text()",
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Neu')]/text()"
            ],
            "sb_limited_time_deal": [
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Limited')]/text()",
                ".//span[contains(@class, 'a-badge') and contains(text(), 'Deal')]/text()"
            ],
            "sb_save_percentage": [
                ".//span[contains(@class, 'a-badge') and contains(text(), '%') and contains(text(), 'Save')]/text()",
                ".//span[contains(@class, 'a-badge') and contains(text(), '%') and contains(text(), 'sparen')]/text()"
            ],
            "sb_buy_multiple_save": [
                ".//span[contains(text(), 'Buy') and contains(text(), 'Save')]/text()",
                ".//span[contains(text(), 'Kaufen') and contains(text(), 'sparen')]/text()"
            ],
            
            # Other badges
            "sb_other_01": [".//span[@id='BLACK_FRIDAY']/@id"],
            "sb_other_02": [
                ".//span[contains(@class, 'a-badge') and not(contains(text(), 'Amazon')) and not(contains(text(), 'Best')) and not(contains(text(), 'New'))]/text()"
            ],
            "sb_other_03": [
                ".//span[contains(@class, 'a-badge') and not(contains(text(), 'Amazon')) and not(contains(text(), 'Best')) and not(contains(text(), 'New')) and not(contains(text(), 'Limited'))]/text()"
            ],
            
            # Product variations
            "s_color_options": [
                ".//div[@class='a-section a-spacing-none']//span[@class='a-color-base']/text()[contains(., 'Color') or contains(., 'Farbe')]"
            ],
            "s_size_options": [
                ".//div[@class='a-section a-spacing-none']//span[@class='a-color-base']/text()[contains(., 'Size') or contains(., 'Größe')]"
            ],
            "s_bundle_options": [
                ".//span[contains(text(), 'Bundle') or contains(text(), 'Set')]/text()"
            ],
        }

    def get_xpath_product_page_mappings(self) -> dict[str, list]:
        '''Returns the mappings of fields to XPath expressions for the product page.

        Returns:
            dict[str, list]: The mappings of fields to XPath expressions for the product page.
        '''
        return {
            # Basic merchant information
            "p_merchant_id": ["//*[@id='merchantID']/@value"],
            "p_merchant_name": [
                "//div[@id='offer-display-features']//div[@offer-display-feature-name='desktop-merchant-info'][2]//span//text()"
            ],
            "p_fulfiller_name": [
                "//div[@id='offer-display-features']//div[@offer-display-feature-name='desktop-fulfiller-info'][2]//span//text()"
            ],
            
            # Enhanced seller information
            "p_seller_rating": [
                "//div[@id='sellerProfileTriggerId']//span[@class='a-icon-alt']/text()",
                "//div[@id='merchant-info']//span[@class='a-icon-alt']/text()"
            ],
            "p_seller_feedback_score": [
                "//div[@id='sellerProfileTriggerId']//span[@class='a-size-base']/text()",
                "//div[@id='merchant-info']//span[@class='a-size-base']/text()"
            ],
            "p_seller_location": [
                "//div[@id='merchant-info']//span[contains(text(), 'from')]/text()",
                "//div[@id='merchant-info']//span[contains(text(), 'von')]/text()"
            ],
            "p_seller_business_type": [
                "//div[@id='merchant-info']//span[contains(text(), 'Business') or contains(text(), 'Individual')]/text()"
            ],
            "p_seller_response_time": [
                "//div[@id='merchant-info']//span[contains(text(), 'response') or contains(text(), 'Antwort')]/text()"
            ],
            "p_return_policy": [
                "//div[@id='merchant-info']//span[contains(text(), 'return') or contains(text(), 'Rückgabe')]/text()"
            ],
            
            # Best seller rank
            "p_bestseller_rank": [
                "//div[@id='productDetails_db_sections']//table[@id='productDetails_detailBullets_sections1']//th[contains(text(), 'Best')]/following-sibling::td/span",
                "//div[@id='detailBulletsWrapper_feature_div']/ul[1]/li/span[@class='a-list-item']",
            ],
            
            # Enhanced product information
            "p_dimensions": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Dimensions') or contains(text(), 'Abmessungen')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Dimensions') or contains(text(), 'Abmessungen')]/following-sibling::span/text()"
            ],
            "p_weight": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Weight') or contains(text(), 'Gewicht')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Weight') or contains(text(), 'Gewicht')]/following-sibling::span/text()"
            ],
            "p_material": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Material') or contains(text(), 'Material')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Material') or contains(text(), 'Material')]/following-sibling::span/text()"
            ],
            "p_color": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Color') or contains(text(), 'Farbe')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Color') or contains(text(), 'Farbe')]/following-sibling::span/text()"
            ],
            "p_model_number": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Model') or contains(text(), 'Modell')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Model') or contains(text(), 'Modell')]/following-sibling::span/text()"
            ],
            "p_manufacturer": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Manufacturer') or contains(text(), 'Hersteller')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Manufacturer') or contains(text(), 'Hersteller')]/following-sibling::span/text()"
            ],
            "p_warranty": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Warranty') or contains(text(), 'Garantie')]/following-sibling::td/text()",
                "//div[@id='detailBulletsWrapper_feature_div']//span[contains(text(), 'Warranty') or contains(text(), 'Garantie')]/following-sibling::span/text()"
            ],
            
            # Product categories
            "p_main_category": [
                "//div[@id='wayfinding-breadcrumbs_feature_div']//a[@class='a-link-normal a-color-tertiary']/text()"
            ],
            "p_subcategories": [
                "//div[@id='wayfinding-breadcrumbs_feature_div']//a[@class='a-link-normal a-color-tertiary']/text()"
            ],
            "p_category_rankings": [
                "//div[@id='productDetails_db_sections']//table//th[contains(text(), 'Best')]/following-sibling::td/text()"
            ],
            
            # Enhanced shipping and fulfillment
            "p_shipping_options": [
                "//div[@id='delivery-block']//span[@class='a-color-base']/text()",
                "//div[@id='shipping-block']//span[@class='a-color-base']/text()"
            ],
            "p_shipping_costs": [
                "//div[@id='delivery-block']//span[@class='a-color-base']/text()[contains(., '€') or contains(., '$')]",
                "//div[@id='shipping-block']//span[@class='a-color-base']/text()[contains(., '€') or contains(., '$')]"
            ],
            "p_fulfillment_method": [
                "//div[@id='merchant-info']//span[contains(text(), 'Fulfilled') or contains(text(), 'Fulfillment')]/text()"
            ],
            "p_availability_regions": [
                "//div[@id='delivery-block']//span[@class='a-color-base']/text()"
            ],
            
            # Enhanced reviews
            "p_verified_purchase_reviews": [
                "//div[@id='reviews-medley-footer']//span[contains(text(), 'verified') or contains(text(), 'verifiziert')]/text()"
            ],
            "p_recent_review_trend": [
                "//div[@id='reviews-medley-footer']//span[@class='a-size-base']/text()"
            ],
            "p_review_response_rate": [
                "//div[@id='merchant-info']//span[contains(text(), 'response') or contains(text(), 'Antwort')]/text()"
            ],
            
            # Related products
            "p_frequently_bought_together": [
                "//div[@id='frequently-bought-together']//span[@class='a-size-base a-color-base']/text()"
            ],
            "p_similar_products": [
                "//div[@id='similar-products']//span[@class='a-size-base a-color-base']/text()"
            ],
            "p_customers_also_viewed": [
                "//div[@id='customers-also-viewed']//span[@class='a-size-base a-color-base']/text()"
            ],
        }

    def read_scraping_infos(self):
        '''Reads the scraping infos from the CSV file.

        Returns:
            _type_: The scraping infos.
        '''
        filepath = "../res/mock_urls.csv"
        try:
            with open(filepath, "r") as f:
                csv_reader = csv.reader(f, delimiter=';')
                next(csv_reader)
                return [AmazonScrapingInfo(*row) for row in csv_reader if row]
        except IOError as e:
            self.logger.error(f"Error reading file: {e}")
            return []

    def start_requests(self) -> Request:
        '''Returns the initial requests to crawl.

        Returns:
            Request: The initial requests to crawl.

        Yields:
            Iterator[Request]: The initial requests to crawl.
        '''
        for scraping_info in self.scraping_infos:
            yield scrapy.Request(
                url=scraping_info.s_url, callback=self.parse_search_page, meta={"scraping_info": scraping_info}
            )

    def parse_search_page(self, response: Response) -> AmazonItem:
        '''Parses the search page.

        Args:
            response (Response): The response to parse.

        Returns:
            AmazonItem: The scraped item.

        Yields:
            Iterator[AmazonItem]: The scraped item.
        '''
        response.meta.get("scraping_info").s_timestamp = datetime.now()
        search_results = response.xpath(
            "//div[@data-asin and @data-index and @data-uuid and @data-component-type='s-search-result']"
        )

        if not search_results:
            self.logger.warning(f"No search results found on {response.url}")
            return

        self.logger.info(f"Found {len(search_results)} search results on {response.url}")

        for search_result in search_results:
            yield from self.process_search_result(search_result, response)

    def process_search_result(self, search_result, response: Response):
        '''Processes a search result.

        Args:
            search_result (_type_): The search result to process.
            response (Response): The response to parse.

        Yields:
            _type_: The scraped item.
        '''
        amazon_item = self.load_amazon_search_item(search_result, response.meta.get('scraping_info'))
        product_url = self.extract_product_url(search_result, amazon_item)

        if product_url:
            yield response.follow(
                url=product_url,
                callback=self.parse_product_page,
                meta={"amazon_item": amazon_item, "fallback_item": amazon_item, "handle_httpstatus_all": True},
                errback=self.handle_request_failure,
            )

        else:
            yield amazon_item

    def load_amazon_search_item(self, response: Response, scraping_info: AmazonScrapingInfo) -> AmazonItem:
        '''Loads an Amazon item from the search page.

        Args:
            response (Response): The response to parse.
            scraping_info (AmazonScrapingInfo): The scraping info.

        Returns:
            AmazonItem: The scraped item.
        '''
        item_loader = AmazonItemLoader(item=AmazonItem(), selector=response)

        for field, xpath in self.get_xpath_search_mappings().items():
            item_loader.add_xpath(field, xpath)

        if scraping_info:
            item_loader.add_value("search_term", scraping_info.search_term)
            item_loader.add_value("domain", scraping_info.domain)
            item_loader.add_value("s_url", scraping_info.s_url)
            item_loader.add_value("s_timestamp", scraping_info.s_timestamp)

        item_loader.add_value(
            "s_display", "list" if (int('sg-col-20-of-24' in response.xpath("@class").get())) else "grid"
        )
        amazonItem = item_loader.load_item()
        amazonItem.image_urls = [amazonItem.image_urls]  # ImagePipeline expects a list
        
        # Set the image URL from the first image_urls entry
        if amazonItem.image_urls and len(amazonItem.image_urls) > 0:
            amazonItem.s_image_url = amazonItem.image_urls[0]

        return amazonItem

    def extract_product_url(self, search_result, amazon_item):
        '''Extracts the product URL from the search result.

        Args:
            search_result (_type_): The search result to process.
            amazon_item (_type_): The Amazon item.

        Returns:
            _type_: The product URL.
        '''
        product_url = search_result.xpath(".//a[contains(@class, 'a-link-normal')]/@href").get()
        if product_url and "sspa" in product_url:
            return f"/dp/{amazon_item.s_asin}"
        return product_url

    def parse_product_page(self, response: Response) -> AmazonItem:
        '''Parses the product page.

        Args:
            response (Response): The response to parse.

        Returns:
            AmazonItem: The scraped item.

        Yields:
            Iterator[AmazonItem]: The scraped item.
        '''
        start_time = time.time()
        amazon_item = response.meta.get("amazon_item")
        amazon_item.p_timestamp = datetime.now()
        
        if amazon_item:
            amazon_item = self.load_amazon_product_page(amazon_item, response)
            
            # Add scraping metadata
            amazon_item.p_page_load_time = time.time() - start_time
            amazon_item.p_scraping_success = response.status == 200
            
            # Check for bot detection indicators
            bot_indicators = self.detect_bot_indicators(response)
            amazon_item.p_bot_detection_indicators = bot_indicators
            
            yield amazon_item
        else:
            self.logger.error("Amazon item not found in response meta.")

    def load_amazon_product_page(self, amazon_item: AmazonItem, response: Response) -> AmazonItem:
        '''Loads an Amazon item from the product page.

        Args:
            amazon_item (AmazonItem): The Amazon item.
            response (Response): The response to parse.

        Returns:
            AmazonItem: The scraped item.
        '''
        item_loader = AmazonItemLoader(item=amazon_item, selector=response)
        item_loader.add_value("p_url", response.url)

        for field, xpath in self.get_xpath_product_page_mappings().items():
            item_loader.add_xpath(field, xpath)

        amazonItem = item_loader.load_item()
        amazonItem.image_urls = [amazonItem.image_urls]  # ImagePipeline expects a list
        
        # Ensure image URL is set from the first image_urls entry
        if amazonItem.image_urls and len(amazonItem.image_urls) > 0:
            amazonItem.s_image_url = amazonItem.image_urls[0]

        # Initialize review data structures (empty due to Amazon's anti-bot protection)
        # Review data requires browser automation or specialized handling to access
        # Individual reviews and star distributions are loaded dynamically via JavaScript
        amazonItem.p_reviews = []
        amazonItem.p_rating_distribution = {}

        # Process list fields that might be strings
        amazonItem = self.process_list_fields(amazonItem)

        return amazonItem

    def detect_bot_indicators(self, response: Response) -> list:
        '''Detects potential bot detection indicators on the page.

        Args:
            response (Response): The response to analyze.

        Returns:
            list: List of detected bot indicators.
        '''
        indicators = []
        
        # Check for CAPTCHA
        if "captcha" in response.text.lower():
            indicators.append("captcha_detected")
        
        # Check for bot detection messages
        bot_messages = [
            "unusual traffic",
            "automated requests",
            "bot detection",
            "please verify",
            "security check"
        ]
        
        for message in bot_messages:
            if message in response.text.lower():
                indicators.append(f"bot_message_{message.replace(' ', '_')}")
        
        # Check for missing expected elements
        expected_elements = [
            "data-asin",
            "productTitle",
            "priceblock"
        ]
        
        for element in expected_elements:
            if element not in response.text:
                indicators.append(f"missing_element_{element}")
        
        return indicators

    def process_list_fields(self, amazon_item: AmazonItem) -> AmazonItem:
        '''Processes fields that should be lists but might be strings.

        Args:
            amazon_item (AmazonItem): The Amazon item to process.

        Returns:
            AmazonItem: The processed item.
        '''
        list_fields = [
            's_color_options', 's_size_options', 's_bundle_options',
            'p_subcategories', 'p_shipping_options', 'p_shipping_costs',
            'p_availability_regions', 'p_frequently_bought_together',
            'p_similar_products', 'p_customers_also_viewed'
        ]
        
        for field in list_fields:
            value = getattr(amazon_item, field)
            if isinstance(value, str):
                # Split by common delimiters and clean up
                if value:
                    items = re.split(r'[,;|]', value)
                    items = [item.strip() for item in items if item.strip()]
                    setattr(amazon_item, field, items)
                else:
                    setattr(amazon_item, field, [])
        
        return amazon_item

    def handle_request_failure(self, failure):
        '''Handles a request failure.

        Args:
            failure (_type_): The failure.

        Yields:
            _type_: The fallback item.
        '''
        self.logger.error(f"Request failed: {failure.request.url}")
        yield failure.request.meta.get('fallback_item')
