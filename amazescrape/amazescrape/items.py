# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AmazonScrapingInfo:
    """Contains information about the scraping process."""

    search_term: str | None = field(default=None)
    domain: str | None = field(default=None)
    s_url: str | None = field(default=None)
    s_timestamp: datetime | None = field(default=None)


@dataclass
class AmazonItem:
    '''Contains information about a single product.'''

    # PRODUCT SEARCH PAGE (PSP) INFORMATION
    # Scraping information
    search_term: str | None = field(default=None)
    domain: str | None = field(default=None)
    s_url: str | None = field(default=None)
    s_timestamp: datetime | None = field(default=None)

    # Basic info about the product
    s_asin: str | None = field(default=None)
    s_name: str | None = field(default=None)
    s_brand: str | None = field(default=None)
    s_model: str | None = field(default=None)

    # Image
    image_urls: list[str] | None = field(default=None)  # Needed for scrapy ImagesPipeline
    images: None = field(default=None)  # Needed for scrapy ImagesPipeline
    s_image_filename: str | None = field(default=None)
    s_image_url: str | None = field(default=None)

    # List or grid
    s_display: str | None = field(default=None)

    # Rating
    s_rating_avg: float | None = field(default=None)
    s_rating_n: str | None = field(default=None)

    # Price
    s_price: float | None = field(default=None)
    s_price_strike: float | None = field(default=None)
    s_price_per_unit: str | None = field(default=None)
    s_currency: str | None = field(default=None)

    # Page ranking
    s_rank: str | None = field(default=None)

    # Delivery info
    s_delivery: str | None = field(default=None)
    s_delivery_speed: str | None = field(default=None)
    s_free_shipping_threshold: str | None = field(default=None)
    s_delivery_date: str | None = field(default=None)

    # Stock and availability
    s_left_in_stock: str | None = field(default=None)
    s_stock_status: str | None = field(default=None)
    s_availability_message: str | None = field(default=None)

    # Other offers
    s_other_price_min: str | None = field(default=None)
    s_other_n: str | None = field(default=None)

    # Enhanced Badges
    sb_status_prop: str | None = field(default=None)
    sb_status_text: str | None = field(default=None)
    sb_sponsored: str | None = field(default=None)
    sb_bought_last_month: str | None = field(default=None)
    sb_lightning_deal: str | None = field(default=None)
    sb_promotion: str | None = field(default=None)
    sb_prime: str | None = field(default=None)
    sb_coupon: str | None = field(default=None)
    sb_amazons_choice: str | None = field(default=None)
    sb_best_seller: str | None = field(default=None)
    sb_new: str | None = field(default=None)
    sb_limited_time_deal: str | None = field(default=None)
    sb_save_percentage: str | None = field(default=None)
    sb_buy_multiple_save: str | None = field(default=None)

    # Other badges
    sb_other_01: str | None = field(default=None)
    sb_other_02: str | None = field(default=None)
    sb_other_03: str | None = field(default=None)

    # Product variations
    s_color_options: list = field(default_factory=list)
    s_size_options: list = field(default_factory=list)
    s_bundle_options: list = field(default_factory=list)

    # PRODUCT DETAIL PAGE (PDP) INFORMATION
    # Basic information
    p_url: str | None = field(default=None)
    p_timestamp: datetime | None = field(default=None)

    # Buy box
    p_fulfiller_name: str | None = field(default=None)  # "Versand", "Dispatches from"
    p_merchant_id: str | None = field(default=None)  # aka seller_id
    p_merchant_name: str | None = field(default=None)  # "Verkäufer", "Sold by"

    # Enhanced seller information
    p_seller_rating: str | None = field(default=None)
    p_seller_feedback_score: str | None = field(default=None)
    p_seller_location: str | None = field(default=None)
    p_seller_business_type: str | None = field(default=None)
    p_seller_response_time: str | None = field(default=None)
    p_return_policy: str | None = field(default=None)

    # Best seller rank
    p_bestseller_rank: str | None = field(default=None)

    # Enhanced product information
    p_dimensions: str | None = field(default=None)
    p_weight: str | None = field(default=None)
    p_material: str | None = field(default=None)
    p_color: str | None = field(default=None)
    p_model_number: str | None = field(default=None)
    p_manufacturer: str | None = field(default=None)
    p_warranty: str | None = field(default=None)

    # Product categories
    p_main_category: str | None = field(default=None)
    p_subcategories: list = field(default_factory=list)
    p_category_rankings: dict = field(default_factory=dict)

    # Enhanced shipping and fulfillment
    p_shipping_options: list = field(default_factory=list)
    p_shipping_costs: list = field(default_factory=list)
    p_fulfillment_method: str | None = field(default=None)
    p_availability_regions: list = field(default_factory=list)

    # Enhanced reviews
    p_reviews: list = field(default_factory=list)  # List of review objects {rating, title, text}
    p_rating_distribution: dict = field(default_factory=dict)  # Star distribution {1: "10%", 2: "5%", ...}
    p_verified_purchase_reviews: int | None = field(default=None)
    p_recent_review_trend: str | None = field(default=None)
    p_review_response_rate: str | None = field(default=None)

    # Related products
    p_frequently_bought_together: list = field(default_factory=list)
    p_similar_products: list = field(default_factory=list)
    p_customers_also_viewed: list = field(default_factory=list)

    # Scraping metadata
    p_page_load_time: float | None = field(default=None)
    p_scraping_success: bool | None = field(default=None)
    p_bot_detection_indicators: list = field(default_factory=list)
