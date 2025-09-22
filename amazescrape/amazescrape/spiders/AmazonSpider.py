from amazescrape.spiders.BaseAmazonSpider import BaseAmazonSpider
from amazescrape.items import AmazonScrapingInfo
import csv


class AmazonSpider(BaseAmazonSpider):
    """Production Amazon spider for full scraping."""
    name = "amazon"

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
