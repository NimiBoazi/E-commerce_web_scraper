SITE_NAME = "Walmart"
BASE_URL = "https://www.walmart.com"
SEARCH_URL_TEMPLATE = "/search?q={search_term_encoded}"

HEADERS = {
    'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'accept-encoding': 'gzip, deflate, br, zstd',
    'accept-language': 'en-US,en;q=0.9',
    'cache-control': 'max-age=0',
    'downlink': '10',
    'dpr': '2',
    'priority': 'u=0, i',
    'referer': 'https://www.google.com/', # Important: this indicates an external referer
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
1.  Analyze the provided HTML. Look for `<a>` (anchor) tags that link to product detail pages.
2.  Prioritize links based on the following ordered criteria:
    a.  An `<a>` tag that has a `link-identifier` attribute AND whose `class` attribute contains `absolute`.
        Inside this `<a>` tag, there should ideally be a `<span>` with class `w_iUH7` (often containing the title).
        The `href` should start with `/ip/`, `/sp/track?`, or the base URL.
    b.  If not found, an `<a>` tag that has a `link-identifier` attribute AND its `href` attribute
        matches the pattern `/ip/...` or `/sp/track?...`.
        Again, ideally, this `<a>` tag should contain a `<span>` with class `w_iUH7`.
    c.  If still not found, look for `<a>` tags within a `<div>` that has a `data-item-id` attribute,
        OR within a `<div>` that has `role="listitem"`. The `href` of these `<a>` tags should contain `/ip/` or `/sp/track?`.
        The link text should not be empty.
3.  You MUST AVOID links that are clearly ads or non-product navigation if possible, unless they are `/sp/track?` links
    that appear to be product listings. If a link starts with `/sp/track?`, that is acceptable if it's the best candidate.
    The ultimate goal is the first product displayed, even if it's a "sponsored product" link (`/sp/track?`) that then redirects.
    However, if there's a direct `/ip/` link for the visually first product, prefer that.
4.  The extracted URL can be relative (e.g., "/ip/Some-Product/123456789") or absolute if it's a tracking link
    that starts with the base URL. If it's a `/sp/track?` link, extract the full relative path.
    Do not attempt to resolve `rd=` parameters from `/sp/track?` links; extract the `/sp/track?...` URL itself.
5.  If you find a suitable product link according to these rules, return ONLY its URL string (href value).
6.  If you cannot confidently identify a suitable product link, return the exact string "NOT_FOUND".
    Do not provide explanations or any other text.

HTML Content (potentially truncated):
```html
{truncated_html}
Return ONLY the URL string or "NOT_FOUND".
"""

PROMPT_PRODUCT_DETAIL_EXTRACTION = """
You are an expert data extraction tool. Your task is to extract specific product information
from the following HTML content of a {site_name} product page.
The product page URL is: {product_url}
Please provide the information in a valid JSON object with the following keys strictly:
"name": The full product title/name. (Type: string).
On {site_name}:
1. Look for an <h1> tag with id="main-title" AND itemprop="name".
2. Else, look for an <h1> tag with data-testid="product-title-name".
3. Else, find all <h1> tags and use the text of the first one whose stripped text length is greater than 10 characters.
If not found, use JSON null.
"price": The main display price of the product. Extract it as a floating-point number. (Type: number or null).
On {site_name}:
1. Look for a <span> tag with itemprop="price" AND data-seo-id="hero-price".
2. Else, look for a <div> with data-testid="price-container". Inside it, find a <span> tag
with aria-hidden="true"; its text content is the price.
3. Else, look for any <span> tag with itemprop="price".
Remove currency symbols (e.g., "$") and thousands separators (e.g., ",") from the text before converting.
If no price is found, use JSON null.
"average_rating": The average customer rating. (Type: number or null).
On {site_name}:
1. Look within a <div> having data-testid="item-review-section", OR within an <a> tag
with link-identifier="reviewsLink" AND data-testid="item-review-section-link" (if it's an <a> tag, search within its parent).
Inside this area, look for a <div> with class flex items-center mr2. Within this div,
find a <span> with class w_iUH7. If this span's text contains "stars" and "review" or "rating",
extract the number before "stars" (e.g., "4.5" from "4.5 stars").
2. Else, look for a <span> with data-testid="product-rating-average". Its text is the rating.
3. Else, find all <span> tags with class w_iUH7. For each, if its text (lowercase)
contains "stars" AND ("review" or "rating"), extract the number before "stars".
If no rating found, use JSON null.
"image_url": The URL of the main product image. (Type: string or null).
On {site_name}:
1. Look for a <meta> tag with property="og:image" and extract its content attribute.
2. Else, use CSS selectors to find an <img> tag. Try img[data-testid="main-image"],
then img.vh-copy, then div[data-testid*="image-"] img (find an img inside a div whose data-testid starts with "image-").
Use its src attribute.
The URL should be absolute (starts with http/https). If relative, prepend the base URL.
If no image URL is found, use JSON null.
Here is the HTML content (potentially truncated):
{truncated_html}
Return ONLY the JSON object. Do not include any other text, greetings, or explanations.
Ensure the JSON is well-formed. Example for a {site_name} product:
{{
"name": "Example Walmart Product Name",
"price": 29.98,
"average_rating": 4.2,
"image_url": "https://i5.walmartimages.com/seo/Example-Product-Image.jpg"
}}
If a value is not found for any key, use JSON null.
"""

SEARCH_RESULTS_FILENAME_PREFIX = "debug_llm_INPUT_walmart_search_results"
PRODUCT_PAGE_FILENAME_PREFIX = "debug_llm_INPUT_walmart_product_page"
