# /AS3/AS3_EX1/website_scrapers/scrape_bestbuy.py
import requests  # For session management
import time
import random
from urllib.parse import quote_plus

# absolute imports inside the AS3_EX1 package
from AS3_EX1.backend.utils.basic_scrape_utils import get_soup, clean_price, make_absolute_url
from AS3_EX1.backend.site_configs.bestbuy_config import HEADERS

def basic_bestbuy_scrape(search_term):
    """
    Scrapes BestBuy.com, attempting to bypass international splash page.
    """
    print(f"Scraping BestBuy for: {search_term}")
    base_url = "https://www.bestbuy.com"
    target_search_url = f"{base_url}/site/searchpage.jsp?st={quote_plus(search_term)}"

    product_data = {'source': 'BestBuy', 'url': None, 'name': None, 'price': None, 'average_rating': None, 'image_url': None}

    with requests.Session() as session:
        session.headers.update(HEADERS)
        session.cookies.set("intl_splash", "false", domain=".bestbuy.com")
        print("BestBuy: Attempted to set 'intl_splash=false' cookie.")

        print(f"BestBuy: Attempting to fetch search page: {target_search_url}")
        search_soup = get_soup(target_search_url, headers=HEADERS, session=session, specific_timeout=45)

        if not search_soup:
            print("BestBuy: Failed to fetch search results page (from scrape_bestbuy).")
            return None
        
        if search_soup.find("div", class_="country-selection"):
            print("BestBuy: CRITICAL - Still on the international country selection page. Cookie/priming failed.")
            return None

        first_result_item_container = search_soup.find('li', class_='sku-item')
        product_link_tag = None
        if first_result_item_container:
            product_link_tag = first_result_item_container.find('a', class_='product-list-item-link', href=True)
        if not product_link_tag:
            product_link_tag = search_soup.find('a', class_='product-list-item-link', href=True)

        if not product_link_tag:
            print("BestBuy: Could not find the product link for the first result on search page.")
            return None

        product_relative_url = product_link_tag['href']
        product_page_url = make_absolute_url(base_url, product_relative_url)
        product_data['url'] = product_page_url

        if not product_page_url:
            print("BestBuy: Could not construct absolute product page URL.")
            return product_data

        print(f"BestBuy: Navigating to product page: {product_page_url}")
        time.sleep(random.uniform(1, 2))
        product_soup = get_soup(product_page_url, headers=HEADERS, session=session, specific_timeout=45)
        if not product_soup:
            print(f"BestBuy: Failed to fetch product page: {product_page_url}")
            return product_data

        title_tag = product_soup.find('h1', class_='heading-4 leading-6 font-500')
        if not title_tag: title_tag = product_soup.find('h1', class_='product-title')
        if not title_tag:
            sku_title_div = product_soup.find('div', class_='sku-title')
            if sku_title_div: title_tag = sku_title_div.find('h1')
        product_data['name'] = title_tag.text.strip() if title_tag else "Title Not Found"

        price_value = None
        price_container_hero = product_soup.find('div', class_=lambda x: x and 'priceView-hero-price' in x and 'priceView-customer-price' in x)
        if price_container_hero:
            price_span = price_container_hero.find('span', {'aria-hidden': 'true'})
            if price_span: price_value = clean_price(price_span.text.strip())
        if price_value is None:
            price_container_wrapper = product_soup.find('div', class_='price-wrapper')
            if price_container_wrapper:
                price_span = price_container_wrapper.find('span', {'aria-hidden': 'true'})
                if price_span: price_value = clean_price(price_span.text.strip())
        if price_value is None:
            all_aria_hidden_spans = product_soup.find_all('span', {'aria-hidden': 'true'})
            for span in all_aria_hidden_spans:
                text_content = span.text.strip()
                if '$' in text_content and any(char.isdigit() for char in text_content):
                    cleaned = clean_price(text_content)
                    if cleaned is not None:
                        price_value = cleaned
                        break
        product_data['price'] = price_value

        rating_tag = product_soup.find('span', class_='ugc-c-review-average font-weight-medium order-1', attrs={'aria-hidden': 'true'})
        if not rating_tag: rating_tag = product_soup.find('span', class_='ugc-c-review-average')
        product_data['average_rating'] = rating_tag.text.strip() if rating_tag else None

        img_tag = product_soup.find('img', class_='primary-image')
        if img_tag and img_tag.has_attr('src'):
            product_data['image_url'] = make_absolute_url(base_url, img_tag['src'])
        else:
            image_container = product_soup.find('div', class_='shop-media-gallery')
            if image_container:
                first_img_in_gallery = image_container.find('img', src=True)
                if first_img_in_gallery:
                    product_data['image_url'] = make_absolute_url(base_url, first_img_in_gallery['src'])

        if product_data.get('name') == "Title Not Found" or product_data.get('price') is None:
            print(f"BestBuy: Incomplete essential data (name/price) from product page {product_page_url}.")
            # return product_data # Or None if strict
            
    return product_data