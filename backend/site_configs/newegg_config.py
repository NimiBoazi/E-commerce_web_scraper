SITE_NAME = "Newegg"

# --- URLS ---
BASE_URL = "https://www.newegg.com"
SEARCH_URL_TEMPLATE = "/p/pl?d={search_term_encoded}"

HEADERS = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-encoding': 'gzip, deflate, br, zstd',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'max-age=0',
    'priority': 'u=0, i',
    'referer': 'https://www.newegg.com/?srsltid=AfmBOoqCj2AOoa-fNNTo_8r9XTWZeXfWByIVxpm5aZQkcPQHD-ymapUL', # Keep this, as it's part of the copied headers
    'sec-ch-ua': '"Chromium";v="136", "Google Chrome";v="136", "Not.A/Brand";v="99"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36'
}

PROMPT_SEARCH_RESULT_LINK_EXTRACTION = """
You are an expert web page analyzer. From the following HTML content of a {site_name} search results page,
your task is to identify the URL (the 'href' attribute value) of the **first main organic (non-sponsored) product listing**.

The base URL for this site is: {search_url_base}

Follow these rules strictly:
1.  Analyze the provided HTML. Your primary target is an `<a>` (anchor) tag with the class `item-title`.
2.  These links are typically found within a container structure:
    a.  First, look for a `<div>` with a class containing `item-cells-wrap`.
        Inside this, look for `<div>` tags with class `item-container` or, as a fallback, class `item-cell`.
        Within these item divs, find the `<a>` tag with class `item-title`.
    b.  If the above structure is not found, directly search for `<a>` tags with class `item-title` anywhere on the page.
3.  The `href` attribute of the found `<a>` tag should:
    a.  Contain `/p/` OR `ProductDetails` OR have at least 3 slashes ('/').
    b.  NOT start with `javascript:` or `#`.
4.  Prioritize the very first link that meets all these criteria. Avoid any links that are clearly
    advertisements, category links, or navigation elements not pointing to a specific product,
    unless they fit the product URL patterns in rule 3. {site_name} might use "Sponsored" text or specific ad containers.
    Scrutinize elements near the link for ad indicators.
5.  The extracted URL should be a relative path starting with a '/' (e.g., "/p/N82E16835103204" or "/cooler-master-hyper-212-evo-cpu-cooler/p/N82E16835103204").
    Do NOT return an absolute URL. Do NOT include the base domain.
6.  If you find a clear, non-sponsored product link matching these criteria, return ONLY its relative URL string.
7.  If you cannot confidently identify a suitable product link, or if popups like country selection
    (e.g., a `<div>` with class `masker opacity-30` or `header2021-country-confirm`)
    are obscuring the content, return the exact string "NOT_FOUND".
    Do not provide explanations or any other text.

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
"name": The full product title/name. (Type: string).
On {site_name}:
1. Look for an <h1> tag with class product-title.
2. Else, look for a <meta> tag with property="og:title" and use its content attribute.
3. Else, find the first <h1> tag on the page.
If not found, use JSON null.
"price": The main display price of the product. Extract it as a floating-point number. (Type: number or null).
On {site_name}:
1. Look for a <div> or <li> with class price-current. Inside it, find <strong> (for whole dollars)
and <sup> (for cents) tags; combine their text. If only <strong> is present, use its text.
If neither, use the combined text of the price-current element itself.
2. Else, try a CSS selector like .product-price .price-current-label + strong,
or .product-price .price, or .price-hero, or span[itemprop="price"]. Use the text of the found element.
Remove currency symbols (e.g., "$") and thousands separators (e.g., ",") from the text before converting.
If no price is found, use JSON null.
"average_rating": The average customer rating. (Type: number or null).
On {site_name}:
1. Look for an <a> tag with class rating-views-count.
a. Inside it, look for a <strong> tag whose text is a number (possibly with a decimal).
b. If not found, look for an <i> tag (often with a class starting rating rating-)
that has a title attribute. Extract the number from text like "4.5 out of 5 stars" in the title.
2. Else, look for a <div> with class product-rating.
a. Inside it, look for a <span> or <strong> whose text is just a number (e.g., "4.5" or "4").
b. If not found, look for an <i> tag with a title attribute containing text like "X.X out of 5 stars"
and extract the numeric rating.
If no rating found, use JSON null.
"image_url": The URL of the main product image. (Type: string or null).
On {site_name}:
1. Look for a <meta> tag with property="og:image" and extract its content attribute.
2. Else, try these CSS selectors in order, taking the src, data-src, or data-original attribute
of the first <img> tag found:
img.product-main-image, .product-gallery-image img, #mainSlide_0 img,
.mainSlideContent img, img[alt*="product image" i], .product-hero__image img,
.swiper-gallery-top img.swiper-lazy
The URL should be absolute (starts with http/https). If it starts with //, prepend https:.
If no image URL is found, use JSON null.
Here is the HTML content (potentially truncated):
{truncated_html}
Return ONLY the JSON object. Do not include any other text, greetings, or explanations.
Ensure the JSON is well-formed. Example for a {site_name} product:
{{
"name": "Example Newegg Product Title - Gaming PC",
"price": 1299.99,
"average_rating": 4.8,
"image_url": "https://c1.neweggimages.com/ProductImageCompressAll1280/A0ZX_1_202203101981234506.jpg"
}}
If a value is not found for any key, use JSON null.
"""

SEARCH_RESULTS_FILENAME_PREFIX = "debug_llm_INPUT_newegg_search_results"
PRODUCT_PAGE_FILENAME_PREFIX = "debug_llm_INPUT_newegg_product_page"