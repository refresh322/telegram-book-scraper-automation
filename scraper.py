import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging
import re  # Импортируем модуль для работы с регулярными выражениями

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class BookScraper:
    def __init__(self):
        self.base_url = "http://books.toscrape.com/catalogue/page-{}.html"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        self.data = []

    def fetch_page(self, page_num):
        url = self.base_url.format(page_num)
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                return response.text
            elif response.status_code == 404:
                logging.info(f"Страница {page_num} не найдена. Сбор завершен.")
                return None
        except requests.RequestException as e:
            logging.error(f"Ошибка при запросе к странице {page_num}: {e}")
            return None

    def parse_page(self, html_content):
        soup = BeautifulSoup(html_content, 'html.parser')
        books = soup.find_all('article', class_='product_pod')
        
        for book in books:
            try:
                title = book.h3.a['title']
                price = book.find('p', class_='price_color').text.strip()
                
                # БУЛЛЕТПРУФ ОЧИСТКА: оставляем только цифры и точку. Убирает любые 'Â', '£', '$'
                price_clean = re.sub(r'[^\d.]', '', price)
                price_float = float(price_clean)
                
                availability = book.find('p', class_='instock availability').text.strip()
                
                self.data.append({
                    "Title": title,
                    "Price ($)": price_float,
                    "Availability": availability
                })
            except Exception as e:
                logging.warning(f"Не удалось распарсить элемент: {e}")

    def save_to_excel(self, filename="parsed_books.xlsx"):
        if not self.data:
            logging.warning("Нет данных для сохранения.")
            return
        
        df = pd.DataFrame(self.data)
        df.to_excel(filename, index=False, engine='openpyxl')
        logging.info(f"Данные успешно сохранены! Собрано книг: {len(self.data)}. Файл: {filename}")

    def run(self, max_pages=3):
        for page in range(1, max_pages + 1):
            logging.info(f"Парсим страницу {page}...")
            html = self.fetch_page(page)
            if not html:
                break
            
            self.parse_page(html)
            time.sleep(1) 
        
        self.save_to_excel()

if __name__ == "__main__":
    scraper = BookScraper()
    scraper.run(max_pages=3)