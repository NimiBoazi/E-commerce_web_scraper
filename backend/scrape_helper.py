# /AS3/AS3_EX1/main_scraper.py
import traceback
import os
import importlib # For dynamically importing site_configs
from dotenv import load_dotenv

# --- Load environment variables from .env file ---
load_dotenv()

# --- Fixed imports for Basic Scrapers --------------------------------------
from AS3_EX1.backend.basic_website_scrapers.basic_amazon_scrape import basic_amazon_scrape
from AS3_EX1.backend.basic_website_scrapers.basic_scrape_bestbuy import basic_bestbuy_scrape
from AS3_EX1.backend.basic_website_scrapers.basic_scrape_walmart import basic_walmart_scrape
from AS3_EX1.backend.basic_website_scrapers.basic_scrape_newegg import basic_newegg_scrape

# --- Imports for Modular LLM Scraper -------------------------------------
LLM_SCRAPER_AVAILABLE = False
try:
    from AS3_EX1.backend.llm_website_scrapers.llm_scraper import (
        llm_site_scrape,
        LLM_MODEL_TO_USE,
        get_gemini_model
    )
    LLM_SCRAPER_AVAILABLE = True
    print("INFO: Modular LLM scraper (llm_site_scrape) imported successfully.")
except ImportError as e:
    print(f"ERROR: Could not import modular LLM scraper components: {e}")
    print("Please ensure 'AS3_EX1/llm_website_scrapers/llm_scraper.py' exists and is correctly structured.")
    def llm_site_scrape(search_query, site_config_module):
        site_name = getattr(site_config_module, 'SITE_NAME', 'Unknown Site')
        print(f"ERROR: llm_site_scrape (Gemini) is not available for {site_name} due to import error.")
        return {'source': f"{site_name} (LLM - Error)", 'url': None, 'name': 'Unavailable', 'price': None, 'search_term': search_query}
    LLM_MODEL_TO_USE = "gemini-model-not-imported"
    def get_gemini_model():
        print("ERROR: get_gemini_model is not available due to import error.")
        return None
# -------------------------------------------------------------------------

# --- Imports for Firecrawl Multisite Scraper ------------------------------
FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE = False
FIRECRAWL_MULTISITE_CONFIGS_FROM_MODULE = {} # Stores SITE_CONFIGS from firecrawl_scraper.py
try:
    from AS3_EX1.backend.firecrawl_scrapers.firecrawl_scraper import (
        firecrawl_scrape as firecrawl_multisite_scrape, # Main multisite scrape function
        SITE_CONFIGS as FIRECRAWL_MULTISITE_MODULE_SITE_CONFIGS,
        FIRECRAWL_API_KEY # Used to check if API key is loaded by that module
    )
    if FIRECRAWL_API_KEY:
        FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE = True
        FIRECRAWL_MULTISITE_CONFIGS_FROM_MODULE = FIRECRAWL_MULTISITE_MODULE_SITE_CONFIGS
        print("INFO: Firecrawl multisite scraper (firecrawl_multisite_scrape) imported successfully and API key seems available.")
    else:
        print("WARNING: Firecrawl multisite scraper imported, but its FIRECRAWL_API_KEY was not found or accessible. Firecrawl scraping will not be available.")
        FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE = False
except ImportError as e:
    print(f"ERROR: Could not import Firecrawl multisite scraper components: {e}")
    print("Please ensure 'AS3_EX1/firecrawl_scrapers/firecrawl_scraper.py' exists and is correctly structured.")
    def firecrawl_multisite_scrape(search_query): # Fallback
        print(f"ERROR: firecrawl_multisite_scrape not available due to import error.")
        return {} # Returns an empty dict as it normally returns a dict of site data
    FIRECRAWL_MULTISITE_CONFIGS_FROM_MODULE = {}
# -------------------------------------------------------------------------

ALL_BASIC_SCRAPER_FUNCTIONS = {
    "Amazon": basic_amazon_scrape,
    "BestBuy": basic_bestbuy_scrape,
    "Walmart": basic_walmart_scrape,
    "Newegg": basic_newegg_scrape,
}

