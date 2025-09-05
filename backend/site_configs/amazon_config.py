# AS3_EX1/llm_website_scrapers/site_configs/amazon_config.py

# --- SITE IDENTIFICATION ---
SITE_NAME = "Amazon"

# --- URLS ---
BASE_URL = "https://www.amazon.com"
# The {search_term_encoded} placeholder will be filled by the scraper
# using the more robust search path.
SEARCH_URL_TEMPLATE = "/s?k={search_term_encoded}&field-keywords={search_term_encoded}"

# --- HEADERS ---
# If you have a common HEADERS_GENERAL dictionary (e.g., in common_utils.py),
# you would import it and use `**HEADERS_GENERAL`.
# For this example, a fallback is defined.
_HEADERS_GENERAL_FALLBACK = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Cookie': 'session-id=134-0981115-9271727; ubid-main=133-9716031-9925025; i18n-prefs=USD; sp-cdn="L5Z9:IL"; at-main=Atza|IwEBIGPvbbBlQQH6rGTKwCsUqjBjqFgOtA-7Echz2JrmbfyNO-U49T5iqvnM1xI5mbNDV-g-rp_crKT5cvnLsgq7x-MZw99bVC6vI3r4pyrUJWeig3uZsAq5GozZTFfSlsYvjMWwaSnHw4G_oHWH6bs5fKiRuxzpBi3wpKphzVK9dvCnS6HiQn8wk8vOzsemxv6drcPOWRT3RL8SoXMdaIaMfKnS; session-id-time=2082787201l; AMCV_7742037254C95E840A4C98A6%40AdobeOrg=1585540135%7CMCIDTS%7C20205%7CMCMID%7C52026908747667023760829862085878041195%7CMCAAMLH-1746270603%7C6%7CMCAAMB-1746270603%7CRKhpRz8krg2tLO6pguXWp5olkAcUniQYPHaMWWgdJ3xzPWQmdj0y%7CMCOPTOUT-1745673003s%7CNONE%7CMCAID%7CNONE%7CvVersion%7C4.4.0; aws-ubid-main=734-5888223-2072751; aws-userInfo=%7B%22arn%22%3A%22arn%3Aaws%3Aiam%3A%3A342463738044%3Aroot%22%2C%22alias%22%3A%22%22%2C%22username%22%3A%22nimi%2520boazi%22%2C%22keybase%22%3A%229KIUmc4n4EOsqe2L%2BVoQj3ukRi%2BFtl1mZeAHQq%2BaKJU%5Cu003d%22%2C%22issuer%22%3A%22https%3A%2F%2Fportal.aws.amazon.com%2Fbilling%2Fsignup%3Ftype%5Cu003dregister%22%2C%22signinType%22%3A%22PUBLIC%22%7D; aws-userInfo-signed=eyJ0eXAiOiJKV1MiLCJrZXlSZWdpb24iOiJ1cy1lYXN0LTEiLCJhbGciOiJFUzM4NCIsImtpZCI6ImU4M2RhYjg3LWIwOTItNGU3Yy04ODI3LWI3NDM4NzU4NDg3ZiJ9.eyJzdWIiOiIiLCJzaWduaW5UeXBlIjoiUFVCTElDIiwiaXNzIjoiaHR0cHM6XC9cL3BvcnRhbC5hd3MuYW1hem9uLmNvbVwvYmlsbGluZ1wvc2lnbnVwP3R5cGU9cmVnaXN0ZXIiLCJrZXliYXNlIjoiOUtJVW1jNG40RU9zcWUyTCtWb1FqM3VrUmkrRnRsMW1aZUFIUXErYUtKVT0iLCJhcm4iOiJhcm46YXdzOmlhbTo6MzQyNDYzNzM4MDQ0OnJvb3QiLCJ1c2VybmFtZSI6Im5pbWklMjBib2F6aSJ9.u4R1uRwtJcOHFBUs4GlReQiveWG5lnRTz6hcqsp6Ojndmu8aXThrBxK4ZtmHAz5g9scOdUHg6HHMGhsphWJ8rZuD7VfYGekQQcp21CO15KFxqs3QSRFZyODQShVoAV6J; regStatus=registered; session-token=Xsx0CbSbJKT197Hc4Ui8ZfTE4lMGQtbjZNqjehxMOAfLAC++BiQpRZkHlG2oS73jdw9gc7w4bsWAu7mvMJUKMA1L+HDBYP8VmdsZtZOUSsNWqQv/+mLr2mTKImnbWNqtPEZFTGNk2jpw7uJorjLjAHzcp7cGNZffJ7IiAnBK/1GmbRiu31BoVkdVgMKJTCTAPWNWiVknG8mFCPnYlTfISObubLaP2PimxB0pbZXrOP+rsvowdVdyk1B6xA1JgIwRd7qx5tfXKVf1GykobNol/PbSxmFAex7jscOLUI8WCdhWGnh2/ipeoKm8vMFbj+ASp9NqKmW8hnmEam6e/u9QKbABT86u0Z8g; csm-hit=tb:s-J7H1VA73P856J0KHZMNG|1747493262638&t:1747493263334&adb:adblk_no; rxc=ALbro6mnrdxgbv8+eLAsession-id=134-0981115-9271727; ubid-main=133-9716031-9925025; i18n-prefs=USD; sp-cdn="L5Z9:IL"; at-main=Atza|IwEBIGPvbbBlQQH6rGTKwCsUqjBjqFgOtA-7Echz2JrmbfyNO-U49T5iqvnM1xI5mbNDV-g-rp_crKT5cvnLsgq7x-MZw99bVC6vI3r4pyrUJWeig3uZsAq5GozZTFfSlsYvjMWwaSnHw4G_oHWH6bs5fKiRuxzpBi3wpKphzVK9dvCnS6HiQn8wk8vOzsemxv6drcPOWRT3RL8SoXMdaIaMfKnS; session-id-time=2082787201l; AMCV_7742037254C95E840A4C98A6%40AdobeOrg=1585540135%7CMCIDTS%7C20205%7CMCMID%7C52026908747667023760829862085878041195%7CMCAAMLH-1746270603%7C6%7CMCAAMB-1746270603%7CRKhpRz8krg2tLO6pguXWp5olkAcUniQYPHaMWWgdJ3xzPWQmdj0y%7CMCOPTOUT-1745673003s%7CNONE%7CMCAID%7CNONE%7CvVersion%7C4.4.0; aws-ubid-main=734-5888223-2072751; aws-userInfo=%7B%22arn%22%3A%22arn%3Aaws%3Aiam%3A%3A342463738044%3Aroot%22%2C%22alias%22%3A%22%22%2C%22username%22%3A%22nimi%2520boazi%22%2C%22keybase%22%3A%229KIUmc4n4EOsqe2L%2BVoQj3ukRi%2BFtl1mZeAHQq%2BaKJU%5Cu003d%22%2C%22issuer%22%3A%22https%3A%2F%2Fportal.aws.amazon.com%2Fbilling%2Fsignup%3Ftype%5Cu003dregister%22%2C%22signinType%22%3A%22PUBLIC%22%7D; aws-userInfo-signed=eyJ0eXAiOiJKV1MiLCJrZXlSZWdpb24iOiJ1cy1lYXN0LTEiLCJhbGciOiJFUzM4NCIsImtpZCI6ImU4M2RhYjg3LWIwOTItNGU3Yy04ODI3LWI3NDM4NzU4NDg3ZiJ9.eyJzdWIiOiIiLCJzaWduaW5UeXBlIjoiUFVCTElDIiwiaXNzIjoiaHR0cHM6XC9cL3BvcnRhbC5hd3MuYW1hem9uLmNvbVwvYmlsbGluZ1wvc2lnbnVwP3R5cGU9cmVnaXN0ZXIiLCJrZXliYXNlIjoiOUtJVW1jNG40RU9zcWUyTCtWb1FqM3VrUmkrRnRsMW1aZUFIUXErYUtKVT0iLCJhcm4iOiJhcm46YXdzOmlhbTo6MzQyNDYzNzM4MDQ0OnJvb3QiLCJ1c2VybmFtZSI6Im5pbWklMjBib2F6aSJ9.u4R1uRwtJcOHFBUs4GlReQiveWG5lnRTz6hcqsp6Ojndmu8aXThrBxK4ZtmHAz5g9scOdUHg6HHMGhsphWJ8rZuD7VfYGekQQcp21CO15KFxqs3QSRFZyODQShVoAV6J; regStatus=registered; session-token=Xsx0CbSbJKT197Hc4Ui8ZfTE4lMGQtbjZNqjehxMOAfLAC++BiQpRZkHlG2oS73jdw9gc7w4bsWAu7mvMJUKMA1L+HDBYP8VmdsZtZOUSsNWqQv/+mLr2mTKImnbWNqtPEZFTGNk2jpw7uJorjLjAHzcp7cGNZffJ7IiAnBK/1GmbRiu31BoVkdVgMKJTCTAPWNWiVknG8mFCPnYlTfISObubLaP2PimxB0pbZXrOP+rsvowdVdyk1B6xA1JgIwRd7qx5tfXKVf1GykobNol/PbSxmFAex7jscOLUI8WCdhWGnh2/ipeoKm8vMFbj+ASp9NqKmW8hnmEam6e/u9QKbABT86u0Z8g; csm-hit=tb:s-J7H1VA73P856J0KHZMNG|1747493262638&t:1747493263334&adb:adblk_no; rxc=ALbro6mnrdxgbv8+eLA',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Referer': 'https://www.amazon.com/',
    'Cache-Control': 'max-age=0',
    'Upgrade-Insecure-Requests': '1',
    'DNT': '1', # Do Not Track

    # Client Hints - IMPORTANT: Update 'sec-ch-ua' and 'sec-ch-ua-platform'
    # to match the User-Agent string you are using for best results.
    # Obtain these from your browser's developer tools (Network tab) when visiting Amazon.
    'sec-ch-ua': '"Google Chrome";v="136", "Not:A-Brand";v="99", "Chromium";v="136"',
    'sec-ch-ua-mobile': '?0', # ?0 for desktop
    'sec-ch-ua-platform': '"macOS"', # e.g., "Windows", "Linux", "Android"

    # Fetch Metadata Headers
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
}

