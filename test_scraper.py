#ontains unit tests for validating the book scraper functionality using mocked HTTP responses.
import unittest
import os
import csv
from unittest.mock import patch, MagicMock
from scraper import scrape_books, CSV_FILE


MOCK_HTML = """
<html>
<body>
<article class="product_pod">
    <h3>
        <a title="Test Book" href="test-book.html">Test Book</a>
    </h3>
    <p class="price_color">£51.77</p>
    <p class="star-rating Three"></p>
    <p class="availability">In stock</p>
</article>
</body>
</html>
"""


class TestBookScraper(unittest.TestCase):

    @patch("scraper.requests.get")
    def test_csv_file_download(self, mock_get):
        #Test Case 1: Verify CSV File Download

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML
        mock_get.return_value = mock_response

        scrape_books()
        self.assertTrue(os.path.exists(CSV_FILE))

    def test_csv_file_extraction(self):
        #Test Case 2: Verify CSV File Extraction
        with open(CSV_FILE, "r", encoding="utf-8") as file:
            rows = list(csv.reader(file))
            self.assertGreater(len(rows), 1)

    def test_file_type_and_format(self):
        #Test Case 3: Validate File Type and Format
        self.assertTrue(CSV_FILE.endswith(".csv"))

    def test_data_structure(self):
        #Test Case 4: Validate Data Structure
        with open(CSV_FILE, "r", encoding="utf-8") as file:
            reader = csv.reader(file)
            header = next(reader)
            self.assertEqual(
                header,
                ["Title", "Price", "Rating", "Availability", "URL"]
            )

    def test_handle_missing_data(self):
        #Test Case 5: Handle Missing or Invalid Data
        with open(CSV_FILE, "r", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                for value in row.values():
                    self.assertNotEqual(value, "")


if __name__ == "__main__":
    unittest.main()
