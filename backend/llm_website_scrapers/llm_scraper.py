# /AS3/AS3_EX1/llm_website_scrapers/llm_scraper.py

import os
import json
import re
from urllib.parse import quote_plus
import requests
import google.generativeai as genai
from google.generativeai.types import GenerationConfig, HarmCategory, HarmBlockThreshold
from dotenv import load_dotenv

# Assuming common_utils.py is in a location accessible via PYTHONPATH or relative import
# If AS3_EX1 is a package and this script is outside it, adjust the import.
# For simplicity, if common_utils.py is in the same directory or a known path:
# from common_utils import make_absolute_url (if you move it out of AS3_EX1)
# For now, assuming AS3_EX1 structure is maintained for common_utils
from AS3_EX1.backend.utils.basic_scrape_utils import make_absolute_url
import AS3_EX1.backend.site_configs.amazon_config as AMAZON_CONFIG
import AS3_EX1.backend.site_configs.bestbuy_config as BESTBUY_CONFIG
import AS3_EX1.backend.site_configs.walmart_config as WALMART_CONFIG
import AS3_EX1.backend.site_configs.newegg_config as NEWEGG_CONFIG

# ---- LOAD ENVIRONMENT VARIABLES ----
load_dotenv()
# ------------------------------------

# Mapping website names to their configuration modules
SITE_CONFIGS = {
    "Amazon": AMAZON_CONFIG,
    "Bestbuy": BESTBUY_CONFIG,
    "Walmart": WALMART_CONFIG,
    "Newegg": NEWEGG_CONFIG
    # Add other site configs here as they are created and imported
}

WEBSITES_TO_SCRAPE = list(SITE_CONFIGS.keys())
VERBOSE_LLM_OUTPUT = True
LLM_MODEL_TO_USE = os.getenv("GEMINI_MODEL_NAME", "gemini-2.0-flash")
_gemini_model_instance = None

# --- HTML Saving Helper (Unchanged) ---
def save_html_to_file(html_content, filename_prefix, search_term_or_page_id, directory="debug_html_pages"):
    if not html_content:
        print(f"No HTML content to save for {filename_prefix}.")
        return
    if not os.path.exists(directory):
        try:
            os.makedirs(directory)
            print(f"Created directory: {directory}")
        except OSError as e:
            print(f"Error creating directory {directory}: {e}. Saving to current directory.")
            directory = "."
    safe_id = "".join(c if c.isalnum() else "_" for c in str(search_term_or_page_id))
    filename_base = f"{filename_prefix}_{safe_id}"
    max_len_base = 100
    if len(filename_base) > max_len_base:
        filename_base = filename_base[:max_len_base]
    # filename = os.path.join(directory, f"{filename_base}.html")
    # try:
    #     with open(filename, "w", encoding="utf-8") as f:
    #         f.write(html_content)
    #     print(f"HTML content intended for LLM saved to: {os.path.abspath(filename)}")
    # except Exception as e:
    #     print(f"Error saving HTML to {filename}: {e}")

# --- Gemini Model Initialization (Generalized Logging) ---
def get_gemini_model():
    global _gemini_model_instance
    if _gemini_model_instance is None:
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            print(f"LLM Scraper: Attempting to configure Google Gemini with API key.") # Generalized
            try:
                genai.configure(api_key=api_key)
                safety_settings = {
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                }
                _gemini_model_instance = genai.GenerativeModel(
                    LLM_MODEL_TO_USE,
                    safety_settings=safety_settings
                )
                print(f"LLM Scraper: Google Gemini model ({LLM_MODEL_TO_USE}) initialized successfully.") # Generalized
            except Exception as e:
                print(f"LLM Scraper: Error initializing Google Gemini model: {e}") # Generalized
                _gemini_model_instance = None
        else:
            print("LLM Scraper: CRITICAL - GOOGLE_API_KEY not found. Gemini model cannot be initialized.") # Generalized
            _gemini_model_instance = None
    return _gemini_model_instance

