#/AS3/AS3_EX1/firecrawl_scrapers/firecrawl_scraper.py
import requests
import json
import os
from urllib.parse import quote_plus, urljoin
import re
import AS3_EX1.backend.site_configs.amazon_config as AMAZON_CONFIG
import AS3_EX1.backend.site_configs.bestbuy_config as BESTBUY_CONFIG
import AS3_EX1.backend.site_configs.walmart_config as WALMART_CONFIG
import AS3_EX1.backend.site_configs.newegg_config as NEWEGG_CONFIG
from dotenv import load_dotenv

# ---- LOAD ENVIRONMENT VARIABLES ----
load_dotenv()
# ------------------------------------

# --- Configuration ---
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")
FIRECRAWL_API_ENDPOINT = "https://api.firecrawl.dev/v1/scrape"
FIRST_PRODUCT_URL_SCHEMA = {
  "title": "FirstOrganicProductURL",
  "type": "object",
  "properties": {
    "productUrl": {
      "type": "string",
      "format": "uri",
      "description": "Canonical URL of the first non-sponsored product result on the search page."
    }
  },
  "required": ["productUrl"],
  "additionalProperties": False
}

PRODUCT_DATA_SCHEMA = {
    "title": "ProductData",
    "type": "object",
    "properties": {
        "Product title": {
            "type": "string",
            "description": "The title of the main product of the webpage"
        },
        "Price": {
            "type": "string",
            "description": "The price of the main product of the webpage. e.g., '29.99' or '$29.99'. Return null if not found."
        },
        "Average rating": {
            "type": ["string", "null"], # Allowing string or null
            "description": "The average rating of the main product of the webpage. e.g., '4.5' or '4.5 out of 5 stars'. Return null if not found."
        },
        "Image URL": { # ADDED
            "type": ["string", "null"], # Allowing string or null
            "format": "uri",
            "description": "The URL of the main, primary product image on the webpage. Prefer a high-resolution version. Return null if not found."
        }
    },
    "required": ["Product title"], # Only title is strictly required; price, rating, image_url are optional for schema validity
    "additionalProperties": False
}

_HEADERS_GENERAL_FALLBACK = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
}

# Mapping website names to their configuration modules
SITE_CONFIGS = {
    "Amazon": AMAZON_CONFIG,
    "Bestbuy": BESTBUY_CONFIG,
    "Walmart": WALMART_CONFIG,
    "Newegg": NEWEGG_CONFIG
    # Add other site configs here as they are created and imported
}

WEBSITES_TO_SCRAPE = list(SITE_CONFIGS.keys())

def create_search_url(search_term: str, base_url: str, template: str) -> str:
    encoded = quote_plus(search_term)
    path    = template.format(search_term_encoded=encoded)
    # urljoin handles trailing / nicely
    return urljoin(base_url, path)