ALL_LLM_SCRAPER_FUNCTIONS = {} # Stores prepared lambda functions for LLM site-by-site scraping

# --- Function to prepare LLM scrapers ---
def _prepare_llm_scrapers():
    global ALL_LLM_SCRAPER_FUNCTIONS
    ALL_LLM_SCRAPER_FUNCTIONS = {} # Reset

    if LLM_SCRAPER_AVAILABLE:
        llm_site_configs_path_base = "AS3_EX1.site_configs"
        # Maps display name to the llm_scraper's site_config file prefix
        llm_site_name_map = {
            "Amazon": "amazon", "BestBuy": "bestbuy",
            "Walmart": "walmart", "Newegg": "newegg",
        }
        for site_display_name, config_prefix in llm_site_name_map.items():
            try:
                config_module_name_llm = f"{llm_site_configs_path_base}.{config_prefix}_config"
                site_config_module_llm = importlib.import_module(config_module_name_llm)
                # Create a lambda that calls llm_site_scrape with the specific config
                ALL_LLM_SCRAPER_FUNCTIONS[site_display_name] = \
                    lambda sq, cfg=site_config_module_llm: llm_site_scrape(sq, cfg)
                print(f"INFO: Successfully prepared LLM scraper for {site_display_name} using {config_module_name_llm}")
            except ImportError:
                print(f"WARNING: LLM configuration module '{config_module_name_llm}' not found for {site_display_name}. LLM scraping for this site might not be available.")
            except Exception as e:
                print(f"WARNING: Failed to prepare LLM scraper for {site_display_name} due to: {e}")

_prepare_llm_scrapers() # Call preparation for LLM scrapers

# --- Helper Function to Print Product Details ---
def _print_single_product_details(product_data, scraper_type_str, context_message="Product Data"):
    print(f"{context_message} ({scraper_type_str.upper()})")
    source = product_data.get('source', 'N/A')
    name = product_data.get('name', 'N/A')
    price = product_data.get('price')
    url = product_data.get('url', 'N/A')
    image_url = product_data.get('image_url', 'N/A')
    average_rating = product_data.get('average_rating')
    error_msg = product_data.get('error')
    search_term_val = product_data.get('search_term', 'N/A (not in data)') # Added for consistency

    print(f"  Source: {source}")
    print(f"  Search Term: {search_term_val}")
    print(f"  Name: {name}")
    print(f"  Price: ${price:.2f}" if isinstance(price, (int, float)) else f"  Price: {price if price is not None else 'Not found'}")
    print(f"  URL: {url}")
    print(f"  Image URL: {image_url}")
    print(f"  Average Rating: {average_rating}" if average_rating is not None else "  Average Rating: Not found")
    
    if error_msg:
        print(f"  Error Message: {error_msg}")

