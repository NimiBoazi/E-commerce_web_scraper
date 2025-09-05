import requests # For session management
import time
import random
import re
from urllib.parse import quote_plus, urlparse, parse_qs, unquote
# Use relative imports
from AS3_EX1.backend.utils.basic_scrape_utils import get_soup, clean_price, make_absolute_url
from AS3_EX1.backend.site_configs.walmart_config import HEADERS

def basic_walmart_scrape(search_term):
    """
    Attempts to scrape Walmart.com.
    WARNING: Walmart is very difficult to scrape with `requests` due to anti-bot measures.
    """
    print(f"Scraping Walmart for: {search_term}")
    base_url = "https://www.walmart.com"
    search_query_param = quote_plus(search_term)
    search_url = f"{base_url}/search?q={search_query_param}"

    product_data = {'source': 'Walmart', 'url': None, 'name': None, 'price': None, 'average_rating': None, 'image_url': None}

    with requests.Session() as session:
        print(f"Walmart: Fetching search page: {search_url}")
        request_search_headers = HEADERS.copy() # Use imported headers

        search_soup = get_soup(search_url, session=session, headers=request_search_headers, specific_timeout=35)

        if not search_soup:
            print(f"Walmart: Failed to fetch search results page (search_soup is None): {search_url}")
            return None
        
        # try: # Optional: Save search results HTML for debugging
        #     search_html_filename = f"walmart_search_results_debug_{search_term.replace(' ','_')}.html"
        #     with open(search_html_filename, "w", encoding="utf-8") as f: f.write(search_soup.prettify())
        #     print(f"Walmart: DEBUG - Saved search results HTML to '{search_html_filename}'.")
        # except Exception as e: print(f"Walmart: DEBUG - Error saving search HTML: {e}")

        first_product_link_tag = None
        product_href = None
        print("Walmart: Attempting to find product link using specific 'link-identifier' and class 'absolute'...")
        candidate_links = search_soup.find_all(
            'a', attrs={'link-identifier': True, 'href': True}, class_=lambda c: c and 'absolute' in c.split()
        )
        if candidate_links:
            for link_tag in candidate_links:
                href_val = link_tag.get('href', '')
                title_span = link_tag.find('span', class_='w_iUH7')
                if title_span and href_val and (href_val.startswith('/ip/') or href_val.startswith('/sp/track?') or href_val.startswith(base_url)):
                    first_product_link_tag = link_tag
                    product_href = href_val
                    break
            if not first_product_link_tag and candidate_links:
                for link_tag in candidate_links:
                    href_val = link_tag.get('href', '')
                    if href_val and (href_val.startswith('/ip/') or href_val.startswith('/sp/track?') or href_val.startswith(base_url)):
                        first_product_link_tag = link_tag
                        product_href = href_val
                        break
        # ... (rest of the link finding logic remains the same) ...
        if not first_product_link_tag:
            candidate_links_identifier_only = search_soup.find_all(
                'a', attrs={'link-identifier': True, 'href': re.compile(r'(/ip/|/sp/track\?)')}
            )
            if candidate_links_identifier_only:
                for link_tag in candidate_links_identifier_only:
                    href_val = link_tag.get('href','')
                    if link_tag.find('span', class_='w_iUH7') and href_val:
                        first_product_link_tag = link_tag
                        product_href = href_val
                        break
                if not first_product_link_tag and candidate_links_identifier_only: 
                    for link_tag in candidate_links_identifier_only:
                         href_val = link_tag.get('href','')
                         if href_val:
                            first_product_link_tag = link_tag
                            product_href = href_val
                            break
        if not first_product_link_tag:
            product_card_links = search_soup.select(
                'div[data-item-id] a[href*="/ip/"], div[data-item-id] a[href*="/sp/track?"], '
                'div[role="listitem"] a[href*="/ip/"], div[role="listitem"] a[href*="/sp/track?"]'
            )
            for link_candidate in product_card_links:
                href_candidate = link_candidate.get('href')
                if href_candidate and href_candidate.strip() and not href_candidate.startswith('#'):
                    if link_candidate.get_text(strip=True): 
                        first_product_link_tag = link_candidate
                        product_href = href_candidate
                        break
        
        if not first_product_link_tag or not product_href:
            print("Walmart: CRITICAL - Could not find any suitable product link on search page after all attempts.")
            return None
        print(f"Walmart: DEBUG - Extracted product_href: '{product_href}'")
        if not product_href or product_href.startswith('#') or product_href.strip() == "https://www.walmart.com" or not product_href.strip():
            print(f"Walmart: CRITICAL - Extracted product_href is invalid or empty: '{product_href}'. Aborting.")
            return None
        
        product_page_url = None
        if product_href.startswith("http"):
             product_page_url = product_href
        elif product_href.startswith("/sp/track?") and "rd=" in product_href:
            try:
                full_track_url = make_absolute_url(base_url, product_href)
                parsed_url_obj = urlparse(full_track_url)
                query_params = parse_qs(parsed_url_obj.query)
                if 'rd' in query_params and query_params['rd']:
                    redirect_url = unquote(query_params['rd'][0])
                    product_page_url = redirect_url
                    if not product_page_url.startswith('http'):
                        product_page_url = make_absolute_url(base_url, product_page_url)
                else: product_page_url = full_track_url
            except Exception as e:
                print(f"Walmart: Error parsing sponsored link, falling back. Error: {e}")
                product_page_url = make_absolute_url(base_url, product_href)
        else: product_page_url = make_absolute_url(base_url, product_href)
        product_data['url'] = product_page_url
        print(f"Walmart: DEBUG - Final product_page_url: '{product_page_url}'")

        if not product_page_url or product_page_url == f"{base_url}#maincontent" or product_page_url == base_url or not (base_url + "/ip/") in product_page_url:
            if not (product_page_url and product_page_url.startswith(base_url + "/sp/track?")):
                print(f"Walmart: CRITICAL - product_page_url seems invalid: '{product_page_url}'. Aborting.")
                return None

        print(f"Walmart: Navigating to product page: {product_page_url}")
        product_page_headers = HEADERS.copy()
        product_page_headers['Referer'] = search_url 
        product_page_headers['Sec-Fetch-Site'] = 'same-origin'
        time.sleep(random.uniform(2.0, 4.0))
        product_soup = get_soup(product_page_url, session=session, headers=product_page_headers, specific_timeout=40)

        if not product_soup:
            print(f"Walmart: Failed to fetch product page (product_soup is None): {product_page_url}")
            return product_data 
        
        title_tag = product_soup.find('h1', id='main-title', attrs={'itemprop': 'name'})
        if title_tag: product_data['name'] = title_tag.text.strip()
        else:
            title_tag_alt = product_soup.find('h1', attrs={'data-testid': 'product-title-name'})
            if title_tag_alt: product_data['name'] = title_tag_alt.text.strip()
            else:
                h1_tags = product_soup.find_all('h1')
                for h1 in h1_tags:
                    if len(h1.text.strip()) > 10:
                        product_data['name'] = h1.text.strip()
                        break
        
        price_tag = product_soup.find('span', attrs={'itemprop': 'price', 'data-seo-id': 'hero-price'})
        if price_tag: product_data['price'] = clean_price(price_tag.text.strip())
        else:
            price_div = product_soup.find('div', attrs={'data-testid': 'price-container'})
            if price_div:
                price_span_inner = price_div.find('span', attrs={'aria-hidden': 'true'})
                if price_span_inner: product_data['price'] = clean_price(price_span_inner.text.strip())
            else:
                 price_span_itemprop = product_soup.find('span', attrs={'itemprop':'price'})
                 if price_span_itemprop: product_data['price'] = clean_price(price_span_itemprop.text.strip())

        rating_text_val = None
        review_section_candidates = [
            product_soup.find('div', attrs={'data-testid': 'item-review-section'}),
            product_soup.find('a', attrs={'link-identifier': 'reviewsLink', 'data-testid': 'item-review-section-link'})
        ]
        for candidate_parent_node in review_section_candidates:
            if rating_text_val: break
            if candidate_parent_node:
                search_root_for_rating = candidate_parent_node.parent if candidate_parent_node.name == 'a' and candidate_parent_node.parent else candidate_parent_node
                rating_flex_div = search_root_for_rating.find('div', class_='flex items-center mr2')
                if rating_flex_div:
                    rating_span = rating_flex_div.find('span', class_='w_iUH7')
                    if rating_span and "stars" in rating_span.text.lower() and ("review" in rating_span.text.lower() or "rating" in rating_span.text.lower()):
                        match = re.search(r'([\d\.]+)\s*stars', rating_span.text, re.IGNORECASE)
                        if match: rating_text_val = match.group(1); break
        if not rating_text_val:
            rating_span_alt = product_soup.find('span', attrs={'data-testid': 'product-rating-average'})
            if rating_span_alt and rating_span_alt.text.strip().replace('.','',1).isdigit(): rating_text_val = rating_span_alt.text.strip()
            else:
                all_w_iUH7_spans = product_soup.find_all('span', class_='w_iUH7')
                for span_candidate in all_w_iUH7_spans:
                    text_content = span_candidate.get_text(strip=True).lower()
                    if "stars" in text_content and ("review" in text_content or "rating" in text_content):
                        match = re.search(r'([\d\.]+)\s*stars', text_content, re.IGNORECASE)
                        if match: rating_text_val = match.group(1); break
        product_data['average_rating'] = rating_text_val

        og_image = product_soup.find('meta', property='og:image', content=True)
        if og_image and og_image.get('content'): product_data['image_url'] = make_absolute_url(base_url, og_image['content'])
        else:
            img_tag_main = product_soup.select_one('img[data-testid="main-image"], img.vh-copy, div[data-testid*="image- όπως"] img')
            if img_tag_main and img_tag_main.get('src'):
                product_data['image_url'] = make_absolute_url(base_url, img_tag_main.get('src'))

    if not product_data.get('name') or product_data.get('price') is None:
        print(f"Walmart: Incomplete essential data. Name: {product_data.get('name')}, Price: {product_data.get('price')}")
        return None # Or return product_data for partial

    return product_data