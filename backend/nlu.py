# Multi-website AI Shopping Agent NLU
import re

def parse_command(text: str):
    text = text.lower()
    
    # Extract intent
    if any(word in text for word in ["search", "find", "look", "show", "get"]):
        intent = "search_product"
    else:
        intent = "unknown"
    
    # Extract site(s) - support multiple websites
    sites = []
    site_keywords = {
        "amazon": ["amazon", "amz"],
        "flipkart": ["flipkart", "fk"],
        "myntra": ["myntra", "fashion"],
        "snapdeal": ["snapdeal", "snap"],
        "paytm": ["paytm", "paytm mall"],
        "nykaa": ["nykaa", "beauty"],
        "bigbasket": ["bigbasket", "grocery"],
        "swiggy": ["swiggy", "food"],
        "zomato": ["zomato", "restaurant"]
    }
    
    for site, keywords in site_keywords.items():
        if any(keyword in text for keyword in keywords):
            sites.append(site)
    
    # Default to flipkart if no site specified
    if not sites:
        sites = ["flipkart"]
    
    # Extract product category
    category = "general"
    category_keywords = {
        "laptops": ["laptop", "notebook", "computer"],
        "phones": ["phone", "mobile", "smartphone"],
        "clothes": ["clothes", "shirt", "dress", "fashion", "clothing"],
        "shoes": ["shoes", "footwear", "sneakers"],
        "books": ["book", "books", "novel"],
        "electronics": ["electronics", "gadget", "device"],
        "beauty": ["beauty", "cosmetics", "makeup", "skincare"],
        "grocery": ["grocery", "food", "vegetables", "fruits"],
        "home": ["home", "furniture", "decoration"]
    }
    
    for cat, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            category = cat
            break
    
    # Extract price information
    max_price = None
    price_patterns = [
        r'₹(\d+(?:,\d+)*)',  # ₹50,000 or ₹50000
        r'rs\s*(\d+(?:,\d+)*)',  # rs 50000
        r'rupees?\s*(\d+(?:,\d+)*)',  # rupees 50000
        r'under\s*₹?(\d+(?:,\d+)*)',  # under ₹50000
        r'below\s*₹?(\d+(?:,\d+)*)',  # below ₹50000
        r'less\s*than\s*₹?(\d+(?:,\d+)*)',  # less than ₹50000
    ]
    
    for pattern in price_patterns:
        match = re.search(pattern, text)
        if match:
            try:
                price_str = match.group(1).replace(',', '')
                max_price = int(price_str)
                break
            except ValueError:
                continue
    
    # Extract clean search query - remove common words and site names
    query = text
    
    # Remove common command words using word boundaries
    command_words = ["search", "find", "look", "show", "get", "me", "for", "under", "on", "in", "below", "less", "than"]
    for word in command_words:
        query = re.sub(r'\b' + re.escape(word) + r'\b', '', query)
    
    # Remove site names from query using word boundaries
    for site in sites:
        query = re.sub(r'\b' + re.escape(site) + r'\b', '', query)
    
    # Remove price-related words but keep the category
    price_words = ["₹", "rs", "rupees", "price", "budget", "cost"]
    for word in price_words:
        query = re.sub(r'\b' + re.escape(word) + r'\b', '', query)
    
    # Remove numbers that are prices (keep other numbers)
    query = re.sub(r'\b\d+(?:,\d+)*\b', '', query)
    
    # Clean up extra spaces and get the main search term
    query = " ".join(query.split()).strip()
    
    # If query is empty or too short, use category as search term
    if len(query) < 3:
        query = category
    
    return {
        "intent": intent,
        "sites": sites,
        "category": category,
        "query": query,
        "max_price": max_price
    }