def firecrawl_scrape(search_term: str) -> dict:
    """
    Orchestrates scraping for a search term across multiple configured websites using Firecrawl.
    Extracts the first product link and then its details.
    """
    all_sites_product_data = {}
    print(f"\nInitiating Firecrawl multi-site scrape for search term: '{search_term}'")

    for website_name in WEBSITES_TO_SCRAPE:
        print(f"\n--- Processing with Firecrawl: {website_name} ---")
        config_module = SITE_CONFIGS.get(website_name)

        base_url = getattr(config_module, 'BASE_URL', None)
        search_template = getattr(config_module, 'SEARCH_URL_TEMPLATE', None)

        if not base_url or not search_template:
            print(f"Warning: Missing BASE_URL or SEARCH_URL_TEMPLATE for {website_name}. Skipping.")
            all_sites_product_data[website_name] = {
                'source': f'{website_name} (Firecrawl LLM - URL Config Missing)',
                'url': None, 'name': None, 'price': None,
                'average_rating': None, 'image_url': None, # ADDED image_url
                'search_term': search_term
            }
            continue

        # Initialize product_data structure for this site
        current_site_product_data = {
            'source': f'{website_name} (Firecrawl LLM)',
            'url': None, 'name': None, 'price': None,
            'average_rating': None, 'image_url': None, # ADDED image_url
            'search_term': search_term
        }

        target_search_url = create_search_url(search_term, base_url, search_template)
        print(f"Constructed search URL for {website_name}: {target_search_url}")

        first_product_actual_url = extract_url(target_search_url)

        if first_product_actual_url:
            current_site_product_data['url'] = first_product_actual_url
            print(f"Found product link for {website_name}: {first_product_actual_url}")
            
            product_details_dict = extract_product_details(first_product_actual_url)
            
            if product_details_dict:
                current_site_product_data['name'] = product_details_dict.get('name')
                current_site_product_data['image_url'] = product_details_dict.get('image_url') # ADDED
                
                # Price conversion
                price_val = product_details_dict.get('price')
                if price_val is not None:
                    try:
                        if isinstance(price_val, str):
                            # Remove currency symbols, commas, and then convert
                            cleaned_price_str = re.sub(r'[^\d.]', '', price_val)
                            current_site_product_data['price'] = float(cleaned_price_str) if cleaned_price_str else None
                        elif isinstance(price_val, (int, float)):
                            current_site_product_data['price'] = float(price_val)
                        else:
                             current_site_product_data['price'] = None # Or log unexpected type
                    except (ValueError, TypeError):
                        print(f"Warning: Could not convert price '{price_val}' to float for {website_name}. Storing as is or None.")
                        current_site_product_data['price'] = price_val # Store original string if conversion fails, or None
                
                # Rating conversion
                rating_val = product_details_dict.get('average_rating')
                if rating_val is not None:
                    try:
                        if isinstance(rating_val, str):
                             # Extract number from strings like "4.5 out of 5 stars"
                            match = re.search(r'(\d+(\.\d+)?)', rating_val)
                            current_site_product_data['average_rating'] = float(match.group(1)) if match else None
                        elif isinstance(rating_val, (int, float)):
                            current_site_product_data['average_rating'] = float(rating_val)
                        else:
                            current_site_product_data['average_rating'] = None # Or log unexpected type
                    except (ValueError, TypeError):
                        print(f"Warning: Could not convert rating '{rating_val}' to float for {website_name}. Storing as is or None.")
                        current_site_product_data['average_rating'] = rating_val # Store original string or None

                print(f"Extracted details for {website_name}: Name='{current_site_product_data['name']}', Price={current_site_product_data['price']}, Rating={current_site_product_data['average_rating']}, ImageURL='{current_site_product_data['image_url']}'") # ADDED ImageURL
            else:
                print(f"Failed to extract product details from {first_product_actual_url} for {website_name}.")
        else:
            print(f"No product link found for {website_name} using search URL: {target_search_url}")
            # current_site_product_data['url'] remains None

        all_sites_product_data[website_name] = current_site_product_data
    print(all_sites_product_data)
    return all_sites_product_data

def extract_url(url: str):
    payload = {
        "url": url,
        "formats": ["json"],
        "includeTags": ["a"],
        "timeout": 30000,
        "jsonOptions": {
            "schema": FIRST_PRODUCT_URL_SCHEMA,
            "prompt": (
          "Return productUrl with the canonical URL of the FIRST organic "
          "product (ignore sponsored links). "
          "Ignore image links"
          "Output must match the schema exactly—no extra keys."
        )
        }
    }
    headers = {
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
        "Content-Type": "application/json"
    }

    response = requests.request("POST", FIRECRAWL_API_ENDPOINT, json=payload, headers=headers)
    data = response.json()
    product_url = (
        data.get("data", {})
            .get("json", {})
            .get("productUrl")          # returns None if not found
    )
    print(f"product url: {product_url}")

    return product_url

def extract_product_details(product_url):
    payload = {
    "url": product_url,
    "formats": ["json"],
    "onlyMainContent": True,
    "timeout": 30000,
    "jsonOptions": {
        "schema": PRODUCT_DATA_SCHEMA,
        "prompt": (
        "Return the name (title), price, average star rating, and main image URL " # MODIFIED
        "of this webpage's main product. "
        "For price, extract the numeric value or price string. "
        "For average_rating, extract the numeric value if possible (e.g., 4.5) or rating string. "
        "For Image URL, provide the full URL to the primary product image. Return null if not found. " # MODIFIED
        "Output must match the schema exactly—no extra keys."
        )
        }
    }

    headers = {
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
        "Content-Type": "application/json"
    }

    try:
        resp = requests.post(
            FIRECRAWL_API_ENDPOINT,
            json=payload,
            headers=headers
        )
        data = resp.json()
    except (requests.RequestException, ValueError) as exc:
        print(f"Firecrawl request failed for {product_url}: {exc}")
        return None

    if not data.get("success"):
        print(f"Firecrawl error for {product_url}: {data.get('error')}")
        return None

    details = data.get("data", {}).get("json", {})
    if not details:
        print(f"No JSON block returned for {product_url}")
        return None

    # ── normalise key-names so firecrawl_scrape recognises them ──────────
    return {
        "name":            details.get("Product title")      or details.get("name"),
        "price":           details.get("Price")              or details.get("price"),
        "average_rating":  details.get("Average rating")     or details.get("average_rating"),
        "image_url":       details.get("Image URL")          or details.get("image_url") # ADDED
    }


