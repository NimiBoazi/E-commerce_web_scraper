# AS3_EX1/backend/scrapers/main_basic_scraper.py
import traceback
from typing import List, Dict, Any, Callable

# --- Import your individual basic scraper functions ---
# The import paths are based on your provided main_scraper.py.
# Ensure these paths correctly point to your scraper files and functions.
try:
    from AS3_EX1.backend.basic_website_scrapers.basic_amazon_scrape import basic_amazon_scrape
    from AS3_EX1.backend.basic_website_scrapers.basic_scrape_bestbuy import basic_bestbuy_scrape
    from AS3_EX1.backend.basic_website_scrapers.basic_scrape_walmart import basic_walmart_scrape
    from AS3_EX1.backend.basic_website_scrapers.basic_scrape_newegg import basic_newegg_scrape

    # This dictionary maps a site name (for display/source attribution) to its scraper function.
    # Each scraper function should take a single argument (product_name: str)
    # and return a dictionary of scraped data.
    ALL_BASIC_SCRAPER_FUNCTIONS: Dict[str, Callable[[str], Dict[str, Any]]] = {
        "Amazon": basic_amazon_scrape,
        "BestBuy": basic_bestbuy_scrape,
        "Walmart": basic_walmart_scrape,
        "Newegg": basic_newegg_scrape,
    }
    print("INFO: main_basic_scraper.py - Individual basic scrapers imported successfully.")

except ImportError as e:
    print(f"ERROR: main_basic_scraper.py - Failed to import one or more basic scrapers: {e}")
    print("Please ensure scraper files exist at the specified paths, are correctly named,")
    print("and that your PYTHONPATH is set up correctly if AS3_EX1 is not in the current working directory structure.")
    print("Basic scraping will use fallback functions that return error messages.")

    def _fallback_scraper_factory(site_name_display: str, import_error: Exception):
        def _fallback_scraper(product_name: str) -> Dict[str, Any]:
            return {
                "title": f"Scraper for {site_name_display} unavailable",
                "price": None,
                "url": None,
                "source": f"{site_name_display} (Basic - Import Error)",
                "description": f"Import failed for {site_name_display} scraper: {import_error}",
                "image_url": None,
                "error": f"Import failed for {site_name_display} scraper: {import_error}",
            }
        return _fallback_scraper

    ALL_BASIC_SCRAPER_FUNCTIONS: Dict[str, Callable[[str], Dict[str, Any]]] = {
        "Amazon": _fallback_scraper_factory("Amazon", e),
        "BestBuy": _fallback_scraper_factory("BestBuy", e),
        "Walmart": _fallback_scraper_factory("Walmart", e),
        "Newegg": _fallback_scraper_factory("Newegg", e),
    }