PROMPT_SEARCH_RESULT_LINK_EXTRACTION = """
    You are an expert web page analyzer. From the following HTML content of an Amazon search results page,
    your task is to identify the URL (the 'href' attribute value) of the **first main organic (non-sponsored) product listing**.

    Follow these rules strictly:
    1.  Analyze the provided HTML. Look for `<a>` tags that link to product detail pages.
    2.  Prioritize the very first product that appears to be a standard, organic search result. Ensure it is visible and clearly a product.
    3.  Sponsored products often have text like "Sponsored", "Ad", "Anzeige", or specific HTML attributes/classes (e.g., `s-sponsored-result-item`, `AdHolder`, `sponsored-brand-discover`). You MUST AVOID these sponsored links. Check parent elements for sponsorship indicators.
    4.  The product link usually contains "/dp/" followed by an ASIN (e.g., B08EXAMPLE) or a descriptive path that includes "/dp/". The link should be within an element that represents a distinct search result item.
    5.  Extract only the relative URL string (e.g., "/Some-Product-Name/dp/B08EXAMPLE/ref=..."). Ensure it starts with a '/'.
    6.  Do NOT return an absolute URL. Do NOT include the base domain (e.g., "{search_url_base}").
    7.  If you find a clear, non-sponsored product link matching these criteria, return ONLY its relative URL string.
    8.  If you cannot confidently identify a suitable non-sponsored product link based on these rules (e.g., only sponsored results are visible, or the HTML structure is unrecognizable), return the exact string "NOT_FOUND". Do not provide explanations or any other text.

    HTML Content (potentially truncated):
    ```html
    {truncated_html}
    ```
    Return ONLY the relative URL string or "NOT_FOUND".
    """