# --- Main Execution ---
if __name__ == "__main__":
    search_term = "anker power bank"
    # url = "https://api.firecrawl.dev/v1/scrape"

    # payload = {
    #     "url": "https://www.amazon.com/s?k=anker+power+bank&field-keywords=anker+power+bank",
    #     "formats": ["json"],
    #     "includeTags": ["a"],
    #     "timeout": 30000,
    #     "jsonOptions": {
    #         "schema": FIRST_PRODUCT_URL_SCHEMA,
    #         "prompt": (
    #       "Return productUrl with the canonical URL of the FIRST organic "
    #       "product (ignore sponsored links). "
    #       "Ignore image links"
    #       "Output must match the schema exactly—no extra keys."
    #     )
    #     }
    # }
    # headers = {
    #     "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
    #     "Content-Type": "application/json"
    # }

    # response = requests.request("POST", url, json=payload, headers=headers)

    # print(response.text)
    config_module = SITE_CONFIGS.get("Amazon")
    all_sites_product_data = {}
    all_sites_product_data["Amazon"] = { # This is for the skip case, if base_url or search_template missing
                'source': f'{"Amazon"} (Firecrawl LLM - URL Config Missing)',
                'url': None, 'name': None, 'price': None,
                'average_rating': None, 'image_url': None, # ADDED image_url
                'search_term': search_term
            }

    base_url = getattr(config_module, 'BASE_URL', None)
    search_template = getattr(config_module, 'SEARCH_URL_TEMPLATE', None)

    if not base_url or not search_template:
        print(f"Warning: Missing BASE_URL or SEARCH_URL_TEMPLATE for Amazon. Skipping.")
        # all_sites_product_data["Amazon"] is already set above for this case
    else: # Added else to only proceed if config is present
        # Initialize product_data structure for this site
        current_site_product_data = {
            'source': f'{"Amazon"} (Firecrawl LLM)',
            'url': None, 'name': None, 'price': None,
            'average_rating': None, 'image_url': None, # ADDED image_url
            'search_term': search_term
        }

        target_search_url = create_search_url(search_term, base_url, search_template)
        print(f"Constructed search URL for Amazon: {target_search_url}")

        first_product_actual_url = extract_url(target_search_url)

        if first_product_actual_url:
            current_site_product_data['url'] = first_product_actual_url
            print(f"Found product link for Amazon: {first_product_actual_url}")
            
            product_details_dict = extract_product_details(first_product_actual_url)
            
            if product_details_dict:
                current_site_product_data['name'] = product_details_dict.get('name')
                current_site_product_data['image_url'] = product_details_dict.get('image_url') # ADDED
                
                # Price conversion
                price_val = product_details_dict.get('price')
                if price_val is not None:
                    try:
                        if isinstance(price_val, str):
                            # Remove currency symbols, commas, and then convert
                            cleaned_price_str = re.sub(r'[^\d.]', '', price_val)
                            current_site_product_data['price'] = float(cleaned_price_str) if cleaned_price_str else None
                        elif isinstance(price_val, (int, float)):
                            current_site_product_data['price'] = float(price_val)
                        else:
                                current_site_product_data['price'] = None # Or log unexpected type
                    except (ValueError, TypeError):
                        print(f"Warning: Could not convert price '{price_val}' to float for Amazon. Storing as is or None.")
                        current_site_product_data['price'] = price_val # Store original string if conversion fails, or None
                
                # Rating conversion
                rating_val = product_details_dict.get('average_rating')
                if rating_val is not None:
                    try:
                        if isinstance(rating_val, str):
                                # Extract number from strings like "4.5 out of 5 stars"
                            match = re.search(r'(\d+(\.\d+)?)', rating_val)
                            current_site_product_data['average_rating'] = float(match.group(1)) if match else None
                        elif isinstance(rating_val, (int, float)):
                            current_site_product_data['average_rating'] = float(rating_val)
                        else:
                            current_site_product_data['average_rating'] = None # Or log unexpected type
                    except (ValueError, TypeError):
                        print(f"Warning: Could not convert rating '{rating_val}' to float for Amazon. Storing as is or None.")
                        current_site_product_data['average_rating'] = rating_val # Store original string or None

                print(f"Extracted details for Amazon: Name='{current_site_product_data['name']}', Price={current_site_product_data['price']}, Rating={current_site_product_data['average_rating']}, ImageURL='{current_site_product_data['image_url']}'") # ADDED ImageURL
            else:
                print(f"Failed to extract product details from {first_product_actual_url} for Amazon.")
        else:
            print(f"No product link found for Amazon using search URL: {target_search_url}")
            # current_site_product_data['url'] remains None

        all_sites_product_data["Amazon"] = current_site_product_data # Assign current_site_product_data if successful
            
    print("\nFinal data for Amazon (from test block):") # Clarified print output
    print(all_sites_product_data.get("Amazon")) # Print only Amazon's data for clarity in test