# --- HTML Fetching (Unchanged) ---
def get_html_content(url, headers, session, specific_timeout=20):
    try:
        response = session.get(url, headers=headers, timeout=specific_timeout)
        print(f"Fetched {url} with status code: {response.status_code}")
        response.raise_for_status()
        return response.text
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error fetching {url}: {e}")
        if e.response is not None:
            print(f"Error page content preview (first 500 chars): {e.response.text[:500]}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"Request Error fetching {url}: {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred while fetching {url}: {e}")
        return None

# --- LLM I/O Printing (Unchanged) ---
def _print_llm_io(title, content, is_json=False):
    if not VERBOSE_LLM_OUTPUT:
        return
    print("\n" + "="*10 + f" LLM I/O: {title} " + "="*10)
    if is_json:
        try:
            parsed_json = json.loads(content)
            print(json.dumps(parsed_json, indent=2))
        except json.JSONDecodeError:
            print(content)
    else:
        print(content)
    print("="* (30 + len(title)))
    print("")

# --- LLM Call (Generalized Logging) ---
def _call_llm_with_prompt(prompt_text, purpose_description, expect_json=False):
    model = get_gemini_model()
    if not model:
        print(f"LLM Scraper: Google Gemini model not available. Cannot make LLM call for {purpose_description}.") # Generalized
        return None

    print(f"LLM Scraper: Sending request to Google Gemini ({LLM_MODEL_TO_USE}) for {purpose_description}...") # Generalized
    try:
        generation_config_params = {
            "temperature": 0.1,
            "max_output_tokens": 4096 if expect_json else 1024,
        }
        if expect_json and LLM_MODEL_TO_USE.startswith("gemini-1.5"):
             generation_config_params["response_mime_type"] = "application/json"
        config = GenerationConfig(**generation_config_params)
        response = model.generate_content(prompt_text, generation_config=config)
        response_content = ""
        try:
            if response.parts:
                response_content = "".join(part.text for part in response.parts if hasattr(part, 'text')).strip()
            elif hasattr(response, 'text'):
                 response_content = response.text.strip()
        except ValueError as ve:
            print(f"LLM Scraper: Gemini response content potentially blocked or unavailable for {purpose_description}: {ve}") # Generalized
            if hasattr(response, 'prompt_feedback') and response.prompt_feedback:
                print(f"LLM Scraper: Prompt feedback: {response.prompt_feedback}")
            if hasattr(response, 'candidates') and response.candidates:
                for i, candidate in enumerate(response.candidates):
                    print(f"  Candidate {i+1} - Finish Reason: {candidate.finish_reason}")
                    if hasattr(candidate, 'safety_ratings') and candidate.safety_ratings:
                        print(f"  Candidate {i+1} - Safety Ratings: {candidate.safety_ratings}")
            return None
        except Exception as e_resp:
            print(f"LLM Scraper: Error accessing Gemini response content for {purpose_description}: {type(e_resp).__name__} - {e_resp}") # Generalized
            return None
        print(f"LLM Scraper: Received response from Google Gemini for {purpose_description}.") # Generalized
        _print_llm_io(f"RESPONSE for: {purpose_description}", response_content, is_json=expect_json)
        return response_content
    except Exception as e:
        print(f"LLM Scraper: Error during LLM call for {purpose_description}: {type(e).__name__} - {e}") # Generalized
        if VERBOSE_LLM_OUTPUT:
            import traceback
            traceback.print_exc()
        return None

# --- Site-Agnostic Link Extraction ---
def extract_first_product_link_with_llm(html_content, prompt_template, site_name, search_url_base, search_term_for_filename):
    if not html_content:
        print(f"LLM Scraper ({site_name}): No search page HTML provided for link extraction.")
        return None

    truncated_html = html_content[:200000]
    # Format the prompt with site-specific details
    prompt = prompt_template.format(
        site_name=site_name,
        search_url_base=search_url_base,
        truncated_html=truncated_html
    )

    purpose = f"extracting first product link from {site_name} search results"
    response_content = _call_llm_with_prompt(prompt, purpose, expect_json=False)

    if not response_content:
        print(f"LLM Scraper ({site_name}): No response from LLM for product link extraction.")
        return None

    cleaned_response = response_content.strip()
    if cleaned_response.startswith("```") and cleaned_response.endswith("```"):
        cleaned_response = cleaned_response[3:-3].strip()
    elif cleaned_response.startswith("`") and cleaned_response.endswith("`"):
        cleaned_response = cleaned_response[1:-1].strip()

    if cleaned_response and cleaned_response != "NOT_FOUND" and cleaned_response.startswith("/"):
        # Basic validation, specific sites might need more (e.g., "/dp/" for Amazon)
        # This could be enhanced with a site_config regex or list of valid path starts
        if len(cleaned_response) > 3: # A very basic check
            print(f"LLM Scraper ({site_name}): Extracted product link: {cleaned_response}")
            return cleaned_response
        else:
            print(f"LLM Scraper ({site_name}): LLM returned a path that doesn't look like a product link after cleaning: '{cleaned_response}' (Original: '{response_content}')")
            return None
    elif cleaned_response == "NOT_FOUND":
        print(f"LLM Scraper ({site_name}): LLM indicated no suitable product link found on search page.")
        return None
    else:
        print(f"LLM Scraper ({site_name}): LLM returned unexpected format for product link after cleaning: '{cleaned_response}' (Original: '{response_content}')")
        return None

# --- Site-Agnostic Detail Extraction ---
def extract_product_details_with_llm(html_content, prompt_template, site_name, product_url, product_id_for_filename):
    if not html_content:
        print(f"LLM Scraper ({site_name}): No product page HTML provided for detail extraction.")
        return None

    truncated_html = html_content[:300000]
    # Format the prompt with site-specific details
    prompt = prompt_template.format(
        site_name=site_name,
        product_url=product_url,
        truncated_html=truncated_html
    )

    purpose = f"extracting product details from {site_name} product page"
    response_content = _call_llm_with_prompt(prompt, purpose, expect_json=True)

    if not response_content:
        return None
    try:
        if isinstance(response_content, dict):
            extracted_data = response_content
        else:
            if response_content.startswith("```json"):
                response_content = response_content[len("```json"):]
            if response_content.startswith("```"):
                response_content = response_content[len("```"):]
            if response_content.endswith("```"):
                response_content = response_content[:-len("```")]
            response_content = response_content.strip()
            extracted_data = json.loads(response_content)

        # Ensure all expected keys are present, even if null
        final_data = {
            'name': extracted_data.get('name'),
            'price': extracted_data.get('price'),
            'average_rating': extracted_data.get('average_rating'),
            'image_url': extracted_data.get('image_url')
        }
        return final_data
    except json.JSONDecodeError as e:
        print(f"LLM Scraper ({site_name}): Failed to decode JSON from LLM response for {purpose}: {e}")
        return None
    except Exception as ex:
        print(f"LLM Scraper ({site_name}): Error processing LLM response for {purpose}: {ex}")
        return None

# --- GENERIC LLM SCRAPER FUNCTION ---
def llm_site_scrape(search_term, site_config):
    """
    Scrapes a given site for a search term using LLM based on the provided site_config.

    Args:
        search_term (str): The product or item to search for.
        site_config (module): A configuration module for the target site.
                              Expected attributes: SITE_NAME, BASE_URL, SEARCH_URL_TEMPLATE, HEADERS,
                                                   PROMPT_SEARCH_RESULT_LINK_EXTRACTION,
                                                   PROMPT_PRODUCT_DETAIL_EXTRACTION,
                                                   SEARCH_RESULTS_FILENAME_PREFIX,
                                                   PRODUCT_PAGE_FILENAME_PREFIX.
    Returns:
        dict: Scraped product data.
    """
    print(f"LLM Scraping {site_config.SITE_NAME} for: {search_term}")

    search_term_encoded = quote_plus(search_term)
    search_path = site_config.SEARCH_URL_TEMPLATE.format(search_term_encoded=search_term_encoded)
    current_search_url = site_config.BASE_URL + search_path

    product_data = {
        'source': f'{site_config.SITE_NAME} (Gemini LLM - {LLM_MODEL_TO_USE})',
        'url': None, 'name': None, 'price': None,
        'average_rating': None, 'image_url': None,
        'search_term': search_term # Good to keep track of original search term
    }

    model_test = get_gemini_model()
    if not model_test:
        print(f"LLM Scraper ({site_config.SITE_NAME}): Google Gemini model could not be initialized. Aborting scrape.")
        return product_data

    with requests.Session() as session:
        session.headers.update(site_config.HEADERS)

        print(f"{site_config.SITE_NAME} (LLM): Attempting to fetch search page: {current_search_url}")
        search_page_html = get_html_content(current_search_url, site_config.HEADERS, session, specific_timeout=30)

        if search_page_html:
            save_html_to_file(search_page_html, site_config.SEARCH_RESULTS_FILENAME_PREFIX, search_term)
        else:
            print(f"{site_config.SITE_NAME} (LLM): Failed to fetch search results page HTML, nothing to save.")
            return product_data

        print(f"{site_config.SITE_NAME} (LLM): Asking Gemini LLM to find first product link from search results...")
        product_relative_url = extract_first_product_link_with_llm(
            search_page_html,
            site_config.PROMPT_SEARCH_RESULT_LINK_EXTRACTION,
            site_config.SITE_NAME,
            site_config.BASE_URL,
            search_term
        )

        if not product_relative_url:
            print(f"{site_config.SITE_NAME} (LLM): Gemini LLM could not extract a product link from search results.")
            return product_data

        product_page_url = make_absolute_url(site_config.BASE_URL, product_relative_url)

        if not product_page_url:
            print(f"{site_config.SITE_NAME} (LLM): Could not construct absolute product page URL from relative: {product_relative_url}")
            return product_data
        product_data['url'] = product_page_url

        print(f"{site_config.SITE_NAME} (LLM): Navigating to product page: {product_page_url}")
        # Create a somewhat unique ID for filename from URL or search term
        if hasattr(site_config, 'get_product_id_from_url'): # More robust way if site has clear IDs
             product_page_id_for_filename = site_config.get_product_id_from_url(product_page_url)
        elif '/dp/' in product_page_url: # Amazon-like heuristic
             product_page_id_for_filename = product_page_url.split('/dp/')[-1].split('/')[0]
        else: # Generic fallback
             product_page_id_for_filename = re.sub(r'\W+', '_', product_page_url.split('/')[-1] if product_page_url.split('/')[-1] else search_term)[:50]


        product_page_html = get_html_content(product_page_url, site_config.HEADERS, session, specific_timeout=30)

        if product_page_html:
            save_html_to_file(product_page_html, site_config.PRODUCT_PAGE_FILENAME_PREFIX, product_page_id_for_filename)
        else:
            print(f"{site_config.SITE_NAME} (LLM): Failed to fetch product page HTML: {product_page_url}, nothing to save.")
            return product_data

        print(f"{site_config.SITE_NAME} (LLM): Asking Gemini LLM to extract product details from page: {product_page_url}")
        llm_extracted_details = extract_product_details_with_llm(
            product_page_html,
            site_config.PROMPT_PRODUCT_DETAIL_EXTRACTION,
            site_config.SITE_NAME,
            product_page_url,
            product_page_id_for_filename
        )

        if llm_extracted_details:
            product_data['name'] = llm_extracted_details.get('name')
            price_val = llm_extracted_details.get('price')
            if price_val is not None:
                try: product_data['price'] = float(price_val)
                except (ValueError, TypeError):
                    print(f"LLM Scraper ({site_config.SITE_NAME}): Warning - LLM returned non-numeric price: '{price_val}' (type: {type(price_val)})")
                    product_data['price'] = None
            else: product_data['price'] = None

            rating_val = llm_extracted_details.get('average_rating')
            if rating_val is not None:
                try: product_data['average_rating'] = float(rating_val)
                except (ValueError, TypeError):
                    print(f"LLM Scraper ({site_config.SITE_NAME}): Warning - LLM returned non-numeric rating: '{rating_val}' (type: {type(rating_val)})")
                    product_data['average_rating'] = None
            else: product_data['average_rating'] = None

            product_data['image_url'] = llm_extracted_details.get('image_url')

            if not product_data['name']:
                print(f"LLM Scraper ({site_config.SITE_NAME}): Gemini LLM returned incomplete essential data. Name: {product_data['name']}")
            else:
                print(f"LLM Scraper ({site_config.SITE_NAME}): Successfully extracted product details using Gemini LLM.")
        else:
            print(f"LLM Scraper ({site_config.SITE_NAME}): Failed to extract product details using Gemini LLM or LLM returned no data.")

    return product_data


# ... (all your existing code in llm_scraper.py) ...

# --- NEW Orchestration Function for All LLM Site Scrapes ---
def run_all_llm_scrapers(search_term: str) -> list[dict[str, any]]:
    """
    Runs the LLM site scrape for all configured sites for the given search term.

    Args:
        search_term: The product or item to search for.

    Returns:
        A list of dictionaries, where each dictionary contains scraped product data
        from a site, transformed for the frontend.
    """
    all_results: list[dict[str, any]] = []
    print(f"\n--- Orchestrating ALL LLM SCRAPERS for product: '{search_term}' ---")

    if not SITE_CONFIGS:
        print("WARNING: llm_scraper.py - No site configurations are defined in SITE_CONFIGS.")
        return []

    # Check if Gemini model can be initialized once at the beginning
    gemini_model = get_gemini_model()
    if not gemini_model:
        print("CRITICAL: llm_scraper.py - Google Gemini model could not be initialized. Aborting all LLM scrapes.")
        # Return an error entry for each configured site to indicate failure
        for site_name_display, site_config_module in SITE_CONFIGS.items():
            all_results.append({
                "title": f"LLM Scraper for {site_name_display} unavailable (Model Init Error)",
                "price": None, "url": None,
                "source": f"{site_name_display} (LLM - Model Error)",
                "description": "Google Gemini model could not be initialized.",
                "image_url": None,
                "error": "Google Gemini model initialization failed.",
            })
        return all_results

    for site_name_display, site_config_module in SITE_CONFIGS.items():
        print(f"  -> Attempting LLM scrape for '{search_term}' on {site_name_display}...")
        try:
            # Call the generic llm_site_scrape function for the current site
            # It's expected to return a dictionary like:
            # {'source': 'Site (LLM)', 'url': ..., 'name': ..., 'price': ..., ... 'error': ...}
            raw_data: dict[str, any] = llm_site_scrape(search_term, site_config_module)

            if not raw_data or not isinstance(raw_data, dict):
                print(f"  INFO: {site_name_display} LLM scraper returned no data or invalid data for '{search_term}'.")
                # Optionally create an error entry
                # all_results.append({
                #     "title": f"No data from {site_name_display} (LLM) for '{search_term}'", "price": None, "url": None,
                #     "source": f"{site_name_display} (LLM - No Data)", "description": None, "image_url": None,
                #     "error": "LLM Scraper returned no data"
                # })
                continue

            # --- Transform raw_data to match frontend's ScrapedItem structure ---
            # 'title' from 'name', format 'price', ensure 'source' is clear.
            product_title = raw_data.get("name", "N/A") # LLM scraper already uses 'name'

            price_value = raw_data.get("price") # Should be float or None from llm_site_scrape
            formatted_price: str | None = None
            if isinstance(price_value, (int, float)):
                formatted_price = f"${price_value:.2f}"
            elif isinstance(price_value, str) and price_value.replace('.', '', 1).isdigit(): # If it's a numeric string
                 try:
                     formatted_price = f"${float(price_value):.2f}"
                 except ValueError:
                     formatted_price = price_value # Keep as is if not convertible
            elif isinstance(price_value, str): # If it's already a formatted string or "N/A"
                formatted_price = price_value

            # Get average_rating (llm_site_scrape should return it as float or None)
            rating_value = raw_data.get("average_rating")
            formatted_rating: str | None = None
            if isinstance(rating_value, (int, float)):
                formatted_rating = f"{rating_value:.1f}" # e.g., "4.5"
            elif isinstance(rating_value, str): # If LLM returned it as string
                formatted_rating = rating_value


            error_message = raw_data.get("error")

            transformed_data = {
                "title": product_title,
                "price": formatted_price,
                "url": raw_data.get("url"),
                "source": raw_data.get("source", f"{site_name_display} (LLM)"),
                # "description": raw_data.get("description"), # REMOVED
                "image_url": raw_data.get("image_url"),   
                "average_rating": formatted_rating,         # ADDED
                "error": error_message,
            }

            # Add if essential data is present or an error is explicitly reported
            if (transformed_data["title"] != "N/A" and transformed_data["url"]) or transformed_data["error"]:
                all_results.append(transformed_data)
                if transformed_data["error"]:
                    print(f"  INFO: {site_name_display} LLM scraper for '{search_term}' reported an error: {transformed_data['error']}")
                else:
                    print(f"  SUCCESS: LLM data collected from {site_name_display} for '{search_term}'.")
            else:
                print(f"  INFO: Partial LLM data from {site_name_display} for '{search_term}' (missing title/URL and no explicit error). Skipping.")

        except Exception as e_orchestrate:
            print(f"  CRITICAL ERROR: Exception during {site_name_display} LLM scrape orchestration for '{search_term}': {e_orchestrate}")
            import traceback # Keep import local to where it's used or move to top of file
            traceback.print_exc()
            all_results.append({
                "title": f"Error scraping {site_name_display} (LLM)",
                "price": None, "url": None,
                "source": f"{site_name_display} (LLM - Orchestration Exception)",
                "description": f"A critical error occurred: {str(e_orchestrate)}",
                "image_url": None,
                "error": str(e_orchestrate),
            })

    if not all_results:
        print(f"--- LLM scraping run completed for '{search_term}'. NO successful results. ---")
    else:
        print(f"--- LLM scraping run completed for '{search_term}'. Collected {len(all_results)} item(s). ---")
    return all_results


if __name__ == '__main__':
    print("--- LLM Scraper Direct Test ---")

    if not os.getenv("GOOGLE_API_KEY"):
        print("CRITICAL: GOOGLE_API_KEY not found in environment variables or .env file.")
        # Consider adding:
        # print("Please ensure .env file is in the project root (e.g., AS3/) and contains your GOOGLE_API_KEY.")
    else:
        print(f"Target LLM Model (from .env or default): {LLM_MODEL_TO_USE}")
        model_instance = get_gemini_model()
        if not model_instance:
             print(f"Google Gemini model ({LLM_MODEL_TO_USE}) FAILED to initialize. Cannot proceed with scrape.")
        else:
            # --- TEST WITH AMAZON CONFIG ---
            try:
                # Adjust the import path to be absolute from the AS3_EX1 package level
                from AS3_EX1.backend.site_configs import amazon_config # <--- MODIFIED IMPORT
                
                test_search_term = "Lenovo Tab P12"
                print(f"\n--- Scraping Amazon for '{test_search_term}' ---")
                scraped_data = llm_site_scrape(test_search_term, amazon_config)

                print("\n--- SCRAPED DATA (LLM - Amazon) ---")
                if scraped_data and (scraped_data.get('name') or scraped_data.get('price') is not None):
                    for key, value in scraped_data.items():
                        print(f"  {key}: {value}")
                else:
                    print("  No data successfully scraped or data was empty/incomplete for Amazon.")
                    if scraped_data:
                        for key, value in scraped_data.items():
                            print(f"  {key}: {value}")

            except ImportError as e:
                print(f"ERROR: Could not import amazon_config using 'from AS3_EX1.site_configs import amazon_config': {e}")
                print("Ensure AS3_EX1/site_configs/amazon_config.py exists and that AS3_EX1 and AS3_EX1/site_configs have __init__.py files.")
                print("Also ensure you are running this script from a directory where 'AS3_EX1' is discoverable (e.g., from the 'AS3' directory as 'python -m AS3_EX1.llm_website_scrapers.llm_scraper').")

            except Exception as e:
                print(f"An error occurred during the Amazon test scrape: {e}")
                import traceback
                traceback.print_exc()

        print("\n--- Reminder ---")
        print("Check the 'debug_html_pages' directory for saved HTML files.")