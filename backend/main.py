# AS3_EX1/backend/main.py

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
import traceback
# import os # If you need it for other scrapers' API keys
# import asyncio # If you need it for simulating delays in other dummy scrapers

# --- Pydantic Models (Your API Contract) ---
# (ScrapingMethod, ScrapeRequest, ScrapedItem - these should remain the same as before)
class ScrapingMethod(str, Enum):
    BASIC = "basic"
    LLM = "llm"
    FIRECRAWL = "firecrawl"

class ScrapeRequest(BaseModel):
    product_name: str = Field(..., min_length=1, description="The name of the product to scrape.")
    method: ScrapingMethod = Field(..., description="The scraping method to use.")

class ScrapedItem(BaseModel):
    title: str
    price: Optional[str] = None
    url: Optional[str] = None
    source: str
    # description: Optional[str] = None # REMOVED for frontend table
    image_url: Optional[str] = None
    average_rating: Optional[str] = None # ADDED
    error: Optional[str] = None

# --- Import your new basic scraper orchestrator ---
BASIC_SCRAPERS_MODULE_AVAILABLE = False
_basic_import_error_message = "Unknown basic scraper import error." # Variable for the error message

try:
    # CORRECTED PATH:
    from AS3_EX1.backend.basic_website_scrapers.main_basic_scrape import run_all_basic_scrapers
    BASIC_SCRAPERS_MODULE_AVAILABLE = True
    print("INFO: backend/main.py - Successfully imported run_all_basic_scrapers.")
except ImportError as e_basic_import: # Capture the exception here
    _basic_import_error_message = str(e_basic_import) # Store the message
    print(f"ERROR: backend/main.py - Could not import 'run_all_basic_scrapers' from 'AS3_EX1.backend.scrapers.main_basic_scraper': {_basic_import_error_message}")
    print("Basic scraping method will return an error state. Check PYTHONPATH and file paths.")

    # Define a fallback if the import fails, so the app can still run
    # This fallback definition now correctly uses the captured _basic_import_error_message
    def run_all_basic_scrapers(product_name: str) -> List[Dict[str, Any]]: # Fallback
        return [{
            "title": "Basic Scraper Module Unavailable", "price": None, "url": None,
            "source": "System Error (Basic)",
            # "description": f"Import error for basic scrapers: {_basic_import_error_message}", # Not in ScrapedItem anymore
            "image_url": None,
            "average_rating": None, # Ensure all fields from ScrapedItem are here, even if None
            "error": f"Import error for basic scrapers: {_basic_import_error_message}"
        }]
    
# --- Import your new LLM scraper orchestrator ---
LLM_SCRAPERS_MODULE_AVAILABLE = False
_llm_import_error_message = "Unknown LLM import error."
try:
    from AS3_EX1.backend.llm_website_scrapers.llm_scraper import run_all_llm_scrapers
    LLM_SCRAPERS_MODULE_AVAILABLE = True
    print("INFO: backend/main.py - Successfully imported run_all_llm_scrapers.")
except ImportError as e_llm_import:
    _llm_import_error_message = str(e_llm_import)
    print(f"ERROR: backend/main.py - Could not import 'run_all_llm_scrapers': {_llm_import_error_message}")
    print("LLM scraping method will return an error state.")
    # Fallback
    def run_all_llm_scrapers(product_name: str) -> List[Dict[str, Any]]: # type: ignore
        return [{
            "title": "LLM Scraper Module Unavailable", "price": None, "url": None,
            "source": "System Error (LLM)",
            # "description": f"Import error for LLM scrapers: {_llm_import_error_message}",
            "image_url": None,
            "average_rating": None,
            "error": f"Import error for LLM scrapers: {_llm_import_error_message}"
        }]

# --- Import your Firecrawl scraper orchestrator ---
FIRECRAWL_SCRAPER_AVAILABLE = False
_firecrawl_import_error_message = "Unknown Firecrawl import error."
try:
    from AS3_EX1.backend.firecrawl_scrapers.firecrawl_scraper import firecrawl_scrape
    FIRECRAWL_SCRAPER_AVAILABLE = True
    print("INFO: backend/main.py - Successfully imported firecrawl_scrape.")
