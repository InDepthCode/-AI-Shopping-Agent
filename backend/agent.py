import asyncio
import os
import openai
from fastapi import WebSocket
from multi_website_scraper import MultiWebsiteScraper

openai.api_key = os.getenv("OPENAI_API_KEY", "")

async def handle_agent(ws: WebSocket, command: dict):
    await ws.send_json({"status": "received_command", "message": command})
    intent = command.get("intent")
    
    if intent == "search_product":
        sites = command.get("sites", ["flipkart"])
        category = command.get("category", "general")
        query = command.get("query", "")
        max_price = command.get("max_price")  # Get price from NLU
        
        # Set intelligent default price based on category if no price specified
        if max_price is None:
            category_defaults = {
                "laptops": 80000,
                "phones": 50000,
                "electronics": 30000,
                "clothes": 5000,
                "shoes": 3000,
                "books": 1000,
                "beauty": 2000,
                "grocery": 1000,
                "home": 10000,
                "general": 25000
            }
            max_price = category_defaults.get(category, 25000)
        
        await ws.send_json({"status": "navigating", "message": f"Searching across {', '.join(sites).title()} for {category}"})
        await asyncio.sleep(1)
        
        # Check if OpenAI API key is available
        if openai.api_key:
            try:
                resp = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant for multi-website shopping search."},
                        {"role": "user", "content": f"How to search for {category} on {', '.join(sites)} with query \"{query}\" and extract top results?"}
                    ],
                    max_tokens=100
                )
                steps = resp.choices[0].message.content.strip()
                await ws.send_json({"status": "steps_from_model", "message": steps})
            except Exception as e:
                print(f"OpenAI API error: {e}")
                await ws.send_json({"status": "openai_error", "message": "OpenAI API not available, proceeding with multi-website search"})
        else:
            await ws.send_json({"status": "no_openai_key", "message": "OpenAI API key not configured, proceeding with multi-website search"})
        
        await ws.send_json({"status": "scraping", "message": f"Searching across {len(sites)} websites..."})
        await asyncio.sleep(2)

        # Use multi-website scraper
        scraper = MultiWebsiteScraper()
        results = await scraper.scrape_multiple_websites(sites, query, category, max_price, ws)
        
        await ws.send_json({"status": "completed", "message": f"Found {len(results)} products across {len(sites)} websites", "results": results})
    else:
        await ws.send_json({"status": "unknown_intent", "message": "Cannot handle this command."})
    
    await ws.close()

