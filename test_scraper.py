# Unit tests to validate the book scraper using mocked HTTP responses

import unittest
import os
import csv
from unittest.mock import patch, MagicMock
from scraper import scrape_books, CSV_FILE


SAMPLE_HTML = """
<html>
<body>
<article class="product_pod">
    <h3>
        <a title="Sample Book" href="sample-book.html">Sample Book</a>
    </h3>
    <p class="price_color">£51.77</p>
    <p class="star-rating Three"></p>
    <p class="availability">In stock</p>
</article>
</body>
</html>
"""


class TestBookScraper(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Ensure a clean CSV file before running tests"""
        if os.path.exists(CSV_FILE):
            os.remove(CSV_FILE)

    @patch("scraper.requests.get")
    def test_csv_file_created_after_scrape(self, mock_get):
        """Test Case 1: CSV file should be created after scraping"""

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = SAMPLE_HTML
        mock_get.return_value = mock_response

        scrape_books()
        self.assertTrue(os.path.isfile(CSV_FILE))

    def test_csv_contains_data_rows(self):
        """Test Case 2: CSV file should contain more than just headers"""

        with open(CSV_FILE, "r", encoding="utf-8") as csv_file:
            rows = list(csv.reader(csv_file))
            self.assertTrue(len(rows) > 1)

    def test_csv_file_extension(self):
        """Test Case 3: Validate CSV file extension"""

        self.assertTrue(CSV_FILE.lower().endswith(".csv"))

    def test_csv_header_structure(self):
        """Test Case 4: Validate CSV header format"""

        with open(CSV_FILE, "r", encoding="utf-8") as csv_file:
            reader = csv.reader(csv_file)
            header_row = next(reader)

        expected_header = ["Title", "Price", "Rating", "Availability", "URL"]
        self.assertListEqual(header_row, expected_header)

    def test_no_empty_fields_in_rows(self):
        """Test Case 5: Ensure no empty values exist in scraped data"""

        with open(CSV_FILE, "r", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            for record in reader:
                for field in record.values():
                    self.assertTrue(field)


if __name__ == "__main__":
    unittest.main()
