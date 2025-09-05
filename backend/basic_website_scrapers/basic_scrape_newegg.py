import requests # For session management
import time
import random
import re
from urllib.parse import quote_plus
# Use relative imports
from AS3_EX1.backend.utils.basic_scrape_utils import get_soup, clean_price, make_absolute_url
from AS3_EX1.backend.site_configs.newegg_config import HEADERS #, HEADERS_GENERAL (get_soup defaults to general)

def basic_newegg_scrape(search_term):
    """
    Scrapes Newegg.com using specific headers.
    """
    print(f"Scraping Newegg for: {search_term}")
    base_url = "https://www.newegg.com"
    search_query_param = quote_plus(search_term)
    search_url = f"{base_url}/p/pl?d={search_query_param}"

    product_data = {'source': 'Newegg', 'url': None, 'name': None, 'price': None, 'average_rating': None, 'image_url': None}

    with requests.Session() as session:
        print(f"Newegg: Fetching search page: {search_url}")
        request_search_headers = HEADERS.copy() # Use imported headers

        search_soup = get_soup(search_url, session=session, headers=request_search_headers, specific_timeout=25)

        if not search_soup:
            print(f"Newegg: Failed to fetch search results page (search_soup is None): {search_url}")
            return None
        
        # try: # Optional: Save search results HTML for debugging
        #     search_html_filename = f"newegg_search_SUCCESS_debug_{search_term.replace(' ','_')}.html"
        #     with open(search_html_filename, "w", encoding="utf-8") as f: f.write(search_soup.prettify())
        #     print(f"Newegg: DEBUG - Saved SUCCESSFUL search results HTML to '{search_html_filename}'.")
        # except Exception as e: print(f"Newegg: DEBUG - Error saving successful search HTML: {e}")

        if search_soup.find("div", class_="masker opacity-30") or \
           search_soup.find("div", class_="header2021-country-confirm"):
            print("Newegg: Country selection mask/popup detected. Attempting to proceed...")

        first_product_link_tag = None
        product_href = None
        item_list_container = search_soup.find('div', class_=re.compile(r"item-cells-wrap"))
        if item_list_container:
            items = item_list_container.find_all('div', class_='item-container', limit=5)
            if not items: items = item_list_container.find_all('div', class_='item-cell', limit=5)
            for item in items:
                link_tag = item.find('a', class_='item-title', href=True)
                if link_tag and link_tag.get('href') and not link_tag['href'].startswith('javascript:'):
                    if '/p/' in link_tag['href'] or 'ProductDetails' in link_tag['href'] or link_tag['href'].count('/') >= 3:
                        first_product_link_tag = link_tag
                        product_href = link_tag.get('href')
                        break
        if not first_product_link_tag:
            candidate_links = search_soup.find_all('a', class_='item-title', href=True, limit=10)
            for link_tag_candidate in candidate_links:
                href_val = link_tag_candidate.get('href')
                if href_val and ('/p/' in href_val or 'ProductDetails' in href_val or href_val.count('/') >= 3) and \
                   not href_val.startswith('javascript:') and not href_val.startswith('#'):
                    first_product_link_tag = link_tag_candidate
                    product_href = href_val
                    break
        
        if not first_product_link_tag or not product_href:
            print("Newegg: CRITICAL - Could not find any product link on search page.")
            return None

        print(f"Newegg: DEBUG - Extracted product_href: '{product_href}'")
        if not product_href or product_href.startswith('#') or not product_href.strip():
            print(f"Newegg: CRITICAL - Extracted product_href is invalid: '{product_href}'.")
            return None

        product_page_url = make_absolute_url(base_url, product_href)
        product_data['url'] = product_page_url
        print(f"Newegg: DEBUG - Final product_page_url: '{product_page_url}'")

        is_newegg_product_url = False
        newegg_product_patterns = ["/p/", "/product/product.aspx", "/cooler/", "/combo/"]
        for pattern in newegg_product_patterns:
            if product_page_url and base_url + pattern in product_page_url: # Check product_page_url exists
                is_newegg_product_url = True
                break
        if not is_newegg_product_url:
            print(f"Newegg: CRITICAL - product_page_url seems invalid for Newegg: '{product_page_url}'. Aborting.")
            return None

        print(f"Newegg: Navigating to product page: {product_page_url}")
        product_page_headers = HEADERS.copy()
        product_page_headers['Referer'] = search_url
        product_page_headers['Sec-Fetch-Site'] = 'same-origin'
        time.sleep(random.uniform(1.0, 2.5))
        product_soup = get_soup(product_page_url, session=session, headers=product_page_headers, specific_timeout=30)

        if not product_soup:
            print(f"Newegg: Failed to fetch product page (product_soup is None): {product_page_url}")
            return product_data

        # try: # Optional: Save product page HTML for debugging
        #     product_html_filename = f"newegg_product_page_SUCCESS_debug_{search_term.replace(' ','_')}.html"
        #     with open(product_html_filename, "w", encoding="utf-8") as f: f.write(product_soup.prettify())
        #     print(f"Newegg: DEBUG - Saved SUCCESSFUL product page HTML to '{product_html_filename}'.")
        # except Exception as e: print(f"Newegg: DEBUG - Error saving successful product HTML: {e}")

        title_tag = product_soup.find('h1', class_='product-title')
        if title_tag: product_data['name'] = title_tag.text.strip()
        else:
            og_title = product_soup.find('meta', property='og:title', content=True)
            if og_title: product_data['name'] = og_title['content'].strip()
            else:
                h1_tag = product_soup.find('h1')
                if h1_tag: product_data['name'] = h1_tag.text.strip()
        
        price_value = None
        price_current_div = product_soup.find('div', class_='price-current')
        if not price_current_div: price_current_div = product_soup.find('li', class_='price-current')
        if price_current_div:
            price_strong = price_current_div.find('strong')
            price_sup = price_current_div.find('sup')
            if price_strong and price_sup: price_str = f"{price_strong.text.strip()}{price_sup.text.strip()}"; price_value = clean_price(price_str)
            elif price_strong: price_value = clean_price(price_strong.text.strip())
            else: price_value = clean_price(price_current_div.get_text(separator=' ', strip=True))
        if price_value is None:
            price_hero_span = product_soup.select_one('.product-price .price-current-label + strong, .product-price .price, .price-hero, span[itemprop="price"]')
            if price_hero_span: price_value = clean_price(price_hero_span.text.strip())
        product_data['price'] = price_value

        rating_str = None
        seller_rating_anchor = product_soup.find('a', class_='rating-views-count')
        if seller_rating_anchor:
            rating_strong_tag = seller_rating_anchor.find('strong')
            if rating_strong_tag and rating_strong_tag.text.strip().replace('.','',1).isdigit(): rating_str = rating_strong_tag.text.strip()
            if not rating_str:
                rating_i_tag = seller_rating_anchor.find('i', class_=lambda c: c and c.startswith('rating rating-'))
                if rating_i_tag and rating_i_tag.has_attr('title'):
                    match = re.search(r'([\d\.]+)\s*out of', rating_i_tag['title'])
                    if match: rating_str = match.group(1)
        if not rating_str or not (rating_str and rating_str.replace('.', '', 1).isdigit()): # Check rating_str exists
            product_rating_div = product_soup.find('div', class_='product-rating')
            if product_rating_div:
                rating_value_tag = product_rating_div.find(lambda tag: tag.name in ['span', 'strong'] and re.fullmatch(r'\d(\.\d)?', tag.text.strip()))
                if rating_value_tag: rating_str = rating_value_tag.text.strip()
                else:
                    i_tag_prod_rating = product_rating_div.find('i', title=re.compile(r'[\d\.]+\s*out of'))
                    if i_tag_prod_rating and i_tag_prod_rating.has_attr('title'):
                         match = re.search(r'([\d\.]+)\s*out of', i_tag_prod_rating['title'])
                         if match: rating_str = match.group(1)
        product_data['average_rating'] = rating_str

        og_image = product_soup.find('meta', property='og:image', content=True)
        if og_image and og_image.get('content'):
            product_data['image_url'] = make_absolute_url(base_url, og_image['content'])
        else:
            main_img_selectors = [
                'img.product-main-image', '.product-gallery-image img', '#mainSlide_0 img',
                '.mainSlideContent img', 'img[alt*="product image" i]', '.product-hero__image img',
                '.swiper-gallery-top img.swiper-lazy'
            ]
            for selector in main_img_selectors:
                img_tag = product_soup.select_one(selector)
                if img_tag:
                    src = img_tag.get('src') or img_tag.get('data-src') or img_tag.get('data-original')
                    if src: product_data['image_url'] = make_absolute_url(base_url, src); break
        if product_data.get('image_url') and product_data['image_url'].startswith('//'):
             product_data['image_url'] = 'https:' + product_data['image_url']

    if not product_data.get('name') or product_data.get('price') is None:
        print(f"Newegg: Incomplete essential data from {product_page_url if product_page_url else 'N/A'}. Name: {product_data.get('name')}, Price: {product_data.get('price')}")
        return None

    return product_data