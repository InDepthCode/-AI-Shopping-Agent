# simple rule-based parser
def parse_command(text: str):
    text = text.lower()
    # very naive
    if "search" in text and "flipkart" in text:
        return {
            "intent": "search_product",
            "site": "flipkart",
            "query": text
        }
    return {
        "intent": "unknown",
        "site": None,
        "query": text
    }
