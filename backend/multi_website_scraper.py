import asyncio
import requests
from bs4 import BeautifulSoup
from fastapi import WebSocket
from selenium_automation import SeleniumBrowserAutomation

class MultiWebsiteScraper:
    def __init__(self):
        self.selenium_browser = SeleniumBrowserAutomation()

    async def scrape_multiple_websites(self, sites: list, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape multiple websites and combine results"""
        all_products = []
        
        for site in sites:
            if ws:
                await ws.send_json({"status": "scraping", "message": f"Searching {site.title()}..."})
            
            try:
                products = await self.scrape_website(site, query, category, max_price, ws)
                all_products.extend(products)
            except Exception as e:
                print(f"Failed to scrape {site}: {e}")
                continue
        
        return all_products

    async def scrape_website(self, site: str, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape a specific website"""
        if site == "flipkart":
            return await self._scrape_flipkart(query, category, max_price, ws)
        elif site == "amazon":
            return await self._scrape_amazon(query, category, max_price, ws)
        else:
            # Return simple mock data for other sites
            if ws:
                await ws.send_json({"status": "info", "message": f"{site.title()} scraping not implemented, showing sample data"})
            return self._get_sample_data(site, category)

    async def _scrape_flipkart(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Flipkart using Selenium"""
        try:
            await self.selenium_browser.start_browser()
            products = await self.selenium_browser.search_products_flipkart(query, category, max_price or 25000, ws)
            for p in products:
                p['website'] = "Flipkart"
            return products
        except Exception as e:
            print(f"Error scraping Flipkart: {e}")
            if ws:
                await ws.send_json({"status": "error", "message": f"Flipkart scraping failed: {str(e)}"})
            return self._get_sample_data("flipkart", category)
        finally:
            await self.selenium_browser.close_browser()

    async def _scrape_amazon(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Amazon using requests"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        url = f"https://www.amazon.in/s?k={query}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'lxml')
            
            products = []
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for container in product_containers[:3]:
                try:
                    name_elem = container.find('span', class_='a-text-normal')
                    name = name_elem.text.strip() if name_elem else "Product name not found"

                    price_elem = container.find('span', class_='a-price-whole')
                    price = f"₹{price_elem.text.strip()}" if price_elem else "Price not available"

                    link_elem = container.find('a', class_='a-link-normal')
                    link = "https://www.amazon.in" + link_elem['href'] if link_elem and link_elem.get('href') else "#"

                    rating_elem = container.find('span', class_='a-icon-alt')
                    rating = rating_elem.text.strip().split(' ')[0] if rating_elem else "Not rated"

                    brand = "Unknown"
                    if name and name != "Product name not found":
                        first_word = name.split(' ')[0]
                        if first_word and len(first_word) > 1:
                            brand = first_word

                    products.append({
                        "name": name,
                        "brand": brand,
                        "price": price,
                        "original_price": price,
                        "discount_percentage": "N/A",
                        "rating": rating,
                        "reviews": "N/A",
                        "link": link,
                        "website": "Amazon"
                    })
                except Exception as e:
                    continue
            
            return products
        except Exception as e:
            print(f"Error scraping Amazon: {e}")
            if ws:
                await ws.send_json({"status": "error", "message": f"Amazon scraping failed: {str(e)}"})
            return self._get_sample_data("amazon", category)

    def _get_sample_data(self, site: str, category: str):
        """Generate simple sample data"""
        return [
            {
                "name": f"Sample {category.title()} from {site.title()}",
                "brand": site.title(),
                "price": "₹999",
                "original_price": "₹999",
                "discount_percentage": "N/A",
                "rating": "Not rated",
                "reviews": "N/A",
                "link": f"https://{site}.com",
                "website": site.title()
            }
        ]