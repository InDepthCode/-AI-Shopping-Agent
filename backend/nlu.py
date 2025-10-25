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
    
    # Extract query
    query = text
    
    return {
        "intent": intent,
        "sites": sites,
        "category": category,
        "query": query
    }