# --- Main Orchestration Function ---
def run_scrapers(search_query, scraper_type="basic", sites_to_scrape=None, verbose_testing=True):
    scraper_type_str = scraper_type.lower()
    if scraper_type_str not in ["basic", "llm", "firecrawl"]:
        print(f"Error: Invalid scraper_type '{scraper_type}'. Must be 'basic', 'llm', or 'firecrawl'.")
        return []

    if verbose_testing:
        print(f"\n--- RUNNING {scraper_type_str.upper()} SCRAPERS for '{search_query}' (Verbose Mode) ---")
        if scraper_type_str == "llm" and LLM_SCRAPER_AVAILABLE:
            print(f"Attempting to use LLM Model: {LLM_MODEL_TO_USE}")
        elif scraper_type_str == "firecrawl" and FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE:
            print(f"Attempting to use Firecrawl Multisite Scraper.")

    results_list = [] # Stores successfully scraped product_data dicts

    # --- Handling for "firecrawl" (multisite) mode ---
    if scraper_type_str == "firecrawl":
        if not FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE:
            print("ERROR: Firecrawl multisite scraper is not available or API key not loaded. Cannot run in Firecrawl mode.")
            return []
        
        print(f"Executing Firecrawl multisite scrape for '{search_query}'...")
        try:
            # firecrawl_multisite_scrape returns a dictionary: { "SiteName": product_data_dict, ... }
            all_sites_data_from_firecrawl = firecrawl_multisite_scrape(search_query)
            
            if not all_sites_data_from_firecrawl:
                if verbose_testing: print("Firecrawl multisite scrape returned no data.")
                return []

            sites_to_consider_keys = []
            if sites_to_scrape: # User specified particular sites
                sites_to_consider_keys = [
                    site for site in sites_to_scrape 
                    if site in all_sites_data_from_firecrawl
                ]
                unknown_requested = [
                    site for site in sites_to_scrape if site not in all_sites_data_from_firecrawl
                ]
                if unknown_requested and verbose_testing:
                    print(f"  INFO: Firecrawl multisite scraper did not return data for requested sites: {unknown_requested} (they might not be in its SITE_CONFIGS or failed internally).")
            else: # No specific sites requested, take all results from firecrawl_multisite_scrape
                sites_to_consider_keys = list(all_sites_data_from_firecrawl.keys())

            for site_name_fc in sites_to_consider_keys:
                product_data = all_sites_data_from_firecrawl.get(site_name_fc)
                if product_data:
                    is_successful_scrape = product_data.get('name') and product_data.get('url') and not product_data.get('error')
                    if is_successful_scrape:
                        results_list.append(product_data)
                        if verbose_testing:
                            _print_single_product_details(product_data, scraper_type_str, context_message=f"  SUCCESS (Firecrawl): Data found for {site_name_fc}")
                    elif verbose_testing:
                        context_msg_fc_debug = f"  DEBUG (Firecrawl): {'Error data' if product_data.get('error') else 'Partial/invalid data'} from {site_name_fc}"
                        print(f"  INFO (Firecrawl): {'Error' if product_data.get('error') else 'Partial or invalid data'} for {site_name_fc}. Skipping result.")
                        _print_single_product_details(product_data, scraper_type_str, context_message=context_msg_fc_debug)
                elif verbose_testing:
                     print(f"  INFO (Firecrawl): No product data object found for {site_name_fc} in Firecrawl's results.")
        except Exception as e:
            if verbose_testing:
                print(f"!!! An unhandled error occurred during 'firecrawl_multisite_scrape' call for '{search_query}': {e}")
                traceback.print_exc()
        
        if verbose_testing:
            print(f"\n--- {scraper_type_str.upper()} (Multisite) RUN COMPLETED for '{search_query}' ---")
            if not results_list: print(f"No data was successfully scraped using {scraper_type_str} (Multisite).")
            else: print(f"Successfully scraped data using {scraper_type_str} (Multisite) for {len(results_list)} products.")
        return results_list
    
    # --- Handling for "basic" and "llm" (site-by-site modes) ---
    active_scrapers_map = {}
    if scraper_type_str == "basic":
        active_scrapers_map = ALL_BASIC_SCRAPER_FUNCTIONS
    elif scraper_type_str == "llm":
        if not LLM_SCRAPER_AVAILABLE:
            print("ERROR: LLM scraper components are not available. Cannot run LLM scrapers.")
            return []
        active_scrapers_map = ALL_LLM_SCRAPER_FUNCTIONS
        if not os.getenv("GOOGLE_API_KEY") or get_gemini_model() is None:
            print("CRITICAL ERROR: Google Gemini prerequisites not met for LLM mode. Aborting LLM scrape run.")
            if verbose_testing: print(f"\n--- {scraper_type_str.upper()} SCRAPERS RUN HALTED for '{search_query}' ---")
            return []

    sites_to_run_keys = []
    if not sites_to_scrape:
        sites_to_run_keys = list(active_scrapers_map.keys())
        if verbose_testing: print(f"No specific sites provided, running all available {scraper_type_str} scrapers: {sites_to_run_keys}")
    else:
        sites_to_run_keys = [site for site in sites_to_scrape if site in active_scrapers_map]
        unknown_sites = [site for site in sites_to_scrape if site not in active_scrapers_map]
        if unknown_sites and verbose_testing:
            print(f"Warning: The following requested sites are not defined/available for {scraper_type_str} scraping: {unknown_sites}")
    
    if not sites_to_run_keys:
        if verbose_testing:
            no_sites_msg = f"No valid/available {scraper_type_str} scrapers found"
            if sites_to_scrape: no_sites_msg += f" in the provided list: {sites_to_scrape}"
            else: no_sites_msg += "."
            print(no_sites_msg)
        return []
    
    if not active_scrapers_map and scraper_type_str == "llm": # Basic always has a map
        print(f"INFO: No {scraper_type_str.upper()} scraper configurations were successfully loaded. Cannot proceed.")
        return []

    for site_name_key in sites_to_run_keys:
        product_data_site = None 
        if verbose_testing: print(f"\n----- {scraper_type_str.capitalize()} Scraping: {site_name_key} -----")

        try:
            scraper_func_or_lambda = active_scrapers_map[site_name_key]
            product_data_site = scraper_func_or_lambda(search_query) # For both basic and LLM
        except Exception as e:
            if verbose_testing:
                print(f"!!! An unhandled error occurred while {scraper_type_str} scraping {site_name_key} for '{search_query}': {e}")
                traceback.print_exc()
            product_data_site = {'source': f'{site_name_key} ({scraper_type_str.upper()} - Unhandled Exception)', 'url': None, 'name': 'Unhandled Exception', 'price': None, 
                            'average_rating': None, 'image_url': None, 'error': str(e), 'search_term': search_query}

        if product_data_site is None:
             product_data_site = {'source': f'{site_name_key} ({scraper_type_str.upper()} - None Returned)', 'url': None, 'name': 'None Returned by Scraper', 'price': None, 
                             'average_rating': None, 'image_url': None, 'error': 'Scraper function returned None', 'search_term': search_query}
        
        # Ensure search_term is in product_data if not already
        if 'search_term' not in product_data_site:
            product_data_site['search_term'] = search_query


        is_successful_scrape_site = product_data_site.get('name') and product_data_site.get('url') and not product_data_site.get('error')

        if is_successful_scrape_site:
            results_list.append(product_data_site)
            if verbose_testing:
                _print_single_product_details(product_data_site, scraper_type_str, context_message=f"  SUCCESS: Data found for {site_name_key}")
        elif verbose_testing:
            context_msg_debug = f"  DEBUG: {'Error data' if product_data_site.get('error') else 'Partial/invalid data'} from {site_name_key}"
            print(f"  INFO: {'Error' if product_data_site.get('error') else 'Partial or invalid data'} from {scraper_type_str} scraper for {site_name_key}. Skipping result.")
            _print_single_product_details(product_data_site, scraper_type_str, context_message=context_msg_debug)

        if verbose_testing: print(f"----- Finished {site_name_key} ({scraper_type_str.capitalize()}) -----")

    if verbose_testing: # This summary is for site-by-site modes (basic, llm)
        print(f"\n--- {scraper_type_str.upper()} SCRAPERS RUN COMPLETED for '{search_query}' ---")
        if not results_list: print(f"No data was successfully scraped using {scraper_type_str} methods from the selected site(s).")
        else: print(f"Successfully scraped data using {scraper_type_str} methods from {len(results_list)} of the selected site(s).")

    return results_list

