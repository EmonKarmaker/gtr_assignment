# scraper.py
import requests
from bs4 import BeautifulSoup
import time
import json
import re

class GSMArenaScraper:
    def __init__(self):
        self.base_url = "https://www.gsmarena.com"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.phones = []

    def search_samsung_phones(self, num_phones=25):
        """Search for Samsung phones on GSMArena"""
        print("Searching for Samsung phones...")
        search_url = f"{self.base_url}/results.php3?sQuickSearch=yes&sName=samsung+galaxy"
        try:
            response = requests.get(search_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            phone_links = soup.find_all('a', href=re.compile(r'.*\.php$'))
            phone_links = [link for link in phone_links if 'samsung' in link.get('href', '').lower()]

            count = 0
            for link in phone_links:
                if count >= num_phones:
                    break
                phone_url = self.base_url + "/" + link['href']
                phone_name_tag = link.find('strong')
                if phone_name_tag:
                    phone_name = phone_name_tag.text.strip()
                    print(f"Scraping: {phone_name}")
                    phone_data = self.scrape_phone_details(phone_url, phone_name)
                    if phone_data:
                        self.phones.append(phone_data)
                        count += 1
                        time.sleep(1)  # Be polite
            print(f"\n✅ Successfully scraped {len(self.phones)} phones")
            return self.phones
        except Exception as e:
            print(f"⚠ Error during search: {e}")
            return []

    def scrape_phone_details(self, url, name):
        """Scrape detailed specifications from a phone page"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')

            phone_data = {
                'model_name': name,
                'url': url,
                'release_date': self.extract_spec(soup, 'Released'),
                'display': self.extract_spec(soup, 'Size'),
                'display_type': self.extract_spec(soup, 'Type'),
                'battery': self.extract_spec(soup, 'Type', table_id='battery'),
                'camera_main': self.extract_spec(soup, 'Main Camera'),
                'camera_selfie': self.extract_spec(soup, 'Selfie camera'),
                'ram': self.extract_spec(soup, 'Internal'),
                'storage': self.extract_spec(soup, 'Internal'),
                'processor': self.extract_spec(soup, 'Chipset'),
                'price': self.extract_price(soup)
            }
            return phone_data
        except Exception as e:
            print(f"⚠ Error scraping {name}: {e}")
            return None

    def extract_spec(self, soup, spec_name, table_id=None):
        """Extract specific spec from a phone page"""
        try:
            if table_id:
                table = soup.find('table', {'id': table_id})
                if not table:
                    return "N/A"
                cells = table.find_all('td', class_='ttl')
            else:
                cells = soup.find_all('td', class_='ttl')
            for cell in cells:
                if spec_name.lower() in cell.text.lower():
                    value_cell = cell.find_next_sibling('td', class_='nfo')
                    if value_cell:
                        return value_cell.text.strip()
            return "N/A"
        except:
            return "N/A"

    def extract_price(self, soup):
        try:
            price_cell = soup.find('td', class_='ttl', string=re.compile('Price', re.IGNORECASE))
            if price_cell:
                value_cell = price_cell.find_next_sibling('td', class_='nfo')
                if value_cell:
                    price_text = value_cell.text.strip()
                    match = re.search(r'\$?\s*(\d+(?:,\d+)?)', price_text)
                    if match:
                        return float(match.group(1).replace(',', ''))
            return None
        except:
            return None

    def save_to_json(self, filename='samsung_phones.json'):
        """Save phones to JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.phones, f, indent=2, ensure_ascii=False)
        print(f"✅ Data saved to {filename}")

def generate_mock_samsung_data():
    """Generate mock Samsung phone data for testing"""
    models = [
        "Samsung Galaxy S24 Ultra", "Samsung Galaxy S24+", "Samsung Galaxy S24",
        "Samsung Galaxy S23 Ultra", "Samsung Galaxy S23+", "Samsung Galaxy S23",
        "Samsung Galaxy Z Fold 5", "Samsung Galaxy Z Flip 5", "Samsung Galaxy A54",
        "Samsung Galaxy A34", "Samsung Galaxy A24", "Samsung Galaxy A14"
    ]
    phones = []
    for i, model in enumerate(models):
        phones.append({
            'model_name': model,
            'url': f'https://www.gsmarena.com/{model.replace(" ", "-")}-{i}.php',
            'release_date': f'2023-{(i%12)+1:02d}',
            'display': f'{6.1 + (i%5)*0.2}" AMOLED',
            'display_type': 'Dynamic AMOLED 2X, 120Hz',
            'battery': f'{4000 + (i%3)*500}mAh',
            'camera_main': f'{50 + (i%4)*50}MP',
            'camera_selfie': '12MP',
            'ram': f'{8 + (i%4)*2}GB',
            'storage': f'{128 + (i%3)*128}GB',
            'processor': 'Snapdragon 8 Gen 2' if i<6 else 'Exynos 2200',
            'price': 1200 - i*40
        })
    return phones

if __name__ == "__main__":
    scraper = GSMArenaScraper()
    phones = scraper.search_samsung_phones(num_phones=25)
    if not phones:
        print("⚠ Using mock data instead...")
        phones = generate_mock_samsung_data()
        scraper.phones = phones
    scraper.save_to_json()