PROMPT_PRODUCT_DETAIL_EXTRACTION = """
    You are an expert data extraction tool. Your task is to extract specific product information
    from the following HTML content of an Amazon product page.
    The product page URL is: {product_url}

    Please provide the information in a valid JSON object with the following keys strictly:
    - "name": The full product title/name. (Type: string). Find this typically in an `<h1>` tag or a tag with `id="productTitle"`.
    - "price": The main display price of the product. Extract it as a floating-point number (e.g., 29.99 or 1250.00).
               Look for price elements often styled with class names like 'a-price-whole', 'a-price-fraction', 'a-offscreen', or within spans with IDs like 'priceblock_ourprice', 'priceblock_dealprice'.
               If there are multiple prices (e.g., list price, sale price), pick the most prominent current selling price.
               Remove currency symbols ($, €, £, etc.) and thousands separators (commas).
               If a price range is given (e.g., "$25.00 - $30.00"), try to extract the primary or lowest price as a single number.
               If no price is found, use JSON `null`. (Type: number or null)
    - "average_rating":
               • Look for text content that matches  REGEX  \b(\d\.\d|\d) out of 5 stars\b
               inside elements such as:
               - <span class="a-icon-alt">…</span>
               - <span aria-label="…"></span>
               • Do **not** use class names like "a-star-4-5"; those are only stylistic.
               Extract the number that appears in the inner text (the visible text
               presented to the user).
               • Return the numeric value as a float; if absent, return JSON null.
    - "image_url": The URL of the main product image (direct link to a .jpg, .png, or .webp file).
                   Prioritize high-resolution images. Look for `<img>` tags, often within a container with ID 'imgTagWrapperId' or 'main-image-container', or with attributes like 'data-old-hires', 'data-src', 'src', or in a script tag containing JSON image data. The URL should be absolute (starts with http/https).
                   If no image URL is found, use JSON `null`. (Type: string or null)

    Here is the HTML content (potentially truncated):
    ```html
    {truncated_html}
    ```

    Return ONLY the JSON object. Do not include any other text, greetings, markdown backticks for the JSON block, or explanations.
    Ensure the JSON is well-formed. Example:
    {{
        "name": "Example Product Title",
        "price": 49.99,
        "average_rating": 4.2,
        "image_url": "https://m.media-amazon.com/images/I/abcdefg._AC_SL1500_.jpg"
    }}
    If a value is not found, use JSON `null` for that key, not the string "null".
    """

SEARCH_RESULTS_FILENAME_PREFIX = "debug_llm_INPUT_amazon_search_results"
PRODUCT_PAGE_FILENAME_PREFIX = "debug_llm_INPUT_amazon_product_page"