# --- Main Execution Block ---
if __name__ == '__main__':
    SCRAPER_MODE = "basic"  # Options: "basic", "llm", "firecrawl"
    SEARCH_QUERY = "logitech mouse"
    # SITES_TO_RUN can filter output for "firecrawl" mode or select sites for "basic"/"llm"
    # SITES_TO_RUN = ["Amazon", "Newegg"]
    SITES_TO_RUN = None
    VERBOSE_OUTPUT = True
    
    print(f"--- Main execution: Scraping for '{SEARCH_QUERY}' using {SCRAPER_MODE.upper()} scrapers ---")

    mode_ready = False
    if SCRAPER_MODE == "basic":
        mode_ready = True
    elif SCRAPER_MODE == "llm":
        if not LLM_SCRAPER_AVAILABLE:
            print("FATAL: LLM Scraper module is not available. Cannot run in LLM mode.")
        elif not os.getenv("GOOGLE_API_KEY"):
            print("!!! IMPORTANT: GOOGLE_API_KEY NOT SET. LLM (Gemini) scrapers will likely fail. !!!")
        elif get_gemini_model() is None: # Checks model initialization
            print(f"!!! IMPORTANT: Google Gemini model ({LLM_MODEL_TO_USE}) could not be initialized. !!!")
        else:
            print(f"LLM (Gemini - {LLM_MODEL_TO_USE}) ready.")
            mode_ready = True
    elif SCRAPER_MODE == "firecrawl":
        if not FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE:
            print("FATAL: Firecrawl Multisite Scraper module not available or its API key check failed. Cannot run in Firecrawl mode.")
        elif not FIRECRAWL_MULTISITE_CONFIGS_FROM_MODULE and VERBOSE_OUTPUT:
             print("WARNING: Firecrawl Multisite scraper is available, but it reported no site configurations (SITE_CONFIGS was empty in firecrawl_scraper.py). It might not scrape any sites unless SITES_TO_RUN specifies sites it can handle through other means.")
             mode_ready = True # Allow to proceed, firecrawl_multisite_scrape might have defaults or handle empty SITES_TO_RUN
        else:
            print("Firecrawl Multisite scraper ready.")
            mode_ready = True

    if not mode_ready:
        print(f"Aborting script as prerequisites for {SCRAPER_MODE.upper()} mode are not met.")
        exit()

    print(f"Sites to run/filter for: {SITES_TO_RUN if SITES_TO_RUN else f'All available/returned for {SCRAPER_MODE} mode'}")
    if SITES_TO_RUN is None and VERBOSE_OUTPUT:
        if SCRAPER_MODE == "basic": print(f"  (Available for basic: {list(ALL_BASIC_SCRAPER_FUNCTIONS.keys())})")
        elif SCRAPER_MODE == "llm": print(f"  (Available for LLM: {list(ALL_LLM_SCRAPER_FUNCTIONS.keys())})")
        elif SCRAPER_MODE == "firecrawl":
            print(f"  (Firecrawl Multisite will attempt sites defined in its internal SITE_CONFIGS: {list(FIRECRAWL_MULTISITE_CONFIGS_FROM_MODULE.keys())})")
    print(f"Verbose output: {VERBOSE_OUTPUT}")

    scraped_data_list = run_scrapers(
        search_query=SEARCH_QUERY,
        scraper_type=SCRAPER_MODE,
        sites_to_scrape=SITES_TO_RUN,
        verbose_testing=VERBOSE_OUTPUT
    )

    # Print final collected data, especially if verbose was off during run_scrapers for site-by-site
    # or to provide a clean summary after Firecrawl multisite's verbose output.
    if scraped_data_list:
        print(f"\n--- Final Collected Data ({SCRAPER_MODE.upper()}) for '{SEARCH_QUERY}' ---")
        for i, product in enumerate(scraped_data_list):
            # Use a slightly different context message if not verbose, or for summary
            summary_context = "Product Details" if not VERBOSE_OUTPUT else f"Summary Result {i+1}"
            _print_single_product_details(product, SCRAPER_MODE, context_message=f"\n{summary_context}:")
    else:
        print(f"\nNo data successfully collected for '{SEARCH_QUERY}' using {SCRAPER_MODE.upper()} scrapers from the specified/available sites.")

    # Final reminders
    print("\n--- Reminders ---")
    if SCRAPER_MODE == "basic":
        print("- Basic Mode: Reliability varies. Selectors change frequently.")
    elif SCRAPER_MODE == "llm" and LLM_SCRAPER_AVAILABLE:
        print(f"- LLM Mode (Gemini - {LLM_MODEL_TO_USE}): Incurs API costs. Check 'debug_html_pages'.")
    elif SCRAPER_MODE == "firecrawl" and FIRECRAWL_MULTISITE_SCRAPER_AVAILABLE:
        print(f"- Firecrawl Multisite Mode: Uses Firecrawl's APIs. Incurs API costs. Relies on 'firecrawl_scraper.py'.")