#Scrapes book data from Books to Scrape website, handles pagination, cleans extracted data, and saves it into a CSV file.
import requests
from bs4 import BeautifulSoup
import csv
import logging
from urllib.parse import urljoin

BASE_URL = "http://books.toscrape.com/"
CSV_FILE = "books_data.csv"

# Configure logging
logging.basicConfig(
    filename="scraper.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def get_rating(rating_class):

    #Convert rating class to numeric value Example: ['star-rating', 'Three'] -> 3
    
    ratings = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5
    }
    for key, value in ratings.items():
        if key in rating_class:
            return value
    return None


def scrape_books():
  
    #Scrapes all books from Books to Scrape website
    #Handles pagination and saves data to CSV
   
    books = []
    url = BASE_URL

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

    while url:
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            logging.error(f"HTTP Error: {e}")
            break

        soup = BeautifulSoup(response.text, "html.parser")
        book_list = soup.select("article.product_pod")

        for book in book_list:
            try:
                # Title
                title = book.h3.a["title"]

                # Price (handle broken encoding like �)
                price_text = book.select_one(".price_color").text
                price = "".join(ch for ch in price_text if ch.isdigit() or ch == ".")

                # Rating
                rating_class = book.select_one("p.star-rating")["class"]
                rating = get_rating(rating_class)

                # Availability
                availability = book.select_one(".availability").text.strip()

                # Product URL
                product_url = urljoin(url, book.h3.a["href"])

                # Validation
                if not all([title, price, rating, availability, product_url]):
                    raise ValueError("Missing book field")

                books.append([
                    title,
                    float(price),
                    rating,
                    availability,
                    product_url
                ])

            except Exception as e:
                logging.error(f"Skipping book due to error: {e}")

        # Pagination
        next_page = soup.select_one("li.next a")
        url = urljoin(url, next_page["href"]) if next_page else None

    save_to_csv(books)
    return books


def save_to_csv(data):
  
  
    #Saves scraped data into CSV file
    
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Title", "Price", "Rating", "Availability", "URL"])
        writer.writerows(data)


if __name__ == "__main__":
    scrape_books()
