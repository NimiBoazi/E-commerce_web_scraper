#common_utils.py
import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import quote_plus, urljoin
from pathlib import Path

def save_error_page(url: str, resp_or_exc, folder=".", prefix="ERROR_PAGE_DEBUG_"):
    """
    Write the HTML (or best-effort text) of a failed request to disk
    so you can open it later in a browser.
    """
    body = getattr(resp_or_exc, "text", None) or "<!-- No response text. -->"
    status = getattr(resp_or_exc, "status_code", "n/a")
    hdrs = getattr(resp_or_exc, "headers", {})

    safe_url = quote_plus(re.sub(r"[\\/*?:\"<>|]", "_", url))[-100:]
    fname = Path(folder) / f"{prefix}{safe_url}.html"

    fname.write_text(
        f"<!-- URL: {url} -->\n"
        f"<!-- Status: {status} -->\n"
        f"<!-- Headers: {hdrs} -->\n\n"
        f"{body}",
        encoding="utf-8",
        errors="replace",
    )
    print(f"DEBUG – saved HTML for {url} → {fname}")

def get_soup(url, headers=None, session=None, specific_timeout=30):
    """
    Fetches and parses a URL. Uses the provided session if available,
    otherwise makes a single request.
    Attempts to save error page HTML on request failures if a response body is available.
    """
    effective_headers = headers
    response_object = None

    try:
        if session:
            response_object = session.get(url, headers=effective_headers, timeout=specific_timeout)
        else:
            response_object = requests.get(url, headers=effective_headers, timeout=specific_timeout)
        
        response_object.raise_for_status()
        
        soup = BeautifulSoup(response_object.content, 'lxml')
        return soup
    
    except requests.exceptions.RequestException as e:
        print(f"Error fetching {url}: {e}")
        resp = getattr(e, "response", None) or response_object
        if resp is not None:
            try:
                save_error_page(url, resp) # save_error_page is now in this module
            except Exception as logger_exc:
                print(f"DEBUG – couldn’t save error page for {url}: {logger_exc}")
        return None

def clean_price(price_text):
    """Cleans price text to extract a float value."""
    if not price_text:
        return None
    cleaned = re.sub(r'[^\d.]', '', price_text)
    try:
        return float(cleaned)
    except ValueError:
        return None

def make_absolute_url(base_url, relative_url):
    """Converts a relative URL to an absolute URL."""
    if not relative_url:
        return None
    if relative_url.startswith(('http://', 'https://')):
        return relative_url
    return urljoin(base_url, relative_url)