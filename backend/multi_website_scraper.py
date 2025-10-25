# Multi-Website Scraper for AI Shopping Agent
import asyncio
import requests
from bs4 import BeautifulSoup
from selenium_automation import SeleniumBrowserAutomation
from fastapi import WebSocket
import re

class MultiWebsiteScraper:
    def __init__(self):
        self.browser_automation = SeleniumBrowserAutomation()
        
    async def scrape_website(self, site: str, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape products from a specific website"""
        try:
            if site == "flipkart":
                return await self.scrape_flipkart(query, category, max_price, ws)
            elif site == "amazon":
                return await self.scrape_amazon(query, category, max_price, ws)
            elif site == "myntra":
                return await self.scrape_myntra(query, category, max_price, ws)
            elif site == "snapdeal":
                return await self.scrape_snapdeal(query, category, max_price, ws)
            elif site == "paytm":
                return await self.scrape_paytm(query, category, max_price, ws)
            elif site == "nykaa":
                return await self.scrape_nykaa(query, category, max_price, ws)
            else:
                return await self.scrape_generic(site, query, category, max_price, ws)
        except Exception as e:
            print(f"Error scraping {site}: {e}")
            if ws:
                await ws.send_json({"status": "error", "message": f"Failed to scrape {site}: {str(e)}"})
            return []

    async def scrape_flipkart(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Flipkart using Selenium"""
        try:
            await self.browser_automation.start_browser()
            products = await self.browser_automation.search_laptops_flipkart(max_price or 60000, ws)
            return products
        finally:
            await self.browser_automation.close_browser()

    async def scrape_amazon(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Amazon using requests + BeautifulSoup"""
        if ws:
            await ws.send_json({"status": "scraping", "message": "Searching Amazon..."})
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Construct Amazon search URL
        search_query = query.replace(" ", "+")
        url = f"https://www.amazon.in/s?k={search_query}"
        
        if max_price:
            url += f"&rh=p_36%3A{max_price}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'lxml')
            
            products = []
            product_containers = soup.find_all('div', {'data-component-type': 's-search-result'})
            
            for container in product_containers[:5]:
                try:
                    # Extract product name
                    name_elem = container.find('h2', class_='a-size-mini')
                    if not name_elem:
                        name_elem = container.find('span', class_='a-size-medium')
                    
                    name = name_elem.get_text(strip=True) if name_elem else "Product name not found"
                    
                    # Extract price
                    price_elem = container.find('span', class_='a-price-whole')
                    price = price_elem.get_text(strip=True) if price_elem else "Price not available"
                    if price != "Price not available":
                        price = f"₹{price}"
                    
                    # Extract link
                    link_elem = container.find('a', class_='a-link-normal')
                    link = ""
                    if link_elem:
                        href = link_elem.get('href')
                        link = f"https://www.amazon.in{href}" if href.startswith('/') else href
                    
                    # Extract rating
                    rating_elem = container.find('span', class_='a-icon-alt')
                    rating = rating_elem.get_text(strip=True) if rating_elem else "Not rated"
                    
                    # Extract brand
                    brand = "Unknown"
                    if name:
                        words = name.split()
                        if words:
                            brand = words[0]
                    
                    products.append({
                        "name": name[:100] + "..." if len(name) > 100 else name,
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
            return []

    async def scrape_myntra(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Myntra for fashion items"""
        if ws:
            await ws.send_json({"status": "scraping", "message": "Searching Myntra..."})
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        search_query = query.replace(" ", "%20")
        url = f"https://www.myntra.com/{search_query}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'lxml')
            
            products = []
            product_containers = soup.find_all('li', class_='product-base')
            
            for container in product_containers[:5]:
                try:
                    # Extract product name
                    name_elem = container.find('h4', class_='product-product')
                    name = name_elem.get_text(strip=True) if name_elem else "Product name not found"
                    
                    # Extract price
                    price_elem = container.find('span', class_='product-discountedPrice')
                    price = price_elem.get_text(strip=True) if price_elem else "Price not available"
                    
                    # Extract link
                    link_elem = container.find('a')
                    link = ""
                    if link_elem:
                        href = link_elem.get('href')
                        link = f"https://www.myntra.com{href}" if href.startswith('/') else href
                    
                    # Extract brand
                    brand_elem = container.find('h3', class_='product-brand')
                    brand = brand_elem.get_text(strip=True) if brand_elem else "Unknown"
                    
                    products.append({
                        "name": name[:100] + "..." if len(name) > 100 else name,
                        "brand": brand,
                        "price": price,
                        "original_price": price,
                        "discount_percentage": "N/A",
                        "rating": "Not rated",
                        "reviews": "N/A",
                        "link": link,
                        "website": "Myntra"
                    })
                    
                except Exception as e:
                    continue
            
            return products
            
        except Exception as e:
            print(f"Error scraping Myntra: {e}")
            return []

    async def scrape_snapdeal(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Snapdeal"""
        if ws:
            await ws.send_json({"status": "scraping", "message": "Searching Snapdeal..."})
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        search_query = query.replace(" ", "%20")
        url = f"https://www.snapdeal.com/search?keyword={search_query}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'lxml')
            
            products = []
            product_containers = soup.find_all('div', class_='product-tuple-listing')
            
            for container in product_containers[:5]:
                try:
                    # Extract product name
                    name_elem = container.find('p', class_='product-title')
                    name = name_elem.get_text(strip=True) if name_elem else "Product name not found"
                    
                    # Extract price
                    price_elem = container.find('span', class_='product-price')
                    price = price_elem.get_text(strip=True) if price_elem else "Price not available"
                    
                    # Extract link
                    link_elem = container.find('a')
                    link = ""
                    if link_elem:
                        href = link_elem.get('href')
                        link = href if href.startswith('http') else f"https://www.snapdeal.com{href}"
                    
                    # Extract brand
                    brand = "Unknown"
                    if name:
                        words = name.split()
                        if words:
                            brand = words[0]
                    
                    products.append({
                        "name": name[:100] + "..." if len(name) > 100 else name,
                        "brand": brand,
                        "price": price,
                        "original_price": price,
                        "discount_percentage": "N/A",
                        "rating": "Not rated",
                        "reviews": "N/A",
                        "link": link,
                        "website": "Snapdeal"
                    })
                    
                except Exception as e:
                    continue
            
            return products
            
        except Exception as e:
            print(f"Error scraping Snapdeal: {e}")
            return []

    async def scrape_paytm(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Paytm Mall"""
        if ws:
            await ws.send_json({"status": "scraping", "message": "Searching Paytm Mall..."})
        
        # Paytm Mall API or web scraping implementation
        # For now, return mock data
        return [
            {
                "name": f"Paytm Mall Product - {query}",
                "brand": "Paytm",
                "price": "₹999",
                "original_price": "₹999",
                "discount_percentage": "N/A",
                "rating": "Not rated",
                "reviews": "N/A",
                "link": "https://paytmmall.com",
                "website": "Paytm Mall"
            }
        ]

    async def scrape_nykaa(self, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Scrape Nykaa for beauty products"""
        if ws:
            await ws.send_json({"status": "scraping", "message": "Searching Nykaa..."})
        
        # Nykaa scraping implementation
        # For now, return mock data
        return [
            {
                "name": f"Nykaa Beauty Product - {query}",
                "brand": "Nykaa",
                "price": "₹599",
                "original_price": "₹599",
                "discount_percentage": "N/A",
                "rating": "Not rated",
                "reviews": "N/A",
                "link": "https://nykaa.com",
                "website": "Nykaa"
            }
        ]

    async def scrape_generic(self, site: str, query: str, category: str, max_price: int = None, ws: WebSocket = None):
        """Generic scraper for unknown sites"""
        if ws:
            await ws.send_json({"status": "scraping", "message": f"Searching {site.title()}..."})
        
        return [
            {
                "name": f"{site.title()} Product - {query}",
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
        
        # Sort by price if available
        try:
            all_products.sort(key=lambda x: self.extract_price_number(x.get('price', '0')))
        except:
            pass
        
        return all_products[:10]  # Return top 10 results

    def extract_price_number(self, price_str: str) -> int:
        """Extract numeric value from price string"""
        if not price_str or price_str == "Price not available":
            return 999999
        
        # Remove currency symbols and commas
        price_clean = re.sub(r'[₹,Rs\.\s]', '', str(price_str))
        
        try:
            return int(float(price_clean))
        except:
            return 999999
