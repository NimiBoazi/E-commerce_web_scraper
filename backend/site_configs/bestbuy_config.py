SITE_NAME = "Bestbuy"

# --- URLS ---
BASE_URL = "https://www.bestbuy.com/"
# The {search_term_encoded} placeholder will be filled by the scraper
# using the more robust search path.
SEARCH_URL_TEMPLATE = "/site/searchpage.jsp?st={search_term_encoded}&id=pcat17071"

# --- HEADERS ---

HEADERS = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-encoding': 'gzip, deflate, br, zstd', # Added zstd
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'max-age=0',
    'priority': 'u=0, i', # Copied as seen
    'referer': 'https://www.bestbuy.com/?intl=nosplash', # Important!
    'sec-ch-ua': '"Chromium";v="136", "Google Chrome";v="136", "Not.A/Brand";v="99"', # Use YOUR browser's value
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"', # Use YOUR OS, e.g., '"Windows"'
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin', # Because of the referer
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36' # Use YOUR browser's value
}

# In AS3_EX1/site_configs/bestbuy_config.py

PROMPT_SEARCH_RESULT_LINK_EXTRACTION = """
    You are an expert web page analyzer. From the following HTML content of a {site_name} search results page,
    your task is to identify the URL (the 'href' attribute value) of the **first main organic (non-sponsored) product listing**.

    The base URL for this site is: {search_url_base}

    Follow these rules strictly:
    1.  Analyze the provided HTML. Your primary target is an `<a>` tag with the class `product-list-item-link`.
    2.  This link is often found within a list item element, typically an `<li>` tag with the class `sku-item`.
        Prioritize links found within such `sku-item` containers.
    3.  Prioritize the very first product link that matches these criteria and appears to be a standard,
        organic search result. Ensure it is visible and clearly a product.
    4.  Sponsored products or ads on {site_name} might have distinct labeling (e.g., "Sponsored", "Ad")
        or be in specially marked sections or have specific CSS classes related to ads (e.g., `ad-item`, `sponsored-listing`).
        You MUST AVOID these sponsored links. Scrutinize the item's container and nearby text for any sponsorship indicators.
    5.  The extracted URL should be a relative path starting with a '/' (e.g., "/site/some-product-name/12345.p?skuId=67890").
        Do NOT return an absolute URL. Do NOT include the base domain (e.g., "{search_url_base}").
    6.  If you find a clear, non-sponsored product link matching these criteria, return ONLY its relative URL string.
    7.  If you cannot confidently identify a suitable non-sponsored product link (e.g., only sponsored results
        are visible, the expected classes are missing, or the HTML structure is unrecognizable),
        return the exact string "NOT_FOUND". Do not provide explanations or any other text.

    HTML Content (potentially truncated):
    ```html
    {truncated_html}
    Return ONLY the relative URL string or "NOT_FOUND".
    """

PROMPT_PRODUCT_DETAIL_EXTRACTION = """
    You are an expert data extraction tool. Your task is to extract specific product information
    from the following HTML content of a {site_name} product page.
    The product page URL is: {product_url}

    Please provide the information in a valid JSON object with the following keys strictly:
    - "name": The full product title/name. (Type: string).
            On {site_name}, look for this in an `<h1>` tag.
            Prioritize `<h1>` with class `heading-4 leading-6 font-500`.
            As a fallback, check for `<h1>` with class `product-title`.
            If not found, look for a `<div>` with class `sku-title` and find the `<h1>` within it.
            If still not found, use JSON `null`.
    - "price": The main display price of the product. Extract it as a floating-point number (e.g., 199.99).
            On {site_name}:
            1. First, look for a `<div>` that has both `priceView-hero-price` AND `priceView-customer-price` in its class attribute.
                Inside this div, find a `<span>` tag with an `aria-hidden="true"` attribute; its text content is the price.
            2. If not found, look for a `<div>` with class `price-wrapper`. Inside this, find a `<span>` tag
                with an `aria-hidden="true"` attribute; its text content is the price.
            3. As a last resort, find all `<span>` tags with `aria-hidden="true"`. Iterate through them. If a span's
                text contains a '$' symbol AND at least one digit, consider its text the price.
            Remove currency symbols (e.g., "$") and thousands separators (e.g., ",") before converting to a number.
            If no price is found using these methods, use JSON `null`. (Type: number or null)
    - "average_rating": The average customer rating for the product. (Type: number or null).
            On {site_name}, look for a `<span>` tag.
            Prioritize `<span>` with class `ugc-c-review-average font-weight-medium order-1` AND an `aria-hidden="true"` attribute.
            As a fallback, look for a `<span>` with just the class `ugc-c-review-average`.
            Extract the numeric rating value from its text content (e.g., "4.5" from "4.5 out of 5 stars").
            If no rating is found, use JSON `null`.
    - "image_url": The URL of the main product image (direct link to a .jpg, .png, or .webp file). (Type: string or null).
                On {site_name}:
                1. First, look for an `<img>` tag with the class `primary-image`. Use its `src` attribute.
                2. If not found, look for a `<div>` with class `shop-media-gallery`. Inside this div,
                    find the first `<img>` tag that has a `src` attribute.
                The URL should be made absolute if it's relative (i.e., ensure it starts with http/https).
                If no image URL is found, use JSON `null`.

    Here is the HTML content (potentially truncated):
    ```html
    {truncated_html}
    Return ONLY the JSON object. Do not include any other text, greetings, markdown backticks for the JSON block, or explanations.
    Ensure the JSON is well-formed. Example for a {site_name} product:
    {{
    "name": "Example Product Title from Best Buy",
    "price": 249.99,
    "average_rating": 4.7,
    "image_url": "https://pisces.bbystatic.com/image2/BestBuy_US/images/products/1234/56789_sd.jpg"
    }}
    If a value is not found for any key, use JSON null for that key, not the string "null".
    """

SEARCH_RESULTS_FILENAME_PREFIX = "debug_llm_INPUT_bestbuy_search_results"
PRODUCT_PAGE_FILENAME_PREFIX = "debug_llm_INPUT_bestbuy_product_page"