def run_all_basic_scrapers(product_name: str) -> List[Dict[str, Any]]:
    """
    Runs all configured basic scrapers for the given product name.
    Each individual scraper function is expected to return a dictionary with keys like:
    'name' (product title), 'price', 'url', 'image_url', 'description', and optionally 'error'.
    This function transforms that data to match the frontend's ScrapedItem structure.

    Args:
        product_name: The name of the product to search for.

    Returns:
        A list of dictionaries, where each dictionary contains scraped data
        for a product.
    """
    all_results: List[Dict[str, Any]] = []
    print(f"\n--- Orchestrating ALL BASIC SCRAPERS for product: '{product_name}' ---")

    if not ALL_BASIC_SCRAPER_FUNCTIONS:
        print("WARNING: main_basic_scraper.py - No basic scraper functions are defined or loaded.")
        return []

    for site_name, scraper_function in ALL_BASIC_SCRAPER_FUNCTIONS.items():
        print(f"  -> Attempting BASIC scrape for '{product_name}' on {site_name}...")
        try:
            # Call the individual scraper function (e.g., basic_amazon_scrape(product_name))
            raw_data: Dict[str, Any] = scraper_function(product_name)

            if not raw_data or not isinstance(raw_data, dict):
                print(f"  INFO: {site_name} scraper returned no data or invalid data for '{product_name}'.")
                # Optionally, create an error entry if desired for "no data" scenarios
                # all_results.append({
                #     "title": f"No data from {site_name} for '{product_name}'", "price": None, "url": None,
                #     "source": f"{site_name} (Basic - No Data)", "description": None, "image_url": None,
                #     "error": "Scraper returned no data"
                # })
                continue

            # --- Transform raw_data to match frontend's ScrapedItem structure ---
            # Frontend expects 'title'. Your old main_scraper used 'name'.
            product_title = raw_data.get("title", raw_data.get("name", "N/A")) # Prioritize 'title', fallback to 'name'

            price_value = raw_data.get("price")
            if isinstance(price_value, (int, float)):
                formatted_price = f"${price_value:.2f}" # Basic currency formatting
            elif isinstance(price_value, str):
                formatted_price = price_value # Assume it's already a string
        
            # Get average_rating (assuming individual basic scrapers might return it as float/int or string)
            rating_value = raw_data.get("average_rating")
            formatted_rating = None
            if isinstance(rating_value, (int, float)):
                formatted_rating = f"{rating_value:.1f}"
            elif isinstance(rating_value, str): # If it's already a string like "4.5"
                formatted_rating = rating_value
            
            error_message = raw_data.get("error")

            transformed_data = {
                "title": product_title,
                "price": formatted_price,
                "url": raw_data.get("url"),
                "source": f"{site_name} (Basic)",
                # "description": raw_data.get("description"), # Can be removed if not used
                "image_url": raw_data.get("image_url"),
                "average_rating": formatted_rating,         # ADDED
                "error": error_message,
            }

            # Only add if essential data (title and URL) is present, unless there's an explicit error reported by the scraper
            if (transformed_data["title"] != "N/A" and transformed_data["url"]) or transformed_data["error"]:
                all_results.append(transformed_data)
                if transformed_data["error"]:
                    print(f"  INFO: {site_name} scraper for '{product_name}' returned an error: {transformed_data['error']}")
                else:
                    print(f"  SUCCESS: Data collected from {site_name} for '{product_name}'.")
            else:
                print(f"  INFO: Partial data from {site_name} for '{product_name}' (missing title/URL and no explicit error). Skipping.")

        except Exception as e:
            print(f"  CRITICAL ERROR: Exception during {site_name} basic scrape for '{product_name}': {e}")
            traceback.print_exc()
            # Add an error entry to the results for critical failures
            all_results.append({
                "title": f"Error scraping {site_name}",
                "price": None,
                "url": None,
                "source": f"{site_name} (Basic - Exception)",
                "description": f"A critical error occurred: {str(e)}",
                "image_url": None,
                "error": str(e),
            })

    if not all_results:
        print(f"--- Basic scraping run completed for '{product_name}'. NO successful results. ---")
    else:
        print(f"--- Basic scraping run completed for '{product_name}'. Collected {len(all_results)} item(s). ---")
    print(all_results)
    return all_results

# --- For testing this module directly (optional) ---
if __name__ == '__main__':
    print("\n" + "="*50)
    print("Running main_basic_scraper.py directly for testing...")
    print("="*50 + "\n")
    
    # This section is for direct testing.
    # IMPORTANT: For the imports at the top of the file to work when running directly,
    # your project's root directory (the one containing AS3_EX1) must be in PYTHONPATH.
    # You can set it temporarily:
    # export PYTHONPATH=/path/to/your_project_root:$PYTHONPATH (Linux/macOS)
    # set PYTHONPATH=C:\path\to\your_project_root;%PYTHONPATH% (Windows CMD)
    # $env:PYTHONPATH="C:\path\to\your_project_root;" + $env:PYTHONPATH (Windows PowerShell)
    # Or, you might need to adjust sys.path here if you don't want to modify environment variables.
    
    # A simple sys.path modification for testing (remove or comment out for production use with FastAPI)
    import sys
    import os
    # Assuming this script is at AS3_EX1/backend/scrapers/main_basic_scraper.py
    # Go up three levels to reach the directory containing AS3_EX1
    # project_root_parent = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    # if project_root_parent not in sys.path:
    #     sys.path.insert(0, project_root_parent)
    #     print(f"INFO (direct test): Added '{project_root_parent}' to sys.path for imports.")


    test_product_query = "gaming laptop"
    print(f"Test query: '{test_product_query}'")

    results = run_all_basic_scrapers(test_product_query)

    if results:
        print("\n--- Test Run Results ---")
        for i, item_data in enumerate(results):
            print(f"\nItem {i+1}:")
            for key, value in item_data.items():
                print(f"  {key}: {value}")
    else:
        print("\n--- Test Run Results: No data was returned. ---")
    
    print("\n" + "="*50)
    print("Direct test finished.")
    print("="*50 + "\n")