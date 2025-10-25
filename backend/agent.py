import asyncio
import os
import openai
import requests
from bs4 import BeautifulSoup
from fastapi import WebSocket
from selenium_automation import SeleniumBrowserAutomation

openai.api_key = os.getenv("OPENAI_API_KEY", "")

async def scrape_flipkart_laptops_selenium(max_price=60000, ws: WebSocket = None):
    """Scrape laptops from Flipkart using Selenium browser automation."""
    browser_automation = SeleniumBrowserAutomation()
    
    try:
        # Start browser
        await browser_automation.start_browser()
        
        # Search for laptops with price filter
        products = await browser_automation.search_laptops_flipkart(max_price, ws)
        
        return products
        
    except Exception as e:
        print(f"Error in Selenium scraping: {e}")
        if ws:
            await ws.send_json({"status": "error", "message": f"Browser automation failed: {str(e)}"})
        return [
            {"name": "Error loading products", "price": "N/A", "link": "#", "brand": "N/A", "rating": "N/A", "original_price": "N/A", "discount_percentage": "N/A", "reviews": "N/A"}
        ]
    finally:
        # Always close browser
        await browser_automation.close_browser()

# Keep the old function for backward compatibility
def scrape_flipkart_laptops(max_price=60000):
    """Legacy function - kept for backward compatibility"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    # Construct URL for laptops under max_price
    url = f"https://www.flipkart.com/search?q=laptops&sort=relevance&p%5B%5D=facets.price_range.from%3D40000&p%5B%5D=facets.price_range.to%3D{max_price}"

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'lxml')

        products = []
        product_containers = soup.find_all('div', {'data-id': True})

        for container in product_containers[:6]:
            try:
                product_name_elem = container.find('a', class_=lambda x: x and 'title' in x.lower())
                if not product_name_elem:
                    product_name_elem = container.find('div', class_=lambda x: x and ('title' in x.lower() or 'name' in x.lower()))
                if not product_name_elem:
                    product_name_elem = container.find('a', href=lambda x: x and '/p/' in x)

                if product_name_elem:
                    name = product_name_elem.get_text(strip=True)

                    price_elem = container.find('div', class_=lambda x: x and ('price' in x.lower() or 'final' in x.lower()))
                    if not price_elem:
                        price_elem = container.find('div', text=lambda x: x and '₹' in str(x))

                    price = "Price not available"
                    if price_elem:
                        price = price_elem.get_text(strip=True)

                    link_elem = container.find('a', href=lambda x: x and '/p/' in x)
                    link = ""
                    if link_elem:
                        link = "https://www.flipkart.com" + link_elem.get('href')

                    rating_elem = container.find('div', class_=lambda x: x and 'rating' in x.lower())
                    rating = "Not rated"
                    if rating_elem:
                        rating = rating_elem.get_text(strip=True)

                    brand = "Unknown"
                    if name:
                        if name.startswith("Add to Compare"):
                            clean_name = name.replace("Add to Compare", "", 1).strip()
                        else:
                            clean_name = name

                        if "ASUS" in clean_name.upper():
                            brand = "ASUS"
                        elif "MSI" in clean_name.upper():
                            brand = "MSI"
                        elif "DELL" in clean_name.upper():
                            brand = "DELL"
                        elif "HP" in clean_name.upper():
                            brand = "HP"
                        elif "LENOVO" in clean_name.upper():
                            brand = "Lenovo"
                        elif "ACER" in clean_name.upper():
                            brand = "Acer"
                        elif "APPLE" in clean_name.upper():
                            brand = "Apple"
                        else:
                            words = clean_name.split()
                            if words:
                                brand = words[0]

                        name = clean_name

                    products.append({
                        "name": name[:100] + "..." if len(name) > 100 else name,
                        "brand": brand,
                        "price": price,
                        "original_price": price,
                        "discount_percentage": "N/A",
                        "rating": rating,
                        "reviews": "N/A",
                        "link": link
                    })

            except Exception as e:
                continue

        return products[:3]

    except Exception as e:
        print(f"Error scraping Flipkart: {e}")
        return [
            {"name": "Error loading products", "price": "N/A", "link": "#", "brand": "N/A", "rating": "N/A", "original_price": "N/A", "discount_percentage": "N/A", "reviews": "N/A"}
        ]

async def handle_agent(ws: WebSocket, command: dict):
    await ws.send_json({"status": "received_command", "message": command})
    intent = command.get("intent")
    if intent == "search_product":
        await ws.send_json({"status": "navigating", "message": f"Navigating to {command['site']}"})
        await asyncio.sleep(1)
        await ws.send_json({"status": "using_openai", "message": "Let's ask the model for steps"})
        
        # Check if OpenAI API key is available
        if openai.api_key:
            try:
                resp = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant for web automation."},
                        {"role": "user", "content": f"How to search products on {command['site']} with query \"{command['query']}\" and extract top 3 results?"}
                    ],
                    max_tokens=100
                )
                steps = resp.choices[0].message.content.strip()
                await ws.send_json({"status": "steps_from_model", "message": steps})
            except Exception as e:
                print(f"OpenAI API error: {e}")
                await ws.send_json({"status": "openai_error", "message": "OpenAI API not available, proceeding with scraping"})
        else:
            await ws.send_json({"status": "no_openai_key", "message": "OpenAI API key not configured, proceeding with scraping"})
        await ws.send_json({"status": "scraping", "message": "Extracting product data from Flipkart"})
        await asyncio.sleep(2)  # Give more time for scraping

        # Real extraction from Flipkart
        max_price = 60000  # Default max price
        query = command.get('query', '').lower()
        if '₹' in query and any(char.isdigit() for char in query.split('₹')[1][:10]):
            # Try to extract price from query like "under ₹60000"
            try:
                price_str = query.split('₹')[1].split()[0]
                if price_str.isdigit():
                    max_price = int(price_str)
            except:
                pass

        # Try Selenium first, fallback to requests if it fails
        try:
            results = await scrape_flipkart_laptops_selenium(max_price, ws)
        except Exception as e:
            print(f"Selenium failed, falling back to requests: {e}")
            if ws:
                await ws.send_json({"status": "fallback", "message": "Using fallback scraping method"})
            results = scrape_flipkart_laptops(max_price)
        
        await ws.send_json({"status": "completed", "message": "Extraction done", "results": results})
    else:
        await ws.send_json({"status": "unknown_intent", "message": "Cannot handle this command."})
    await ws.close()