except ImportError as e_fc_import:
    _firecrawl_import_error_message = str(e_fc_import)
    print(f"ERROR: backend/main.py - Could not import 'firecrawl_scrape': {_firecrawl_import_error_message}")
    print("Firecrawl scraping method will return an error state.")
    # Fallback
    def firecrawl_scrape(product_name: str) -> Dict[str, Any]: # type: ignore
        # Fallback for firecrawl_scrape returns a dict, which perform_firecrawl_scraping then processes
        return {"SystemError": {
            "title": "Firecrawl Scraper Module Unavailable", "price": None, "url": None,
            "source": "System Error (Firecrawl)",
            # "description": f"Import error for Firecrawl scraper: {_firecrawl_import_error_message}",
            "image_url": None,
            "average_rating": None,
            "error": f"Import error for Firecrawl scraper: {_firecrawl_import_error_message}"
        }}
# --- Placeholder/Actual Scraping Logic ---

async def perform_basic_scraping(product_name: str) -> List[Dict[str, Any]]:
    print(f"--- Delegating to 'run_all_basic_scrapers' for product: {product_name} ---")
    if not BASIC_SCRAPERS_MODULE_AVAILABLE:
        # The fallback defined above for run_all_basic_scrapers will be used.
        print("WARNING: perform_basic_scraping - Basic scrapers module was not available at import.")
    
    # The run_all_basic_scrapers function is synchronous.
    # If your individual scrapers become very I/O heavy and slow,
    # you might consider running them in a thread pool for non-blocking FastAPI:
    # from fastapi.concurrency import run_in_threadpool
    # results = await run_in_threadpool(run_all_basic_scrapers, product_name)
    # For now, a direct call is fine if scrapers are reasonably fast or you accept blocking.
    results = run_all_basic_scrapers(product_name)
    print("DEBUG: MAIN OBJECT")
    print(results)
    # The run_all_basic_scrapers should return data already formatted to closely match ScrapedItem.
    # The main endpoint will perform Pydantic validation on this.
    return results

async def perform_llm_scraping(product_name: str) -> List[Dict[str, Any]]:
    print(f"--- Delegating to 'run_all_llm_scrapers' for product: {product_name} ---")
    if not LLM_SCRAPERS_MODULE_AVAILABLE:
        print("WARNING: perform_llm_scraping - LLM scrapers module was not available at import.")
    
    # run_all_llm_scrapers is synchronous and involves network I/O (HTML fetching + LLM calls).
    # Consider running in a threadpool if these operations are significantly blocking.
    # from fastapi.concurrency import run_in_threadpool
    # results = await run_in_threadpool(run_all_llm_scrapers, product_name)
    results = run_all_llm_scrapers(product_name)
    return results

async def perform_firecrawl_scraping(product_name: str) -> List[Dict[str, Any]]:
    print(f"--- Delegating to 'firecrawl_scrape' for product: {product_name} ---")
    if not FIRECRAWL_SCRAPER_AVAILABLE:
        print("WARNING: perform_firecrawl_scraping - Firecrawl scraper module was not available at import.")
    
    # firecrawl_scrape is synchronous and involves multiple network I/O calls.
    # Consider running in a threadpool.
    # from fastapi.concurrency import run_in_threadpool
    # sites_data_dict = await run_in_threadpool(firecrawl_scrape, product_name)
    sites_data_dict: Dict[str, Dict[str, Any]] = firecrawl_scrape(product_name)
    
    results_list: List[Dict[str, Any]] = []
    if not sites_data_dict:
        print(f"INFO: Firecrawl scrape for '{product_name}' returned no data.")
        return []

    for site_name, raw_data in sites_data_dict.items():
        if not raw_data or not isinstance(raw_data, dict):
            print(f"  INFO: Firecrawl data for site '{site_name}' is empty or invalid. Skipping.")
            continue

        # --- Transform raw_data to match frontend's ScrapedItem structure ---
        product_title = raw_data.get("name", "N/A") # firecrawl_scrape should provide 'name'

        price_value = raw_data.get("price") # Should be float or None from firecrawl_scrape
        formatted_price: Optional[str] = None
        if isinstance(price_value, (int, float)):
            formatted_price = f"${price_value:.2f}"
        elif isinstance(price_value, str): # If it's already a string (e.g., "$19.99" or "N/A")
            formatted_price = price_value # Or attempt to clean and convert again if necessary

        error_message = raw_data.get("error") # Pass along any error

        # Source is already well-defined by firecrawl_scrape (e.g., "Amazon (Firecrawl LLM)")
        source = raw_data.get("source", f"{site_name} (Firecrawl - Unknown)")

        transformed_data = {
            "title": product_title,
            "price": formatted_price,
            "url": raw_data.get("url"),
            "source": source,
            "average_rating": raw_data.get("average_rating"),
            "image_url": raw_data.get("image_url"),
            "error": error_message,
        }

        # Add if essential data is present or an error is explicitly reported
        if (transformed_data["title"] != "N/A" and transformed_data["url"]) or transformed_data["error"]:
            results_list.append(transformed_data)
            if transformed_data["error"]:
                 print(f"  INFO: Firecrawl scraper for '{site_name}' ({product_name}) reported an error: {transformed_data['error']}")
            else:
                print(f"  SUCCESS: Firecrawl data collected from {site_name} for '{product_name}'.")
        else:
            print(f"  INFO: Partial Firecrawl data from {site_name} for '{product_name}' (missing title/URL and no explicit error). Skipping.")
            
    return results_list

