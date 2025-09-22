import json
import logging
import sqlite3
from pathlib import Path
from urllib.parse import urlparse

from lxml.html import document_fromstring
from scrapy.exceptions import DropItem

from scrapy.pipelines.images import ImagesPipeline
from amazescrape.spiders.AmazonSpider import AmazonSpider
from amazescrape.items import AmazonItem


class AmazonImagePipeline(ImagesPipeline):
    '''Pipeline for downloading images from Amazon.'''

    def file_path(self, request, response=None, info=None, *, item: AmazonItem = None):
        '''Returns the file path for storing the image. The image is stored in the `images` directory. The file name is
        the same as the original file name, that is extracted from the image URL.'''
        original_file_name = Path(urlparse(request.url).path).name
        item.s_image_filename = original_file_name
        return f'{original_file_name}'


class AmazonItemPipeline:
    '''Pipeline for processing scraped values.'''

    def process_item(self, amazon_item: AmazonItem, spider: AmazonSpider) -> AmazonItem:
        '''Processes scraped values.

        Args:
            amazon_item (AmazonItem): The scraped item to process.
            spider (AmazonSpider): The spider that scraped the item.

        Raises:
            DropItem: If there is an error processing the item.
            DropItem: If the item does not have an ASIN.

        Returns:
            AmazonItem: The processed item.
        '''
        try:
            # List of fields to process with get_digits function (integer fields)
            digit_fields = [
                's_rating_n',
                's_left_in_stock',
                's_other_n',
                'sb_bought_last_month',
                'p_verified_purchase_reviews',
            ]

            # List of fields to process with get_float function (float fields)
            float_fields = [
                's_rating_avg',
                's_price',
                's_price_strike',
                's_other_price_min',
            ]

            # Process fields that require digit extraction
            for field in digit_fields:
                if getattr(amazon_item, field) is not None:
                    setattr(amazon_item, field, self.get_digits(getattr(amazon_item, field)))

            # Process fields that require float extraction
            for field in float_fields:
                if getattr(amazon_item, field) is not None:
                    setattr(amazon_item, field, self.get_float(getattr(amazon_item, field)))

            # Special handling for badge type
            if amazon_item.sb_status_prop is not None:
                amazon_item.sb_status_prop = json.loads(amazon_item.sb_status_prop)["badgeType"]

            # Special handling for best seller rank
            if amazon_item.p_bestseller_rank is not None:
                bsr_str = amazon_item.p_bestseller_rank
                doc = document_fromstring(bsr_str)
                amazon_item.p_bestseller_rank = doc.text_content().strip()

            # Ensure ASIN is present
            if not amazon_item.s_asin:
                raise DropItem("Missing ASIN in item")

        except Exception as e:
            logging.error(f"Error processing item: {e}")
            raise DropItem(f"Error processing item: {e}")

        return amazon_item

    def get_digits(self, text_content: str) -> str:
        '''Extracts digits from a string.

        Args:
            text_content (str): The string to extract digits from.

        Returns:
            str: The extracted digits.
        '''
        return ''.join(filter(lambda x: x.isdigit(), text_content))

    def get_float(self, text_content: str) -> float | None:
        '''Extracts a float value from a string, handling various formats.

        Args:
            text_content (str): The string to extract float from.

        Returns:
            float | None: The extracted float value, or None if no valid float found.
        '''
        import re
        
        if not text_content:
            return None
            
        # For ratings like "4.5 out of 5 stars", extract the first number
        if 'out of' in text_content.lower() or 'stars' in text_content.lower():
            # Extract the first decimal number
            match = re.search(r'(\d+\.?\d*)', text_content)
            if match:
                return float(match.group(1))
        
        # For prices like "€39.98" or "$24.95", extract the number part
        # Remove currency symbols and extract the number
        price_match = re.search(r'[\d,]+\.?\d*', text_content.replace(',', ''))
        if price_match:
            return float(price_match.group(0))
        
        # Fallback: try to extract any decimal number
        number_match = re.search(r'(\d+\.?\d*)', text_content)
        if number_match:
            return float(number_match.group(1))
        
        return None


