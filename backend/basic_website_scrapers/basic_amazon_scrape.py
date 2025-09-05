# /AS3/AS3_EX1/website_scrapers/scrape_amazon.py
import json
import re
from urllib.parse import quote_plus
import requests # Added for session management

# absolute, package-qualified import
from AS3_EX1.backend.utils.basic_scrape_utils import get_soup, clean_price, make_absolute_url
from AS3_EX1.backend.site_configs.amazon_config import HEADERS # Added for Amazon-specific headers

def basic_amazon_scrape(search_term):
    """
    Scrapes Amazon.com by:
    1. Searching for the term.
    2. Getting the URL of the first organic search result.
    3. Navigating to the product page.
    4. Extracting title, price (using structured whole/fraction parts), and average rating.
    Uses a session and specific headers.
    """
    print(f"Scraping Amazon for: {search_term}")
    search_url_base = "https://www.amazon.com"
    search_path = f"/s?k={quote_plus(search_term)}"
    search_url = search_url_base + search_path

    # Initialize product_data at the beginning
    product_data = {'source': 'Amazon', 'url': None, 'name': None, 'price': None, 'average_rating': None, 'image_url': None}
    
    # Use a session for requests
    with requests.Session() as session:
        session.headers.update(HEADERS)
        # Optionally, set cookies here if Amazon requires any specific ones for behavior
        # e.g., session.cookies.set("some_cookie", "some_value", domain=".amazon.com")

        print(f"Amazon: Attempting to fetch search page: {search_url}")
        # Pass session, headers, and a specific timeout to get_soup
        search_soup = get_soup(search_url, headers=HEADERS, session=session, specific_timeout=20)
        
        if not search_soup:
            print("Amazon: Failed to fetch search results page.")
            return None # Return None if search page fails

        first_result_container = search_soup.find('div', {'data-component-type': 's-search-result'})
        if not first_result_container:
            # Fallback for different search result structures
            first_result_container = search_soup.find('div', class_=lambda x: x and 's-result-item' in x and 's-card-container' in x)
            if not first_result_container:
                print("Amazon: Could not find the first search result container on search page.")
                return None # Return None if no results found

        product_link_tag = first_result_container.find('a', class_='a-link-normal s-line-clamp-2 s-link-style a-text-normal', href=True)
        if not product_link_tag:
            # Fallback for different link structures
            product_link_tag_h2_parent = first_result_container.find('h2', class_='a-size-mini')
            if product_link_tag_h2_parent:
                product_link_tag = product_link_tag_h2_parent.find_parent('a', href=True)

        if not product_link_tag or not product_link_tag.has_attr('href'):
            print("Amazon: Could not find the product link for the first result.")
            return None # Return None if product link not found

        product_relative_url = product_link_tag['href']
        
        # Handle sponsored/redirect links by looking for a non-sponsored one
        if '/gp/slredirect/' in product_relative_url or 'slredirect/' in product_relative_url:
            print(f"Amazon: First link seems to be a redirect/sponsored. URL: {product_relative_url}")
            # Try to find a non-sponsored link among the first few results
            all_results = search_soup.find_all('div', {'data-component-type': 's-search-result'}, limit=5)
            found_alternative = False
            for res_container_alt in all_results:
                link_tag_candidate = res_container_alt.find('a', class_='a-link-normal s-line-clamp-2 s-link-style a-text-normal', href=True)
                if link_tag_candidate and link_tag_candidate.has_attr('href') and \
                   '/gp/slredirect/' not in link_tag_candidate['href'] and \
                   'slredirect/' not in link_tag_candidate['href']:
                    product_relative_url = link_tag_candidate['href']
                    print(f"Amazon: Found alternative (likely non-sponsored) product link: {product_relative_url}")
                    found_alternative = True
                    break
            if not found_alternative:
                print("Amazon: Could not find a clear non-sponsored product link after first was redirect; proceeding with original.")

        product_page_url = make_absolute_url(search_url_base, product_relative_url)
        if not product_page_url:
            print("Amazon: Could not construct absolute product page URL.")
            return None # Return None if URL construction fails

        product_data['url'] = product_page_url # Set URL in product_data

        print(f"Amazon: Navigating to product page: {product_page_url}")
        # Pass session, headers, and a specific timeout to get_soup for the product page
        product_soup = get_soup(product_page_url, headers=HEADERS, session=session, specific_timeout=20)
        
        if not product_soup:
            print(f"Amazon: Failed to fetch product page: {product_page_url}")
            return product_data # Return partially filled data or None

        # --- Product Page Data Extraction ---
        title_tag = product_soup.find('span', id='productTitle')
        product_data['name'] = title_tag.text.strip() if title_tag else None

        extracted_price = None
        price_block_candidates = [
            product_soup.find('div', id='corePrice_feature_div'),
            product_soup.find('div', id='corePriceDisplay_desktop_feature_div'),
            product_soup.find('div', class_='a-section aok-price-section'), # More general price section
            product_soup.find('span', class_='a-price', attrs={'data-a-size': True}), # General price span
            product_soup # Last resort: search whole soup for price structure
        ]

        for price_block in price_block_candidates:
            if not price_block:
                continue
            whole_tag = price_block.find('span', class_='a-price-whole')
            fraction_tag = price_block.find('span', class_='a-price-fraction')
            if whole_tag and fraction_tag:
                whole_text = whole_tag.text.strip().replace(',', '') # Clean whole part
                fraction_text = fraction_tag.text.strip()
                # Ensure whole_text only contains digits before combining
                whole_text_cleaned = re.sub(r'[^\d]', '', whole_text)
                combined_price_str = f"{whole_text_cleaned}.{fraction_text}"
                
                cleaned_value = clean_price(combined_price_str)
                if cleaned_value is not None:
                    extracted_price = cleaned_value
                    break
            # Fallback: try to find a price string directly if whole/fraction not found in this block
            if not extracted_price:
                price_span_text_content = price_block.find('span', class_='a-offscreen')
                if price_span_text_content:
                    cleaned_value = clean_price(price_span_text_content.text.strip())
                    if cleaned_value is not None:
                        extracted_price = cleaned_value
                        break
            if extracted_price is not None:
                break
        product_data['price'] = extracted_price

        rating_text = None
        acr_popover = product_soup.find('span', id='acrPopover')
        if acr_popover:
            rating_tag = acr_popover.find('span', class_='a-icon-alt')
            if rating_tag: rating_text = rating_tag.text.strip()
        if not rating_text: # Fallback 1
            star_icon_container = product_soup.find('i', class_=lambda c: c and 'a-icon-star' in c)
            if star_icon_container:
                # Try to find rating text in a sibling or parent structure
                parent_span_for_rating = star_icon_container.find_parent('span', {"data-hook": "rating-out-of-text"})
                if parent_span_for_rating:
                    rating_text = parent_span_for_rating.text.strip()
                else:
                    # Another common pattern for rating text
                    rating_declarative_span = product_soup.find('span', {'data-action': 'a-popover', 'id': 'acrCustomerReviewText'})
                    if rating_declarative_span:
                        prev_sibling = rating_declarative_span.find_previous_sibling('a')
                        if prev_sibling:
                             rating_icon_alt_span = prev_sibling.find('span', class_='a-icon-alt')
                             if rating_icon_alt_span: rating_text = rating_icon_alt_span.text.strip()


        if not rating_text: # Fallback 2
            rating_tag_general = product_soup.find('span', class_='a-icon-alt', string=re.compile(r"out of 5 stars", re.I))
            if rating_tag_general: rating_text = rating_tag_general.text.strip()
        product_data['average_rating'] = rating_text

        img_tag = product_soup.find('img', id='landingImage')
        image_url = None
        if img_tag:
            if img_tag.has_attr('src') and not img_tag['src'].startswith('data:image'):
                image_url = img_tag['src']
            elif img_tag.has_attr('data-a-dynamic-image'):
                try:
                    dynamic_images = json.loads(img_tag['data-a-dynamic-image'])
                    # Prioritize larger images if available, often listed first or with higher resolution keys
                    if dynamic_images:
                        image_url = list(dynamic_images.keys())[0] 
                except Exception: 
                    pass 
        if not image_url: # Fallback for image
            img_container = product_soup.find('div', id='imgTagWrapperId')
            if img_container:
                img_tag_alt = img_container.find('img', src=True)
                if img_tag_alt and img_tag_alt.has_attr('src') and not img_tag_alt['src'].startswith('data:image'):
                    image_url = img_tag_alt['src']
        product_data['image_url'] = image_url

        if not product_data.get('name') or product_data.get('price') is None:
            print(f"Amazon: Incomplete data from product page {product_page_url}. Name: {product_data.get('name')}, Price: {product_data.get('price')}")
            # Decide if to return partial data or None. For now, returning what's gathered.

    # Ensure product_data is returned even if some later fields are None
    print(product_data)
    return product_data