# --- FastAPI App Instance ---
app = FastAPI(
    title="Product Scraper API",
    description="API to scrape product information using various methods.",
    version="1.0.1" # Incremented version
)

# --- CORS Middleware (Essential for local dev) ---
origins = [
    "http://localhost",
    "http://localhost:3000", # Default Next.js port
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# --- API Endpoints ---
# In your /api/health endpoint, you can add:
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "basic_scrapers_available": BASIC_SCRAPERS_MODULE_AVAILABLE,
        "llm_scrapers_available": LLM_SCRAPERS_MODULE_AVAILABLE,
        "firecrawl_scraper_available": FIRECRAWL_SCRAPER_AVAILABLE
    }

@app.post("/api/scrape", response_model=List[ScrapedItem])
async def scrape_product_endpoint(request: ScrapeRequest = Body(...)):
    product_name = request.product_name
    method = request.method
    results_raw: List[Dict[str, Any]] = []

    print(f"\nReceived API request to scrape '{product_name}' using method '{method.value}'")

    try:
        if method == ScrapingMethod.BASIC:
            results_raw = await perform_basic_scraping(product_name)
        elif method == ScrapingMethod.LLM:
            results_raw = await perform_llm_scraping(product_name)
        elif method == ScrapingMethod.FIRECRAWL:
            results_raw = await perform_firecrawl_scraping(product_name)
        else:
            raise HTTPException(status_code=400, detail="Invalid scraping method selected.")

        # Validate and structure the raw results against the ScrapedItem model.
        # This ensures the response conforms to the defined API contract.
        validated_results: List[ScrapedItem] = []
        for item_data in results_raw:
            try:
                # Ensure all expected keys are present for ScrapedItem, even if None
                item_data_complete = {
                    "title": item_data.get("title", "Title N/A"),
                    "price": item_data.get("price"),
                    "url": item_data.get("url"),
                    "source": item_data.get("source", "Unknown Source"),
                    "average_rating": item_data.get("average_rating"),
                    "image_url": item_data.get("image_url"),
                    "error": item_data.get("error")
                }
                validated_results.append(ScrapedItem(**item_data_complete))
            except Exception as e: # Catch Pydantic validation errors or others
                print(f"WARNING: Data item for {product_name} ({method.value}) failed ScrapedItem validation and will be skipped. Data: {item_data}. Error: {e}")
        return validated_results

    except HTTPException as e:
        raise e # Re-raise HTTPExceptions from scraping logic or here
    except Exception as e:
        print(f"CRITICAL ERROR in /api/scrape endpoint for '{product_name}' ({method.value}): {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"An unexpected internal error occurred: {str(e)}")

# To run (from your project root, where AS3_EX1 directory is):
# uvicorn AS3_EX1.backend.main:app --reload
# Ensure PYTHONPATH is set if AS3_EX1 is not directly runnable or if uvicorn is run from elsewhere.
# Example: PYTHONPATH=$(pwd) uvicorn AS3_EX1.backend.main:app --reload