class SQLitePipeline:
    def __init__(self) -> None:
        '''Initializes the SQLite pipeline.'''
        self.con = sqlite3.connect('../res/amazescrape.db')
        self.cur = self.con.cursor()
        self.create_table()

    def create_table(self) -> None:
        '''Creates the database table if it does not exist.'''
        self.cur.execute(
            """
            CREATE TABLE IF NOT EXISTS amazon_items(
                search_term TEXT,
                domain TEXT,
                s_url TEXT,
                s_timestamp TEXT,
                s_asin TEXT,
                s_name TEXT,
                s_brand TEXT,
                s_model TEXT,
                s_image_filename TEXT,
                s_image_url TEXT,
                s_display TEXT,
                s_rating_avg REAL,
                s_rating_n INTEGER,
                s_price REAL,
                s_price_strike REAL,
                s_price_per_unit TEXT,
                s_currency TEXT,
                s_rank INTEGER,
                s_delivery TEXT,
                s_delivery_speed TEXT,
                s_free_shipping_threshold TEXT,
                s_delivery_date TEXT,
                s_left_in_stock INTEGER,
                s_stock_status TEXT,
                s_availability_message TEXT,
                s_other_price_min REAL,
                s_other_n INTEGER,
                sb_status_prop TEXT,
                sb_status_text TEXT,
                sb_sponsored TEXT,
                sb_bought_last_month TEXT,
                sb_lightning_deal TEXT,
                sb_promotion TEXT,
                sb_prime TEXT,
                sb_coupon TEXT,
                sb_amazons_choice TEXT,
                sb_best_seller TEXT,
                sb_new TEXT,
                sb_limited_time_deal TEXT,
                sb_save_percentage TEXT,
                sb_buy_multiple_save TEXT,
                sb_other_01 TEXT,
                sb_other_02 TEXT,
                sb_other_03 TEXT,
                s_color_options TEXT,
                s_size_options TEXT,
                s_bundle_options TEXT,
                p_url TEXT,
                p_timestamp TEXT,
                p_fulfiller_name TEXT,
                p_merchant_id TEXT,
                p_merchant_name TEXT,
                p_seller_rating TEXT,
                p_seller_feedback_score TEXT,
                p_seller_location TEXT,
                p_seller_business_type TEXT,
                p_seller_response_time TEXT,
                p_return_policy TEXT,
                p_bestseller_rank TEXT,
                p_dimensions TEXT,
                p_weight TEXT,
                p_material TEXT,
                p_color TEXT,
                p_model_number TEXT,
                p_manufacturer TEXT,
                p_warranty TEXT,
                p_main_category TEXT,
                p_subcategories TEXT,
                p_category_rankings TEXT,
                p_shipping_options TEXT,
                p_shipping_costs TEXT,
                p_fulfillment_method TEXT,
                p_availability_regions TEXT,
                p_reviews TEXT,
                p_rating_distribution TEXT,
                p_verified_purchase_reviews INTEGER,
                p_recent_review_trend TEXT,
                p_review_response_rate TEXT,
                p_frequently_bought_together TEXT,
                p_similar_products TEXT,
                p_customers_also_viewed TEXT,
                p_page_load_time REAL,
                p_scraping_success BOOLEAN,
                p_bot_detection_indicators TEXT
            )
            """
        )

    def process_item(self, amazon_item: AmazonItem, spider: AmazonSpider) -> AmazonItem:
        '''Inserts scraped item into database.

        Args:
            amazon_item (AmazonItem): The scraped item to insert into the database.
            spider (AmazonSpider): The spider that scraped the item.

        Raises:
            DropItem: If there is an error inserting the item into the database.

        Returns:
            AmazonItem: The persisted item.
        '''
        try:
            # Serialize list and datetime fields
            s_timestamp = amazon_item.s_timestamp.isoformat() if amazon_item.s_timestamp else None
            p_timestamp = amazon_item.p_timestamp.isoformat() if amazon_item.p_timestamp else None

            # Prepare data for insertion
            item_data = {
                'search_term': amazon_item.search_term,
                'domain': amazon_item.domain,
                's_url': amazon_item.s_url,
                's_timestamp': s_timestamp,
                's_asin': amazon_item.s_asin,
                's_name': amazon_item.s_name,
                's_brand': amazon_item.s_brand,
                's_model': amazon_item.s_model,
                's_image_filename': amazon_item.s_image_filename,
                's_image_url': amazon_item.s_image_url,
                's_display': amazon_item.s_display,
                's_rating_avg': amazon_item.s_rating_avg,
                's_rating_n': amazon_item.s_rating_n,
                's_price': amazon_item.s_price,
                's_price_strike': amazon_item.s_price_strike,
                's_price_per_unit': amazon_item.s_price_per_unit,
                's_currency': amazon_item.s_currency,
                's_rank': amazon_item.s_rank,
                's_delivery': amazon_item.s_delivery,
                's_delivery_speed': amazon_item.s_delivery_speed,
                's_free_shipping_threshold': amazon_item.s_free_shipping_threshold,
                's_delivery_date': amazon_item.s_delivery_date,
                's_left_in_stock': amazon_item.s_left_in_stock,
                's_stock_status': amazon_item.s_stock_status,
                's_availability_message': amazon_item.s_availability_message,
                's_other_price_min': amazon_item.s_other_price_min,
                's_other_n': amazon_item.s_other_n,
                'sb_status_prop': amazon_item.sb_status_prop,
                'sb_status_text': amazon_item.sb_status_text,
                'sb_sponsored': amazon_item.sb_sponsored,
                'sb_bought_last_month': amazon_item.sb_bought_last_month,
                'sb_lightning_deal': amazon_item.sb_lightning_deal,
                'sb_promotion': amazon_item.sb_promotion,
                'sb_prime': amazon_item.sb_prime,
                'sb_coupon': amazon_item.sb_coupon,
                'sb_amazons_choice': amazon_item.sb_amazons_choice,
                'sb_best_seller': amazon_item.sb_best_seller,
                'sb_new': amazon_item.sb_new,
                'sb_limited_time_deal': amazon_item.sb_limited_time_deal,
                'sb_save_percentage': amazon_item.sb_save_percentage,
                'sb_buy_multiple_save': amazon_item.sb_buy_multiple_save,
                'sb_other_01': amazon_item.sb_other_01,
                'sb_other_02': amazon_item.sb_other_02,
                'sb_other_03': amazon_item.sb_other_03,
                's_color_options': json.dumps(amazon_item.s_color_options) if amazon_item.s_color_options else '[]',
                's_size_options': json.dumps(amazon_item.s_size_options) if amazon_item.s_size_options else '[]',
                's_bundle_options': json.dumps(amazon_item.s_bundle_options) if amazon_item.s_bundle_options else '[]',
                'p_url': amazon_item.p_url,
                'p_timestamp': p_timestamp,
                'p_fulfiller_name': amazon_item.p_fulfiller_name,
                'p_merchant_id': amazon_item.p_merchant_id,
                'p_merchant_name': amazon_item.p_merchant_name,
                'p_seller_rating': amazon_item.p_seller_rating,
                'p_seller_feedback_score': amazon_item.p_seller_feedback_score,
                'p_seller_location': amazon_item.p_seller_location,
                'p_seller_business_type': amazon_item.p_seller_business_type,
                'p_seller_response_time': amazon_item.p_seller_response_time,
                'p_return_policy': amazon_item.p_return_policy,
                'p_bestseller_rank': amazon_item.p_bestseller_rank,
                'p_dimensions': amazon_item.p_dimensions,
                'p_weight': amazon_item.p_weight,
                'p_material': amazon_item.p_material,
                'p_color': amazon_item.p_color,
                'p_model_number': amazon_item.p_model_number,
                'p_manufacturer': amazon_item.p_manufacturer,
                'p_warranty': amazon_item.p_warranty,
                'p_main_category': amazon_item.p_main_category,
                'p_subcategories': json.dumps(amazon_item.p_subcategories) if amazon_item.p_subcategories else '[]',
                'p_category_rankings': json.dumps(amazon_item.p_category_rankings) if amazon_item.p_category_rankings else '{}',
                'p_shipping_options': json.dumps(amazon_item.p_shipping_options) if amazon_item.p_shipping_options else '[]',
                'p_shipping_costs': json.dumps(amazon_item.p_shipping_costs) if amazon_item.p_shipping_costs else '[]',
                'p_fulfillment_method': amazon_item.p_fulfillment_method,
                'p_availability_regions': json.dumps(amazon_item.p_availability_regions) if amazon_item.p_availability_regions else '[]',
                'p_reviews': json.dumps(amazon_item.p_reviews) if amazon_item.p_reviews else '[]',
                'p_rating_distribution': json.dumps(amazon_item.p_rating_distribution) if amazon_item.p_rating_distribution else '{}',
                'p_verified_purchase_reviews': amazon_item.p_verified_purchase_reviews,
                'p_recent_review_trend': amazon_item.p_recent_review_trend,
                'p_review_response_rate': amazon_item.p_review_response_rate,
                'p_frequently_bought_together': json.dumps(amazon_item.p_frequently_bought_together) if amazon_item.p_frequently_bought_together else '[]',
                'p_similar_products': json.dumps(amazon_item.p_similar_products) if amazon_item.p_similar_products else '[]',
                'p_customers_also_viewed': json.dumps(amazon_item.p_customers_also_viewed) if amazon_item.p_customers_also_viewed else '[]',
                'p_page_load_time': amazon_item.p_page_load_time,
                'p_scraping_success': amazon_item.p_scraping_success,
                'p_bot_detection_indicators': json.dumps(amazon_item.p_bot_detection_indicators) if amazon_item.p_bot_detection_indicators else '[]',
            }

            # Construct query with parameter substitution
            fields = ', '.join(item_data.keys())
            placeholders = ', '.join('?' * len(item_data))
            query = f"INSERT INTO amazon_items ({fields}) VALUES ({placeholders})"

            # Execute the query
            self.cur.execute(query, tuple(item_data.values()))
            self.con.commit()

        except sqlite3.DatabaseError as e:
            logging.error(f"Error inserting item into database: {e}")
            raise DropItem(f"Error inserting item into database: {e}")

        return amazon_item

    def close_spider(self, spider: AmazonSpider) -> None:
        '''Closes the database connection.

        Args:
            spider (AmazonSpider): The spider that scraped the item.
        '''
        self.con.close()


class TestSQLitePipeline(SQLitePipeline):
    '''Test version of SQLite pipeline that uses a separate test database.'''
    
    def __init__(self) -> None:
        '''Initializes the test SQLite pipeline.'''
        self.con = sqlite3.connect('../res/test_amazescrape.db')
        self.cur = self.con.cursor()
        self.create_table()
        
    def process_item(self, amazon_item: AmazonItem, spider) -> AmazonItem:
        '''Processes item for testing with additional logging.'''
        try:
            result = super().process_item(amazon_item, spider)
            logging.info(f"Test: Successfully processed item {amazon_item.s_asin}")
            return result
        except Exception as e:
            logging.error(f"Test: Error processing item {amazon_item.s_asin}: {e}")
            raise