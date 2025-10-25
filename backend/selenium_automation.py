import asyncio
import os
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from fastapi import WebSocket
import json
import time

class SeleniumBrowserAutomation:
    def __init__(self):
        self.driver = None

    async def start_browser(self):
        """Start Selenium browser instance"""
        try:
            # Setup Chrome options
            chrome_options = Options()
            chrome_options.add_argument('--headless')  # Run in headless mode
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--disable-web-security')
            chrome_options.add_argument('--disable-features=VizDisplayCompositor')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36')
            
            # Setup Chrome service
            service = Service(ChromeDriverManager().install())
            
            # Create driver
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(30)
            
            print("✅ Selenium browser started successfully")
            
        except Exception as e:
            print(f"❌ Selenium failed to start: {e}")
            raise Exception(f"Selenium browser failed: {str(e)}")

    async def close_browser(self):
        """Close browser instance"""
        if self.driver:
            try:
                self.driver.quit()
                print("✅ Browser closed successfully")
            except Exception as e:
                print(f"Error closing browser: {e}")

    async def navigate_to(self, url: str, ws: WebSocket = None):
        """Navigate to URL"""
        if ws:
            await ws.send_json({"status": "navigating", "message": f"Navigating to {url}"})
        
        try:
            self.driver.get(url)
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            
            if ws:
                await ws.send_json({"status": "navigation_complete", "message": f"Successfully loaded {url}"})
                
        except TimeoutException:
            if ws:
                await ws.send_json({"status": "navigation_timeout", "message": f"Navigation timeout for {url}"})
            raise

    async def search_products_flipkart(self, query: str, category: str, max_price: int = 25000, ws: WebSocket = None):
        """Search for products on Flipkart using Selenium"""
        try:
            # Navigate to Flipkart
            await self.navigate_to("https://www.flipkart.com", ws)
            
            if ws:
                await ws.send_json({"status": "searching", "message": f"Searching for {category}"})
            
            # Search for products
            try:
                # Try to find search box
                search_selectors = [
                    'input[title="Search for products, brands and more"]',
                    'input[placeholder*="Search"]',
                    'input[name="q"]',
                    'input[type="search"]',
                    '.search-input',
                    '#search'
                ]
                
                search_box = None
                for selector in search_selectors:
                    try:
                        search_box = WebDriverWait(self.driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        break
                    except TimeoutException:
                        continue
                
                if search_box:
                    search_box.clear()
                    search_box.send_keys(query)
                    search_box.submit()
                else:
                    # Fallback: navigate directly to search URL
                    search_url = f"https://www.flipkart.com/search?q={query}"
                    await self.navigate_to(search_url, ws)
                
            except Exception as e:
                print(f"Search failed, using direct URL: {e}")
                search_url = f"https://www.flipkart.com/search?q={query}"
                await self.navigate_to(search_url, ws)
            
            # Wait for search results
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, '[data-id]'))
                )
            except TimeoutException:
                print("Search results not found, continuing anyway...")
            
            if ws:
                await ws.send_json({"status": "filtering", "message": f"Applying price filter: under ₹{max_price}"})
            
            # Apply price filter (optional)
            try:
                price_filter = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[contains(text(), 'Price')]"))
                )
                price_filter.click()
                
                # Wait for price input fields
                WebDriverWait(self.driver, 5).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'input[placeholder*="Max"]'))
                )
                
                # Set max price
                max_price_input = self.driver.find_element(By.CSS_SELECTOR, 'input[placeholder*="Max"]')
                max_price_input.clear()
                max_price_input.send_keys(str(max_price))
                max_price_input.submit()
                
                # Wait for filtered results
                time.sleep(2)
                
            except TimeoutException:
                print("Price filter not available, continuing without filter...")
            
            if ws:
                await ws.send_json({"status": "extracting", "message": "Extracting product data"})
            
            # Extract product data
            products = await self.extract_products()
            
            if ws:
                await ws.send_json({"status": "extraction_complete", "message": f"Found {len(products)} products"})
            
            return products
            
        except Exception as e:
            print(f"Error in search_laptops_flipkart: {e}")
            if ws:
                await ws.send_json({"status": "error", "message": f"Search failed: {str(e)}"})
            return []

    async def extract_products(self):
        """Extract product information from current page"""
        products = []
        
        try:
            # Try multiple selectors for product containers
            product_selectors = [
                '[data-id]',
                '.s1Q9rs',
                '._1AtVbE',
                '[class*="product"]',
                '[class*="item"]'
            ]
            
            product_elements = []
            for selector in product_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if elements:
                        product_elements = elements
                        print(f"Found {len(elements)} elements with selector: {selector}")
                        break
                except:
                    continue
            
            if not product_elements:
                print("No product elements found")
                return []
            
            for i, element in enumerate(product_elements[:6]):  # Limit to first 6 products
                try:
                    # Extract product name
                    name_element = None
                    name_selectors = [
                        'a[title]', 
                        'a[href*="/p/"]', 
                        '.s1Q9rs', 
                        '._1AtVbE',
                        'a[href*="p/"]',
                        'div[class*="title"]',
                        'h3',
                        'h2',
                        'span[class*="title"]'
                    ]
                    
                    for selector in name_selectors:
                        try:
                            name_element = element.find_element(By.CSS_SELECTOR, selector)
                            break
                        except NoSuchElementException:
                            continue
                    
                    name = "Product name not found"
                    if name_element:
                        name = name_element.get_attribute('title') or name_element.text or name_element.get_attribute('textContent')
                    
                    # Extract price
                    price_element = None
                    price_selectors = [
                        'div[class*="price"]', 
                        'div[class*="Price"]',
                        'span[class*="price"]',
                        'span[class*="Price"]',
                        '.price',
                        'div._30jeq3',
                        'div._1vC4OE',
                        'span._1vC4OE',
                        'div[class*="_30jeq3"]',
                        'span[class*="_30jeq3"]'
                    ]
                    
                    for selector in price_selectors:
                        try:
                            price_element = element.find_element(By.CSS_SELECTOR, selector)
                            break
                        except NoSuchElementException:
                            continue
                    
                    price = "Price not available"
                    if price_element:
                        price_text = price_element.text or price_element.get_attribute('textContent')
                        if price_text and ('₹' in price_text or 'Rs' in price_text or price_text.replace(',', '').replace('.', '').isdigit()):
                            price = price_text.strip()
                    
                    # If still no price, try to find any text with currency symbols
                    if price == "Price not available":
                        try:
                            all_text = element.text
                            if all_text and ('₹' in all_text or 'Rs' in all_text):
                                # Extract price from the full text
                                import re
                                price_match = re.search(r'₹[\d,]+', all_text)
                                if price_match:
                                    price = price_match.group()
                        except:
                            pass
                    
                    # Extract product link
                    link_element = None
                    link_selectors = [
                        'a[href*="/p/"]',
                        'a[href*="p/"]',
                        'a[href]'
                    ]
                    
                    for selector in link_selectors:
                        try:
                            link_element = element.find_element(By.CSS_SELECTOR, selector)
                            break
                        except NoSuchElementException:
                            continue
                    
                    link = ""
                    if link_element:
                        href = link_element.get_attribute('href')
                        if href:
                            link = f"https://www.flipkart.com{href}" if href.startswith('/') else href
                    
                    # Extract rating
                    rating_element = None
                    rating_selectors = [
                        'div[class*="rating"]',
                        'span[class*="rating"]',
                        'div._3LWZlK',
                        'span._3LWZlK',
                        'div[class*="_3LWZlK"]',
                        'span[class*="_3LWZlK"]',
                        'div[class*="star"]',
                        'span[class*="star"]'
                    ]
                    
                    for selector in rating_selectors:
                        try:
                            rating_element = element.find_element(By.CSS_SELECTOR, selector)
                            break
                        except NoSuchElementException:
                            continue
                    
                    rating = "Not rated"
                    if rating_element:
                        rating_text = rating_element.text or rating_element.get_attribute('textContent')
                        if rating_text and rating_text.strip():
                            rating = rating_text.strip()
                    
                    # Extract brand from name
                    brand = "Unknown"
                    if name and name != "Product name not found":
                        name_upper = name.upper()
                        if "ASUS" in name_upper:
                            brand = "ASUS"
                        elif "MSI" in name_upper:
                            brand = "MSI"
                        elif "DELL" in name_upper:
                            brand = "DELL"
                        elif "HP" in name_upper:
                            brand = "HP"
                        elif "LENOVO" in name_upper:
                            brand = "Lenovo"
                        elif "ACER" in name_upper:
                            brand = "Acer"
                        elif "APPLE" in name_upper:
                            brand = "Apple"
                        else:
                            # Fallback to first word
                            words = name.split()
                            if words:
                                brand = words[0]
                    
                    # Clean up name
                    if name.startswith("Add to Compare"):
                        name = name.replace("Add to Compare", "", 1).strip()
                    
                    products.append({
                        "name": name[:100] + "..." if len(name) > 100 else name,
                        "brand": brand,
                        "price": price,
                        "original_price": price,
                        "discount_percentage": "N/A",
                        "rating": rating,
                        "reviews": "N/A",
                        "link": link,
                        "website": "Flipkart"
                    })
                    
                except Exception as e:
                    print(f"Error extracting product {i}: {e}")
                    continue
            
            return products[:3]  # Return top 3 results
            
        except Exception as e:
            print(f"Error in extract_products: {e}")
            return []

    async def click_element(self, selector: str, ws: WebSocket = None):
        """Click on an element"""
        try:
            element = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            element.click()
            if ws:
                await ws.send_json({"status": "clicked", "message": f"Clicked element: {selector}"})
            return True
        except Exception as e:
            if ws:
                await ws.send_json({"status": "click_failed", "message": f"Failed to click {selector}: {str(e)}"})
            return False

    async def type_text(self, selector: str, text: str, ws: WebSocket = None):
        """Type text into an input field"""
        try:
            element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, selector))
            )
            element.clear()
            element.send_keys(text)
            if ws:
                await ws.send_json({"status": "typed", "message": f"Typed '{text}' into {selector}"})
            return True
        except Exception as e:
            if ws:
                await ws.send_json({"status": "type_failed", "message": f"Failed to type into {selector}: {str(e)}"})
            return False

    async def get_page_title(self):
        """Get current page title"""
        return self.driver.title

    async def get_current_url(self):
        """Get current page URL"""
        return self.driver.current_url
